#!/usr/bin/env python3
"""Check FOUNDATION.md (sections 2 to 7) and the mechanically checkable rules.

Run from the root of a git checkout, with Python 3.8 or later (standard library only):
  python3 -I validate.py [--catalogue] [--interim] [--baseline COMMIT]...
      check the governance dataset; --catalogue adds the rules whose scope is `catalogue`;
      --interim leaves out rule use-every-produced-value, for a commit that is not the last of a pull request;
      each --baseline adds the checks against COMMIT (no deleted record, no changed immutable value, no dropped column key, no active record made a placeholder, no record newly without a collection);
      the first --baseline also limits each technical-statement added or edited since it (rule short-technical-statement)
  python3 -I validate.py [--catalogue] --cards [--approved FILE] [--baseline COMMIT]
      print the exact text of each governed change since COMMIT, or of everything where none is given, and the approval line of each, and check nothing else;
      --approved FILE refuses each change whose approval line is not in FILE
  python3 -I validate.py --dataset PREFIX RECORDS ATTRIBUTES
      check another read dataset's format against FOUNDATION.md sections 2 and 3, and that each key it uses has
      an active key definition (section 6) in the governance dataset of the folder this runs in
Exit code 0 means every check passed; 1 means at least one failed; 2 means it could not run.
"""
import sys
if sys.version_info < (3, 8):
    print("validate.py needs Python 3.8 or later (FOUNDATION.md section 9)"); sys.exit(2)
import csv, collections, difflib, hashlib, io, json, os, re, subprocess

RECORDS = "units-of-governance.csv"
ATTRS = "units-of-governance-attributes.csv"
TYPES = ["definition", "rule", "process-step", "governance-process", "call-activity", "parameter", "collection", "domain"]
REQUIRED_ALL = ["variable", "unit-of-governance-type", "value", "technical-statement", "governed-by", "permission", "name-evidence"]
REQUIRED_BY_TYPE = {"rule": ["rationale", "rule-execution", "scope"], "process-step": ["status"], "governance-process": ["status"],
                    "call-activity": ["runs", "part-of"], "parameter": ["value-type", "cardinality"]}
REF_TARGET_TYPES = {"rule-execution": {"governance-process"}, "runs": {"process-step", "governance-process"}, "part-of": {"governance-process"},
                    "predecessor": {"call-activity"}, "answered-by": {"call-activity"}, "prerequisite": {"process-step"}, "member-of": {"collection"},
                    "permission": {"definition"}, "governed-by": {"domain"}, "output": {"definition"},
                    "contains": {"definition", "parameter"}, "needs": {"definition", "parameter"}, "produces": {"definition", "parameter"}}
GRAPH_KEYS = {"dependency", "runs", "rule-execution", "predecessor", "prerequisite", "output", "contains", "needs", "produces"}
HOLDER_TYPES = {"runs": {"call-activity"}, "part-of": {"call-activity"}, "predecessor": {"call-activity"}, "prerequisite": {"process-step"},
                "needs": {"process-step"}, "produces": {"process-step"}, "wait-reason": {"call-activity"}, "answered-by": {"call-activity"}, "output": {"governance-process"}, "contains": {"definition"}}
ALLOWED_FILES = {"README.md", "FOUNDATION.md", "LICENSE", "validate.py", RECORDS, ATTRS}
WORKFLOW = re.compile(r"\.github/workflows/[A-Za-z0-9._-]+\.ya?ml", re.ASCII)
LICENSE_SHA256 = "a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499"
ID = re.compile(r"([a-z]+)-[0-9]{6}", re.ASCII)
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*", re.ASCII)
PERSONAL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|(?<![\w`])@[A-Za-z0-9-]{2,}|https?://", re.I)
PERSONAL_CODE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|https?://", re.I)
def personal(text, pattern=PERSONAL):
    """Email addresses, handles and links, checked in a window around each '@' and '://' so long values stay fast.
    In a script, '@' also marks code, so a script is checked for email addresses and links only."""
    for m in re.finditer(r"@|://", text):
        if pattern.search(text[max(0, m.start() - 64):m.end() + 64]): return True
    return False
ARGS = sys.argv[1:]
CATALOGUE = "--catalogue" in ARGS
csv.field_size_limit(2 ** 31 - 1)

errors = []
def fail(msg): errors.append(msg)
def finish(label, n_records, n_rows):
    for e in errors[:500]: print("FAIL", e)
    if len(errors) > 500: print(f"FAIL ... and {len(errors) - 500} more")
    print(f"{'FAILED' if errors else 'PASSED'}{label}: {n_records} records, {n_rows} attribute rows, {len(errors)} problems")
    sys.exit(1 if errors else 0)

def args_after(flag, n):
    """Every occurrence of flag with its n arguments."""
    out = []
    for k, a in enumerate(ARGS):
        if a == flag:
            vals = ARGS[k + 1:k + 1 + n]
            if len(vals) != n or any(v.startswith("--") for v in vals):
                print(f"usage: {flag} needs {n} argument(s)"); sys.exit(2)
            out.append(vals)
    return out

def read_text(path):
    try:
        with open(path, "rb") as f: data = f.read()
    except OSError as e:
        fail(f"{path}: cannot read ({e})"); return None
    return decode(data, path)

def decode(data, path):
    if data.startswith(b"\xef\xbb\xbf"): fail(f"{path}: starts with a byte-order mark; FOUNDATION.md section 2 forbids it"); return None
    try: return data.decode("utf-8")
    except UnicodeDecodeError as e: fail(f"{path}: not UTF-8 ({e})"); return None

def parse_csv(text, path, say):
    try:
        return list(csv.reader(io.StringIO(text, newline=""), strict=True))
    except csv.Error as e:
        say(f"{path}: cannot read as CSV ({e})"); return None

def load_dataset(rec_text, att_text, rec_path, att_path, prefix=None, say=fail):
    """FOUNDATION.md sections 2 and 3 (format) for any read dataset.
    Returns (columns, records as {rid: {column: value}}, record order, attribute rows, prefix)."""
    empty = ([], {}, [], [], prefix)
    if rec_text is None or att_text is None: return empty
    rows = parse_csv(rec_text, rec_path, say)
    if not rows or not rows[0] or rows[0][0] != "record_id":
        say(f"{rec_path}: header must start with record_id"); return empty
    columns = rows[0][1:]
    for c in columns:
        if not SLUG.fullmatch(c): say(f"{rec_path}: column '{c}' must be a key name")
    if len(set(columns)) != len(columns): say(f"{rec_path}: a column appears twice")
    records, order = {}, []
    for n, r in enumerate(rows[1:], 2):
        if len(r) != len(rows[0]): say(f"{rec_path}:{n}: expected {len(rows[0])} columns, found {len(r)}"); continue
        rid = r[0]
        if prefix is None:
            m = ID.fullmatch(rid); prefix = m.group(1) if m else None
        m = ID.fullmatch(rid)
        if not m or m.group(1) != prefix: say(f"{rec_path}:{n}: record ID '{rid}' must be '{prefix}-' followed by six digits 0-9")
        if rid in records: say(f"{rid}: duplicate record ID"); continue
        for c, v in zip(columns, r[1:]):
            if v == "": say(f"{rid}: column '{c}' is empty")
        records[rid] = dict(zip(columns, r[1:])); order.append(rid)
    arows = parse_csv(att_text, att_path, say)
    if not arows or arows[0] != ["record_id", "attribute", "value"]:
        say(f"{att_path}: header must be record_id,attribute,value"); return columns, records, order, [], prefix
    attr_rows = []
    for n, r in enumerate(arows[1:], 2):
        if len(r) != 3: say(f"{att_path}:{n}: expected 3 columns, found {len(r)}"); continue
        attr_rows.append(r)
    last, done, colset = None, set(), set(columns)
    for rid, k, v in attr_rows:
        if rid not in records: say(f"{rid}: attribute row for a record that does not exist")
        if k in colset: say(f"{rid}: '{k}' is a column key, so it must not appear in the attributes table")
        if not SLUG.fullmatch(k): say(f"{rid}: attribute '{k}' must be a key name")
        if v == "": say(f"{rid}: '{k}' row is empty; a key with no value has no row")
        if rid != last:
            if rid in done: say(f"{rid}: attribute rows are not grouped together")
            done.add(rid); last = rid
    return columns, records, order, attr_rows, prefix

def merge(columns, records, attr_rows):
    M = collections.defaultdict(lambda: collections.defaultdict(list))
    for rid, cols in records.items():
        for c in columns: M[rid][c].append(cols[c])
    for rid, k, v in attr_rows: M[rid][k].append(v)
    return M

def is_key_definition(unit):
    """FOUNDATION.md section 6: an active definition that holds a value-type. `unit` is one merged governance record."""
    return unit["unit-of-governance-type"][:1] == ["definition"] and unit["status"][:1] != ["retired"] and bool(unit["value-type"])
NO_KEY_DEFINITION = "has no active key definition (a definition with that variable and a value-type)"

if "--dataset" in ARGS:
    pfx, rec_path, att_path = args_after("--dataset", 3)[0]
    columns, recs, _, rows, _ = load_dataset(read_text(rec_path), read_text(att_path), rec_path, att_path, pfx)
    before = len(errors)
    gov = load_dataset(read_text(RECORDS), read_text(ATTRS), RECORDS, ATTRS)
    if len(errors) > before or not gov[1]:
        fail(f"the keys of this dataset cannot be checked: run this from the root of the repository, where {RECORDS} and {ATTRS} declare them")
    else:
        declared = {k for unit in merge(gov[0], gov[1], gov[3]).values() if is_key_definition(unit) for k in unit["variable"]}
        users = {c: set(recs) for c in columns}
        for rid, k, _ in rows: users.setdefault(k, set()).add(rid)
        for k in sorted(set(users) - declared):
            fail(f"attribute key '{k}', used by {len(users[k])} record(s), {NO_KEY_DEFINITION} in {RECORDS}")
    finish(f" (dataset {pfx})", len(recs), len(rows))

# ---------------------------------------------------------------- section 2 and 3 (format); stop here if the format is broken
COLUMNS, recs, order, attr_rows, PREFIX = load_dataset(read_text(RECORDS), read_text(ATTRS), RECORDS, ATTRS)
if errors: finish(" (format)", len(order), len(attr_rows))
ROOT = f"{PREFIX}-000001"
A = merge(COLUMNS, recs, attr_rows)
ids = set(order)

def one(rid, k): return (A[rid][k] or [None])[0]
var = {rid: one(rid, "variable") or "" for rid in order}
typ = {rid: one(rid, "unit-of-governance-type") for rid in order}
value = {rid: one(rid, "value") or "" for rid in order}
by_var = {}
for rid in order:
    v = var[rid]
    if not v: continue
    if not SLUG.fullmatch(v): fail(f"{rid}: variable '{v}' must be lower-case ASCII words joined by hyphens")
    if v in by_var: fail(f"{rid}: variable '{v}' already used by {by_var[v]}")
    by_var.setdefault(v, rid)
def status(rid): return one(rid, "status") or "active"
active = [r for r in order if status(r) != "retired"]
activeset = set(active)

# ---------------------------------------------------------------- sections 5 and 6
for rid in order:
    if len(A[rid]["unit-of-governance-type"]) != 1 or typ[rid] not in TYPES:
        fail(f"{rid}: must have exactly one type from: {', '.join(TYPES)}")
    for k in REQUIRED_ALL + REQUIRED_BY_TYPE.get(typ[rid], []):
        if not A[rid][k]: fail(f"{rid} {var[rid]}: missing required attribute '{k}'")
    for k, holders in HOLDER_TYPES.items():
        if A[rid][k] and typ[rid] not in holders: fail(f"{rid} {var[rid]}: '{k}' is allowed only on {' or '.join(sorted(holders))}")
    if typ[rid] == "process-step" and one(rid, "performer") in ("person", "agent") and A[rid]["script"]:
        fail(f"{rid} {var[rid]}: a process step performed by a person or an agent holds no script (FOUNDATION.md section 6)")
    if typ[rid] == "process-step" and status(rid) != "placeholder" and one(rid, "performer") not in ("person", "agent") and len(A[rid]["script"]) != 1:
        fail(f"{rid} {var[rid]}: a process step performed by its script needs exactly one script")

def is_keydef(d): return is_key_definition(A[d])
keydefs = {}
for k in sorted({k for rid in list(A) for k, vals in list(A[rid].items()) if vals}):
    d = by_var.get(k)
    if d is None or not is_keydef(d):
        fail(f"attribute key '{k}' {NO_KEY_DEFINITION}"); continue
    keydefs[k] = d
    if len(A[d]["cardinality"]) != 1: fail(f"{d} {k}: a key definition needs exactly one 'cardinality'")
def flag(d, k, M=None): return ((M or A)[d][k] or [None])[0] == "yes"

# section 2: column keys follow from declarations alone; section 6: variable is a column key
def column_keys(M, vmap, ordr, act):
    return [vmap[d] for d in ordr if M[d]["value-type"] and d in act and flag(d, "immutable", M) and flag(d, "required", M)
            and (M[d]["cardinality"] or [None])[0] == "exactly-one" and (M[d]["unit-of-governance-type"] or [None])[0] == "definition"]
expected = column_keys(A, var, order, activeset)
if COLUMNS != expected:
    fail(f"records table columns must be record_id followed by the column keys {expected}, found {COLUMNS}")
if "variable" not in COLUMNS: fail("variable must be a column key (FOUNDATION.md section 6)")
declared_required = sorted(var[d] for d in order if is_keydef(d) and flag(d, "required"))
if declared_required != sorted(REQUIRED_ALL):
    fail(f"keys declaring `required` must be exactly FOUNDATION.md section 6's every-record keys {sorted(REQUIRED_ALL)}, found {declared_required}")

def check_values(rid, k, vals, d):
    vt = one(d, "value-type"); card = one(d, "cardinality"); allowed = set(A[d]["allowed-value"])
    n = len(vals)
    if (card == "exactly-one" and n != 1) or (card == "at-most-one" and n > 1) or (card == "one-or-more" and n < 1):
        fail(f"{rid} {var.get(rid)}: '{k}' has {n} values; cardinality is {card}")
    for v in vals:
        if vt == "reference" and v not in ids: fail(f"{rid} {var.get(rid)}: '{k}' = '{v}' is not an existing record ID")
        if vt == "slug" and not SLUG.fullmatch(v): fail(f"{rid}: '{k}' = '{v}' is not a slug")
        if vt == "yes-no" and v not in ("yes", "no"): fail(f"{rid}: '{k}' must be yes or no")
        if vt == "enum" and allowed and v not in allowed: fail(f"{rid} {var.get(rid)}: '{k}' = '{v}' is not an allowed value")
for rid in order:
    for k, vals in list(A[rid].items()):
        if vals and k in keydefs: check_values(rid, k, vals, keydefs[k])
REF_KEYS = {k for k, d in keydefs.items() if one(d, "value-type") == "reference"}

# ---------------------------------------------------------------- section 7: domains
if typ.get(ROOT) != "domain": fail(f"{ROOT} must be the founding domain, of type domain")
elif one(ROOT, "governed-by") != ROOT: fail(f"{ROOT} {var.get(ROOT)}: the founding domain's governed-by must name itself")
for rid in active:
    if typ[rid] != "domain" or rid == ROOT: continue
    parent = one(rid, "governed-by")
    if parent == rid: fail(f"{rid} {var[rid]}: only the founding domain may name itself in governed-by"); continue
    seen, d = {rid}, parent
    while d in ids and typ.get(d) == "domain" and d != ROOT and d not in seen:
        seen.add(d); d = one(d, "governed-by")
    if d != ROOT: fail(f"{rid} {var[rid]}: its broader domains must lead back to the founding domain {ROOT} without a loop")
    if parent in ids and one(rid, "permission") == one(parent, "permission"):
        fail(f"{rid} {var[rid]}: a domain's permission must differ from its broader domain's; use a collection instead")

# ---------------------------------------------------------------- section 3 against each baseline
def git_show(ref, path):
    try:
        out = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        fail(f"--baseline {ref}: cannot read {path} at that commit"); return None
    return decode(out, f"{ref}:{path}")
WORD_CAP = 100
for k_ref, (ref,) in enumerate(args_after("--baseline", 1)):
    bt, ba = git_show(ref, RECORDS), git_show(ref, ATTRS)
    if bt is None or ba is None: continue
    n0 = len(errors)
    bcols, brecs, border, brows, _ = load_dataset(bt, ba, f"{ref}:{RECORDS}", f"{ref}:{ATTRS}", say=lambda m: fail(f"--baseline {ref}: {m}"))
    if len(errors) > n0: continue
    B = merge(bcols, brecs, brows)
    bvar = {r: (B[r]["variable"] or [""])[0] for r in border}
    bact = {r for r in border if (B[r]["status"] or ["active"])[0] != "retired"}
    for c in column_keys(B, bvar, border, bact):
        if c not in COLUMNS: fail(f"column key '{c}' at {ref} is no longer a column key; a column key never stops being one")
    for r in order:
        if r not in border and var[r].startswith("apply-"): fail(f"{r} {var[r]}: no new record takes a name that starts with 'apply-' (FOUNDATION.md section 4, rule 7)")
    imm = {var[d] for d in order if flag(d, "immutable")} | {bvar[d] for d in border if flag(d, "immutable", B)}
    if k_ref == 0:
        for r in order:
            ts = (A[r]["technical-statement"] or [""])[0]
            if r in border and (B[r]["technical-statement"] or [""])[0] == ts: continue
            n = len(ts.split())
            if n > WORD_CAP: fail(f"{r} {var[r]}: its technical-statement, added or edited since {ref}, has {n} words; at most {WORD_CAP} (rule short-technical-statement)")
    def placeless(M, r): return not M[r]["member-of"] and (M[r]["status"] or ["active"])[0] != "retired" and (M[r]["unit-of-governance-type"] or [""])[0] not in ("collection", "call-activity")
    for r in order:
        if (CATALOGUE or int(r[-6:]) > 500000) and placeless(A, r) and not (r in border and placeless(B, r)):
            fail(f"{r} {var[r]}: names no collection in member-of, and did not lack one at {ref} (rule place-every-record)")
    for r in border:
        if r not in ids: fail(f"{r} {bvar[r]}: deleted since {ref}; records are retired, never deleted"); continue
        if (B[r]["status"] or ["active"])[0] == "active" and status(r) == "placeholder":
            fail(f"{r} {bvar[r]}: was active at {ref} and is now a placeholder; an active record does not become a placeholder (FOUNDATION.md section 5)")
        for k in sorted(imm):
            if B[r][k] and sorted(B[r][k]) != sorted(A[r][k]):
                fail(f"{r} {bvar[r]}: immutable '{k}' changed since {ref} from {sorted(B[r][k])} to {sorted(A[r][k])}; retire the record and replace it")

# ---------------------------------------------------------------- references, retirement, graph
for rid in active:
    for k, targets in REF_TARGET_TYPES.items():
        for v in A[rid][k]:
            if v in ids and typ[v] not in targets:
                fail(f"{rid} {var[rid]}: '{k}' must point to {' or '.join(sorted(targets))}, not {typ[v]}")
    refs = [(k, v) for k in REF_KEYS - {"replaced-by"} for v in A[rid][k]]
    ne_src = (one(rid, "name-evidence") or "").split(": ", 1)[0]
    if ne_src in ids: refs.append(("name-evidence", ne_src))
    for k, v in refs:
        if v in ids and v not in activeset: fail(f"{rid} {var[rid]}: '{k}' references retired {v} {var[v]}; repoint it")
for rid in order:
    rb = A[rid]["replaced-by"]
    if rb and status(rid) != "retired": fail(f"{rid} {var[rid]}: only a retired record may have replaced-by")
    if status(rid) == "retired" and rb and rb[0] not in activeset: fail(f"{rid}: replaced-by must name an active record")

graph = {rid: [v for k in GRAPH_KEYS for v in A[rid][k] if v in ids] for rid in order}
steps_of = collections.defaultdict(list)
for rid in active:
    if typ[rid] == "call-activity" and one(rid, "part-of") in ids: steps_of[one(rid, "part-of")].append(rid)
for proc, cas in steps_of.items(): graph[proc] += cas
color = {}
def visit(n, stack):
    color[n] = 1; stack.append(n)
    for m in graph[n]:
        if color.get(m) == 1: fail("dependency cycle: " + " -> ".join(var[x] for x in stack[stack.index(m):] + [m]))
        elif m not in color: visit(m, stack)
    stack.pop(); color[n] = 2
sys.setrecursionlimit(20000)
for n in order:
    if n not in color: visit(n, [])

# ---------------------------------------------------------------- section 5: steps of a process
for rid in active:
    if typ[rid] != "call-activity": continue
    for p in A[rid]["predecessor"]:
        if p == rid: fail(f"{rid} {var[rid]}: a call activity cannot be its own predecessor")
        elif p in ids and one(p, "part-of") != one(rid, "part-of"):
            fail(f"{rid} {var[rid]}: predecessor {p} {var[p]} is not part of the same governance process")
def executed(ca, seen):
    """Process steps a call activity runs, directly or within the process it runs."""
    t = one(ca, "runs")
    if t not in ids or t in seen: return set()
    if typ[t] == "process-step": return {t}
    out = set()
    for c in steps_of.get(t, []): out |= executed(c, seen | {t})
    return out
def earlier(ca):
    out, todo = set(), list(A[ca]["predecessor"])
    while todo:
        p = todo.pop()
        if p in ids and p not in out: out.add(p); todo += A[p]["predecessor"]
    return out
for proc, cas in steps_of.items():
    if not any(not A[c]["predecessor"] for c in cas):
        fail(f"{proc} {var[proc]}: a governance process with steps needs at least one starting step (no predecessor)")
    for c in cas:
        step = one(c, "runs")
        if step not in ids or typ[step] != "process-step": continue
        done = set()
        for e in earlier(c): done |= executed(e, {proc})
        for pre in A[step]["prerequisite"]:
            if pre not in done:
                fail(f"{c} {var[c]}: in {var[proc]}, prerequisite {var.get(pre, pre)} of {var[step]} is not run by an earlier call activity")

# ---------------------------------------------------------------- section 5: outputs, and the rules on what steps need and produce
INTERIM = "--interim" in ARGS
is_output = collections.Counter(one(p, "output") for p in active if typ[p] == "governance-process" and one(p, "output") in ids)
for o, n in is_output.items():
    if n > 1: fail(f"{o} {var[o]}: is the output of {n} governance processes; one record is the output of at most one (FOUNDATION.md section 5)")
def asks(s, produced): return typ[s] == "process-step" and one(s, "performer") == "person" and not (set(A[s]["needs"]) & produced) and not A[s]["prerequisite"]
for rid in active:
    for k in ("output", "contains", "needs", "produces"):
        for v in A[rid][k]:
            if v in ids and typ[v] == "definition" and A[v]["value-type"]: fail(f"{rid} {var[rid]}: {k} names {var[v]}, which is a key definition; name a value or a thing, never an attribute key (FOUNDATION.md section 5)")
    if typ[rid] == "process-step":
        if status(rid) != "placeholder" and not A[rid]["produces"]:
            fail(f"{rid} {var[rid]}: a process step that is not a placeholder needs at least one 'produces' (FOUNDATION.md section 6)")
        for v in A[rid]["needs"]:
            if v in is_output: fail(f"{rid} {var[rid]}: needs {var[v]}, which is the output of a governance process; name each value it uses instead (FOUNDATION.md section 5)")
        for v in A[rid]["produces"]:
            if v in is_output: fail(f"{rid} {var[rid]}: produces {var[v]}, which is the output of a governance process; only that process produces it (FOUNDATION.md section 5)")
            if v in ids and typ[v] == "parameter":
                setter = (one(v, "value") or "").rsplit(", set by ", 1)[-1]
                by_owner, by_step = setter.startswith("the owner"), setter.startswith(("a process step", "the step"))
                if (by_owner or by_step) and by_step == (one(rid, "performer") == "person"):
                    fail(f"{rid} {var[rid]}: produces {var[v]}, which its value says is set by {'a step' if by_step else 'the owner'}; its performer must {'not ' if by_step else ''}be person (rule match-setter-to-performer)")
        if len(A[rid]["script"]) == 1:
            reads = set(re.findall(r"(?<![A-Za-z0-9_])INPUT_([A-Z0-9_]+)", A[rid]["script"][0]))
            named = {var[n].upper().replace("-", "_") for n in A[rid]["needs"] if n in ids and typ[n] == "parameter"}
            if reads != named: fail(f"{rid} {var[rid]}: its script reads {sorted(reads)} but its 'needs' names the parameters {sorted(named)} (rule declare-every-script-input)")
    if typ[rid] == "governance-process":
        out = one(rid, "output")
        if out not in ids and (status(rid) != "placeholder" or steps_of.get(rid)):
            fail(f"{rid} {var[rid]}: a governance process that is active or has steps needs 'output'; until its output is designed, keep it a placeholder without steps (rule define-output-first)")
        if out in ids and not A[out]["contains"]: fail(f"{rid} {var[rid]}: its output {var[out]} needs at least one 'contains' (rule define-output-first)")
def made(ca):
    """What a call activity produces: its step's produces, or the output of the process it runs."""
    t = one(ca, "runs")
    if t not in ids: return set()
    return set(A[t]["produces"]) if typ[t] == "process-step" else set(A[t]["output"])
def supplied(ca):
    """What a call activity makes available to later steps: what it produces, and each value an output among them contains, followed through."""
    out, todo = set(), list(made(ca))
    while todo:
        v = todo.pop()
        if v in ids and v not in out:
            out.add(v)
            if v in is_output: todo += A[v]["contains"]
    return out
def reached(ca, seen):
    """Every run of a process step a call activity causes, directly or within the process it runs, counted each time."""
    t = one(ca, "runs")
    if t not in ids or t in seen: return []
    if typ[t] == "process-step": return [t]
    return [s for c in steps_of.get(t, []) for s in reached(c, seen | {t})]
def in_run(ca, seen):
    """As reached, without what a call activity with an answered-by runs: its questions are already answered, and a step may be reached again through it."""
    t = one(ca, "runs")
    if t not in ids or t in seen or A[ca]["answered-by"]: return []
    if typ[t] == "process-step": return [t]
    return [s for c in steps_of.get(t, []) for s in in_run(c, seen | {t})]
def inside(ca, seen):
    """For each call activity with an answered-by that ca is or leads to: the process steps it runs."""
    t = one(ca, "runs")
    if t not in ids or t in seen or typ[t] == "process-step": return []
    if A[ca]["answered-by"]: return [set(reached(ca, seen))]
    return [s for c in steps_of.get(t, []) for s in inside(c, seen | {t})]
for proc in active:
    if typ[proc] != "governance-process": continue
    cas = steps_of.get(proc, [])
    for c in cas:
        for w in A[c]["wait-reason"]:
            if ": " not in w or not w.split(": ", 1)[1].strip() or w.split(": ", 1)[0] not in earlier(c):
                fail(f"{c} {var[c]}: a wait-reason starts with the record ID of a call activity among its predecessors followed back, then ': ' and a reason (FOUNDATION.md section 5)")
        for w in A[c]["answered-by"]:
            q = one(w, "runs") if w in earlier(c) else None
            if one(c, "runs") not in ids or typ[one(c, "runs")] != "governance-process" or q not in ids or typ[q] != "process-step" or one(q, "performer") != "person":
                fail(f"{c} {var[c]}: an answered-by stands on a call activity that runs a governance process, and names one among its predecessors followed back that runs a person's step (FOUNDATION.md section 5)")
    ran = collections.Counter(one(c, "runs") for c in cas)
    for t, n in ran.items():
        if n > 1 and t in ids: fail(f"{proc} {var[proc]}: {n} of its call activities run {var[t]}; a process runs a record at most once (FOUNDATION.md section 5)")
    out = one(proc, "output")
    if status(proc) != "active" or out not in ids: continue
    for x in [out] + cas + [one(c, "runs") for c in cas]:
        if x in ids and status(x) == "placeholder": fail(f"{proc} {var[proc]}: is active but uses the placeholder {var[x]} (FOUNDATION.md section 5)")
    times = collections.Counter(s for c in cas for s in in_run(c, {proc}))
    starting = {one(c, "runs") for c in cas if not A[c]["predecessor"]}
    produced = {v for s in times for v in A[s]["produces"]}
    askers = {c for c in cas if one(c, "runs") in ids and asks(one(c, "runs"), produced)}
    for c in cas:
        if c not in askers and not askers <= earlier(c): fail(f"{c} {var[c]}: in {var[proc]}, runs before every starting question to a person has been asked (rule order-questions-earliest)")
    for s, n in sorted(times.items()):
        if n > 1 and not asks(s, produced): fail(f"{proc} {var[proc]}: {var[s]} runs {n} times in one run; only a person's starting question may be reached more than once (FOUNDATION.md section 5)")
        if asks(s, produced) and s not in starting: fail(f"{proc} {var[proc]}: {var[s]} asks a person for input but is not run by a starting call activity of this process (rule order-questions-earliest)")
    runs_steps, ahead, waits, maker = {}, collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
    for s in times:
        for v in A[s]["produces"]: maker[v].add(s)
    def steps_run(c):
        if c not in runs_steps: runs_steps[c] = set(in_run(c, {proc}))
        return runs_steps[c]
    def walk(p, came, waited, seen):
        """For each process step of process p, counting the processes it runs: the steps that come before it, and the steps a wait-reason says it waits for."""
        for c in steps_of.get(p, []):
            t = one(c, "runs")
            if t not in ids or t in seen or A[c]["answered-by"]: continue
            b, w = set(came), set(waited)
            for e in earlier(c): b |= steps_run(e)
            for e in [x.split(": ", 1)[0] for x in A[c]["wait-reason"]]:
                if e in ids and typ[e] == "call-activity": w |= steps_run(e)
            if typ[t] == "process-step": ahead[t] |= b; waits[t] |= w
            else: walk(t, b, w, seen | {t})
    walk(proc, set(), set(), {proc})
    def depends(s):
        """Every process step that step s depends on, as definition step-dependence uses the word."""
        out, todo = set(), [s]
        while todo:
            m = todo.pop()
            for n in [x for v in A[m]["needs"] for x in maker[v]] + [x for x in A[m]["prerequisite"] if x in times] + list(waits[m]):
                if n not in out: out.add(n); todo.append(n)
        return out
    later = {s for s in times if one(s, "performer") == "person" and not asks(s, produced)}
    for s in sorted(later):
        for q in sorted((ahead[s] & later) - depends(s) - {s}):
            fail(f"{proc} {var[proc]}: {var[s]} is asked after {var[q]} without depending on it; ask for both together, or state what it waits for in a wait-reason (rule order-questions-earliest)")
    held = set(A[out]["contains"])
    for h in sorted(held):
        makers = [c for c in cas if h in made(c)]
        if len(makers) != 1:
            fail(f"{proc} {var[proc]}: {var.get(h, h)}, which its output contains, is produced by {len(makers)} of its steps; exactly one is required (rule produce-every-output-value)")
    clashes = set()
    for part in [set()] + [s for c in cas for s in inside(c, {proc})]:
        producers = collections.defaultdict(set)
        for s in set(times) | part:
            for v in A[s]["produces"]: producers[v].add(s)
        clashes |= {(v, frozenset(ss)) for v, ss in producers.items() if len(ss) > 1}
    for v, ss in sorted(clashes, key=lambda x: (x[0], sorted(x[1]))):
        fail(f"{proc} {var[proc]}: {var.get(v, v)} is produced by {len(ss)} different steps ({', '.join(sorted(var[s] for s in ss))}); one value has one producing step (FOUNDATION.md section 5)")
    before = {c: earlier(c) for c in cas}
    for c in cas:
        used = set(held)
        for d in cas:
            if c in before[d]:
                for s in reached(d, {proc}): used |= set(A[s]["needs"])
        if not INTERIM:
            for m in sorted(made(c) - used):
                if m in is_output and (supplied(c) - {m}) & used: continue
                fail(f"{c} {var[c]}: in {var[proc]}, {var.get(m, m)} is produced but neither contained in the output nor needed by a later step (rule use-every-produced-value)")
        s = one(c, "runs")
        if s not in ids or typ[s] != "process-step": continue
        have = set()
        for e in before[c]: have |= supplied(e)
        for r in A[s]["needs"]:
            if r not in have: fail(f"{c} {var[c]}: in {var[proc]}, {var.get(r, r)} is needed by {var[s]} but produced by no earlier step (rule supply-every-step-input)")

# ---------------------------------------------------------------- section 4, rule 3: name evidence
sources = by_var.get("terminology-sources")
for rid in order:
    ne = one(rid, "name-evidence") or ""
    src = ne.split(": ", 1)[0]
    if ": " not in ne or src not in ids or sources not in A[src]["member-of"]:
        fail(f"{rid} {var[rid]}: name-evidence must start with a terminology source's record ID and ': '")

# ---------------------------------------------------------------- section 4, rules 5 to 7: mechanical naming checks
names = set(by_var)
for rid in order:
    v = var[rid]
    if not v: continue
    own = v
    if v.startswith("apply-") and typ[rid] == "governance-process": own = v[len("apply-"):]  # a name kept from before: rule 7
    elif v.endswith("-template"):
        own = v[:-len("-template")]
        if typ[rid] != "definition" or own not in TYPES: fail(f"{rid} {v}: '-template' names only a type's writing template")
    if len(own.split("-")) > 4: fail(f"{rid} {v}: a name has at most four own words")
    if v + "s" in names or v + "es" in names: fail(f"{rid} {v}: singular and plural of the same word are both names")

# ---------------------------------------------------------------- rule: no-party-names (mechanical part)
if CATALOGUE:
    for rid in order:
        for c in COLUMNS:
            if personal(recs[rid][c]): fail(f"{rid}: '{c}' contains an email address, handle or link")
    for rid, k, v in attr_rows:
        if k == "script":
            if personal(v, PERSONAL_CODE): fail(f"{rid}: 'script' contains an email address or link")
        elif personal(v): fail(f"{rid}: '{k}' contains an email address, handle or link")

# ---------------------------------------------------------------- rule: no-nested-collections
for rid in active:
    if typ[rid] == "collection" and A[rid]["member-of"]: fail(f"{rid} {var[rid]}: a collection must not be a member of another collection")

# ---------------------------------------------------------------- rule: group-rows-by-record (order of groups)
groups = list(dict.fromkeys(r[0] for r in attr_rows if r[0] in ids))
pos = {r: i for i, r in enumerate(order)}
if groups != sorted(groups, key=pos.get):
    fail("attribute row groups are not in records-table order")

# ---------------------------------------------------------------- rule: plain-language-value (mechanical part)
for rid in active:
    v = value[rid]
    if re.search(r"\b[a-z]+-[0-9]{6}\b", v): fail(f"{rid} {var[rid]}: value contains a record ID")
    ticks = re.findall(r"`[^`]*`", v)
    if ticks and not (typ[rid] == "call-activity" and len(ticks) == 1): fail(f"{rid} {var[rid]}: only a call activity's target may be in backticks")

# ---------------------------------------------------------------- rule: follow-type-template
def sentences(t): return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`'])", t.strip()) if s]
for rid in active:
    v, t, words, ss = value[rid], typ[rid], len(value[rid].split()), sentences(value[rid])
    unquoted = re.sub(r"'[^']*'", "", v)
    problem = None
    if t == "definition":
        if len(ss) != 1 or words > 25: problem = "one sentence of at most 25 words"
        elif re.match(r"^(Each|Every)\b", unquoted) or " must " in unquoted: problem = "no obligation"
    elif t == "rule":
        if len(ss) != 1 or words > 25 or not v.startswith("Each ") or " must " not in v: problem = "'Each ... must ...', one sentence, at most 25 words"
    elif t == "process-step":
        if len(ss) > 3 or any(len(s.split()) > 20 for s in ss): problem = "at most three sentences of at most 20 words"
    elif t == "governance-process":
        if words > 12: problem = "at most 12 words"
    elif t == "call-activity":
        tv = var.get(one(rid, "runs"))
        if len(ss) != 1 or not v.startswith(f"Run `{tv}`"): problem = f"'Run `{tv}`'"
    elif t == "parameter":
        if not re.match(r"^An? .+ naming .+, set by .+\.$", v): problem = "'A value type naming what, set by step or actor.'"
    elif t == "collection":
        if not v.startswith("A collection of the records about "): problem = "'A collection of the records about topic.'"
    elif t == "domain":
        if len(ss) != 1 or words > 25 or not v.startswith("The domain covering "): problem = "'The domain covering ...', one sentence, at most 25 words"
    if problem: fail(f"{rid} {var[rid]}: value must follow the {t} template ({problem})")

# ---------------------------------------------------------------- catalogue-scope rules: file-allowlist, public-domain-dedication
if CATALOGUE:
    try:
        tracked = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True).stdout.decode("utf-8", "replace").split("\0")
    except (OSError, subprocess.CalledProcessError):
        tracked = []
        for d, dirs, fs in os.walk("."):
            dirs[:] = [x for x in dirs if x != ".git"]
            tracked += [os.path.relpath(os.path.join(d, f)).replace(os.sep, "/") for f in fs]
    tracked = [p for p in tracked if p]
    for p in tracked:
        if p not in ALLOWED_FILES and not WORKFLOW.fullmatch(p): fail(f"file '{p}' is not on the allowlist")
    for f in ALLOWED_FILES:
        if not os.path.exists(f): fail(f"missing required file {f}")
    workflows = [p for p in tracked if WORKFLOW.fullmatch(p)]
    if len(workflows) != 1: fail(f"exactly one workflow file is required (found {len(workflows)})")
    else:
        wf = open(workflows[0], encoding="utf-8").read()
        if "VALIDATE_FLAGS: --catalogue" not in wf or "pull_request_target" not in wf:
            fail("the workflow must run on pull_request_target with VALIDATE_FLAGS: --catalogue")
    if os.path.exists("LICENSE") and hashlib.sha256(open("LICENSE", "rb").read()).hexdigest() != LICENSE_SHA256:
        fail("LICENSE is not the unmodified CC0-1.0 text")

# ---------------------------------------------------------------- section 9: the exact text of each governed change, and its approval
def git_text(ref, path):
    """The text of a file at a commit, or in the checkout where ref is None; empty where it is not there."""
    try:
        if ref is None: return open(path, encoding="utf-8", errors="backslashreplace", newline="").read()
        return subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, check=True).stdout.decode("utf-8", "backslashreplace")
    except (OSError, subprocess.CalledProcessError): return ""

def git_paths(ref):
    """Each file of a commit, or of the checkout where ref is None, with its mode, such as 100755 for one that can be run."""
    cmd = ["git", "ls-files", "-s", "-z"] if ref is None else ["git", "ls-tree", "-r", "-z", ref]
    listed = subprocess.run(cmd, capture_output=True, check=True).stdout.decode("utf-8", "replace").split("\0")
    return {x.split("\t", 1)[1]: x[:6] for x in listed if x}

def register_keys(ref, governed):
    """The columns and other attribute keys of each table that has an attributes table beside it, the governance dataset left out."""
    out, paths = {}, git_paths(ref)
    for p in sorted(paths):
        beside = p[:-4] + "-attributes.csv"
        if not p.endswith(".csv") or beside not in paths or p == RECORDS: continue
        head = next(csv.reader(io.StringIO(git_text(ref, p))), [])
        rows = list(csv.reader(io.StringIO(git_text(ref, beside))))
        # A column or key that is a record of the governance dataset is approved there, so its first use in a table is not a change.
        out[p] = [c for c in head[1:] if c.replace("_", "-") not in governed] + sorted({r[1] for r in rows[1:] if len(r) == 3} - governed)
    return out

def change_cards(ref):
    """Each governed change since ref: (group, key, name, old lines, new lines). A line is a key, a space and its whole text."""
    bcols, brecs, border, brows, _ = load_dataset(git_text(ref, RECORDS), git_text(ref, ATTRS), RECORDS, ATTRS, say=lambda m: None)
    B = merge(bcols, brecs, brows)
    names = [{r: (M[r]["variable"] or [""])[0] for r in o} for M, o in ((B, border), (A, order))]
    def lines(M, rid, known, called):
        return [f"{k} {v}" + (f" ({called[v]})" if v in called else "") for k in sorted(M[rid]) for v in sorted(M[rid][k])] if rid in known else []
    out, update = [], ([], [])
    was, now = git_paths(ref), git_paths(None)
    paths = {p for p in {**was, **now} if p in ("FOUNDATION.md", "validate.py") or p.startswith(".github/") or CATALOGUE and p == "README.md"}
    for p in sorted(paths):
        old, new = ([f"{p} (mode {m[p]})\n{git_text(r, p)}"] if p in m else [] for r, m in ((ref, was), (None, now)))
        if old == new: continue
        if CATALOGUE: out.append(("foundation files", p, p, old, new))
        else: update[0].append("".join(old) or p); update[1].append("".join(new) or p)
    for rid in sorted(set(border) | set(order)):
        # The text decides, not the name shown beside a reference: a record renamed elsewhere changes nothing here.
        if rid in brecs and rid in ids and {k: sorted(v) for k, v in B[rid].items() if v} == {k: sorted(v) for k, v in A[rid].items() if v}: continue
        old, new = lines(B, rid, brecs, names[0]), lines(A, rid, ids, names[1])
        if not CATALOGUE and int(rid[-6:]) < 500001:
            update[0].append("\n".join([rid] + old)); update[1].append("\n".join([rid] + new)); continue
        M, called = (A, names[1]) if rid in ids else (B, names[0])
        home = (M[rid]["member-of"] or [None])[0]
        out.append((called.get(home, "in no collection"), rid, called[rid], old, new))
    if update[0]: out.append(("catalogue update", "catalogue-update", f"{len(update[0])} records and files of the adopted catalogue", *update))
    governed = set(names[0].values()) | set(names[1].values())
    was, now = register_keys(ref, governed), register_keys(None, governed)
    for p in sorted(set(was) | set(now)):
        if was.get(p, []) != now.get(p, []): out.append((p[:-4], p, "columns and attribute keys", was.get(p, []), now.get(p, [])))
    return sorted(out, key=lambda c: (c[0], c[1]))

def identity(card):
    """One changed character, old or new, gives another identity."""
    return hashlib.sha256(json.dumps([card[1], card[3], card[4]], ensure_ascii=False).encode("utf-8")).hexdigest()[:32]

def visible(line):
    """Only the plain characters from space to tilde are printed as they are: a backslash as two, every other character as its code, and each space that ends a line as its code."""
    body = line.rstrip(" ")
    return "".join(c if " " <= c <= "~" and c != "\\" else c.encode("unicode_escape").decode() for c in body) + "\\x20" * (len(line) - len(body))

def shown(old, new):
    """Each line that differs. A value of several lines, such as a script, is compared line by line with the one it replaces, under its own key."""
    gone, come = [x for x in old if x not in new], [x for x in new if x not in old]
    if not gone and not come: gone, come = old, new  # only the order differs
    out = []
    first = lambda x: re.split(r"[ \n]", x, maxsplit=1)[0]  # a record folded into an update is headed by its ID alone
    for head in dict.fromkeys(first(x) for x in sorted(gone + come)):
        a, b = ([x for x in side if first(x) == head] for side in (gone, come))
        if any("\n" in x for x in a + b):
            a, b = ([l for x in side for l in x.split("\n")] for side in (a, b))
            tops = [s.pop(0) if s and s[0].startswith(head + " (mode ") else None for s in (a, b)]  # a file's own line, kept out of its line numbers
            if tops[0] != tops[1]: out += [f"{m} {t}" for m, t in zip("-+", tops) if t]
            out.append(f"  {head}, line by line:")
            for l in list(difflib.unified_diff(a, b, lineterm="", n=0))[2:]:
                at = re.match(r"@@ -(\d+)\S* \+(\d+)", l)
                out.append(f"  at old line {at[1]}, new line {at[2]}:" if at else f"{l[0]} {l[1:]}")  # the space keeps a removed line from looking like a card's heading
        else: out += [f"- {x}" for x in a] + [f"+ {x}" for x in b]
    return out

if "--approved" in ARGS and "--cards" not in ARGS:
    print("--approved needs --cards (FOUNDATION.md section 9)"); sys.exit(2)
if "--cards" in ARGS:
    base, files = args_after("--baseline", 1), args_after("--approved", 1)
    start = base[0][0] if base else "4b825dc642cb6eb9a060e54bf8d69288fbee4904"  # git's empty tree: a founding commit, where everything is new
    if base and subprocess.run(["git", "rev-parse", "-q", "--verify", start + "^{commit}"], capture_output=True).returncode:
        print(f"no commit {start} here to compare with"); sys.exit(2)
    given = {l.strip() for (path,) in files for l in (read_text(path) or "").splitlines()}
    group, refused = None, []
    for card in change_cards(start):
        g, key, name, old, new = card
        if g != group: print(f"\n==== Group: {visible(g)}"); group = g
        print(f"\n-- {visible(key)} {visible(name)}: {'new' if not old else 'removed' if not new else 'edited'}")
        lines = shown(old, new)
        if old and new and not any(l.startswith(("- value ", "+ value ", "- technical-statement ", "+ technical-statement ")) for l in lines):
            lines = [f"  unchanged: {l}" for l in new if l.startswith("value ")] + lines  # so a card on a script or a status still says what the record is
        print(*map(visible, lines), sep="\n")
        line = f"Approved {key} {identity(card)}"
        print(line)
        if files and line not in given:
            other = any(x.startswith(f"Approved {key} ") for x in given)
            refused.append(f"REFUSED {visible(key)} {visible(name)}: " + ("its text differs from the text its owner approved" if other else "its owner has not approved its text"))
    if files: print("", *refused, "REFUSED" if refused else "Every governed change has its owner's approval.", sep="\n")
    sys.exit(1 if refused else 0)

# ---------------------------------------------------------------- result
finish(f"{' (catalogue)' if CATALOGUE else ''}" + "".join(f" (baseline {r[0]})" for r in args_after("--baseline", 1)), len(order), len(attr_rows))
