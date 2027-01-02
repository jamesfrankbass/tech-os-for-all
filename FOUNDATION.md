# Foundation

This file is the base that every row in this repository's datasets must conform to. It holds only what has to exist before the first row. Everything else is a record in the tables.

`validate.py` checks this file's requirements on every commit. If this file and `validate.py` disagree, this file is right and `validate.py` must be fixed.

## 1. What binds whom

- Every record here **binds this repository**.
- To any other repository, every record is a **suggestion**. It binds there only once that repository **adopts** it.
- This repository adopts its own catalogue. That is why its rules bind it.
- Each rule's `scope` says where it binds:

| Scope | Binds |
|---|---|
| `catalogue` | The catalogue's own repository only |
| `wherever-adopted` | This repository and every repository that adopts the rule |

## 2. One read format

A **read dataset** is any dataset that is read or processed, here or in an adopting repository. A repository's **governance dataset** is the read dataset of its units of governance. Every read dataset is a pair of tables:

| Table | Columns |
|---|---|
| Records | `record_id`, then one column per column key |
| Attributes | `record_id,attribute,value` |

- A **column key** is an attribute key whose definition declares it `immutable`, `required` and of `cardinality` exactly-one. Each column key is a column of the records table, in the order its definitions appear, and appears nowhere else.
- Every other key is held in the attributes table, one row per value. This includes `value`.
- Where a key is stored follows from its definition alone. A key may become a column key later. A column key never stops being one.
- A read dataset need not hold its whole source. It holds only the records selected for reading.
- Data in any other format, such as a platform's export, is transformed into a read dataset before it is read or processed. Its original format binds no one.
- Every cell holds a value. A key with no value has no row.
- Both tables are UTF-8 CSV files as described in RFC 4180, with a header row and no byte-order mark.
- A value may span several lines when it is quoted.
- Every attribute row names a record that exists in the records table.
- In this repository the governance dataset is `units-of-governance.csv` and `units-of-governance-attributes.csv`.

## 3. Record IDs and change

- A record ID is the dataset's prefix, a hyphen and six digits from 0 to 9, such as `unit-000001`.
- Each dataset chooses one short lower-case prefix and uses it for every record. The catalogue's own prefix is `unit`; an adopting repository chooses another, so its IDs never collide with the catalogue's.
- A record ID never changes and is never reused, even after a record is retired or a draft is rejected.
- A record is never deleted. It is retired instead, by setting its `status` to `retired`.
- A **reference attribute** is a key whose `value-type` is `reference`. It holds a record ID. When a record is retired, every active record that references it is repointed in the same commit.
- Once a record holds a value for an `immutable` key, that value never changes and is never removed. Adding a first value is a change like any other. A different value needs a new record that replaces the old one.
- Earlier versions of a record are read from the repository history. The tables show only the current state.
- Record IDs and names used in a repository before its founding merge belong to no dataset. The founding merge starts the dataset afresh, and that earlier history binds no one.

## 4. Names

A record's `variable` is its name. Other records, scripts and text in backticks use it. It never changes, so it is chosen with care:

1. **Meaning comes from the definition, never from the name.** A person, agent or script uses a key or record only after reading its definition: its `value` and `technical-statement`.
2. **Name the concept, not its context.** A name holds no collection, domain, type, status, scope, owner, tool, vendor, version or date of the record it names. Those are attributes, and views show them.
3. **Use the established term,** cited in `name-evidence` as a terminology source's record ID, `: `, and the reason.
4. **Choose the word by what is named.** Definitions, parameters and other keys are nouns, except that a yes-or-no key names its property and a reference key names its relationship. Governance processes and process steps start with a verb. Call activities are nouns naming what they run. Rules name their constraint. Collections name their topic.
5. **Keep names short and plain:** at most four words, lower case, joined by hyphens, singular for nouns other than collection topics, in British English. Abbreviate only when the abbreviation is the established term.
6. **Keep names distinct.** No two names in a dataset are synonyms, or the same word in singular and plural.
7. **Derive a name only from names that never change.** The only derived names are `<type>-template` for a type's writing template, whose own words are the parent name's, and a call activity's noun for what it runs, which rule 6 does not count as its synonym. The form `apply-<rule>` was given up on 29 December 2026: a record that has it, or an adopted copy of one, keeps it, with the rule's words as its own, and no other record added since takes it, whatever its status.
8. **Never reuse a name,** even after its record is retired.
9. **Test every name before it is approved:** would it still be true if the record moved collection, changed type or was reworded, if the tool behind it changed, or if a second item of the same kind were added?

## 5. The eight unit types

Every record in a governance dataset has exactly one type, in `unit-of-governance-type`:

| Type | Purpose |
|---|---|
| `definition` | Explains one concept |
| `rule` | States one constraint |
| `process-step` | Gives one action |
| `governance-process` | Names one piece of work; once designed, it has one output and the call activities that produce it |
| `call-activity` | Runs one existing process step or governance process as a step of a governance process |
| `parameter` | Names a value that a step or process uses or produces |
| `collection` | Groups records under one topic |
| `domain` | Names an area of authority, with its own owner and approval policy (section 7) |

A record's type may change. If its meaning changes too, it is retired and replaced.

**Steps of a process.**
- A call activity names its governance process in `part-of` and what it runs in `runs`.
- `predecessor` names the call activities in the same process that come directly before it. A call activity with none is a starting step.
- `prerequisite` names the process steps that must be completed before a process step runs, in every process that uses it. In each process, a call activity running a step must have, among its predecessors followed back, one that runs each prerequisite, directly or within the process it runs.
- Call activities with no predecessor path between them are concurrent: they may run in either order or at the same time.
- `predecessor`, `prerequisite`, `output`, `contains`, `needs` and `produces` never form a loop, alone or together with `dependency`, `runs` and `rule-execution`.
- `output` names the one record that defines what a governance process produces, and `contains` names each value that record holds. `produces` names what a process step produces, and `needs` names what it needs. `output` names a definition; the other three each name a definition or a parameter. None of the four names a key definition (section 6).
- One record is the `output` of at most one governance process, and no process step `produces` or `needs` it.
- No two call activities of one governance process run the same record.
- An active governance process uses no placeholder: not its output, its call activities, or what they run.
- In one run of an active governance process, counting the processes it runs, no two process steps produce the same record, and only a person's step that is a `starting-question` is reached more than once, except as the line on `answered-by` below allows.
- In one run of an active governance process, counting the processes it runs, a later question comes after another only where rule `order-questions-earliest` allows it.
- A `wait-reason` starts with the record ID of a call activity among its holder's predecessors followed back, then `: ` and a reason.
- An `answered-by` names a call activity among its holder's predecessors followed back that runs a person's step; its holder runs a governance process. The person's answers there serve as the replies to each person's step inside that process, which asks nothing itself, except for a yes that rule `ask-before-irreversible-action` requires. It writes only its own lines in a register: where a run breaks off, the lines already written stay, and a further run goes on as rule `resume-from-approval` states. In the rules on one run, above, its questions do not count, nor does a process step reached again through it. Two process steps produce the same record only where each is inside a different such process, and each then has its own value of it.
- An active record does not become a placeholder.
- The rules that compare a process's steps with each other and with its output (`produce-every-output-value`, `use-every-produced-value`, `order-questions-earliest` and `supply-every-step-input`) apply to active governance processes; a process stays a placeholder while it is built.

## 6. Required attributes

| Attribute | Required on | Holds |
|---|---|---|
| `variable` | every record | The record's name (section 4). A column key |
| `unit-of-governance-type` | every record | One of the eight types |
| `value` | every record | The record's plain-language statement |
| `technical-statement` | every record | The exact, testable version of the value |
| `governed-by` | every record | The record ID of the one domain that governs it (section 7) |
| `permission` | every record | The record ID of an access policy: a definition stating who may read, approve and change records |
| `name-evidence` | every record | As in section 4, rule 3 |
| `member-of` | every record that is not `retired`, except a `collection` or a `call-activity`. A record that needed one and held none when this row was added may hold none until it is given one | The record ID of a collection; a record may name several |
| `rationale` | rule | The problem the rule prevents |
| `scope` | rule | `catalogue` or `wherever-adopted`, as in section 1 |
| `rule-execution` | rule | The record ID of the governance process that applies the rule |
| `status` | `process-step`, `governance-process` | `active`, `placeholder` or `retired`. Any other record may hold it; with no value it is `active` |
| `script` | `process-step`, unless its status is `placeholder` or its `performer` is `person` or `agent` | The code that performs the step |
| `output` | `governance-process` that is `active` or has steps | The record ID of the definition of the one thing it produces |
| `produces` | `process-step`, unless its status is `placeholder` or `retired` | The record ID of something the step produces |
| `runs` | `call-activity` | The record ID of the process step or governance process it runs |
| `part-of` | `call-activity` | The record ID of the governance process it is a step of |
| `value-type`, `cardinality` | `parameter`, and every key definition | The kind of value, and how many a record holding it may have |

- A **key definition** is a definition that holds `value-type`. Its `variable` is the key.
- Every attribute key used in a table must have an active key definition.
- The keys required on every record are exactly those whose key definitions declare `required`.
- Where a key's values are fixed, its key definition lists each `allowed-value`.
- `runs`, `part-of` and `predecessor` are allowed only on call activities, `wait-reason` and `answered-by` only on call activities, and `prerequisite` only on process steps. A process step whose `performer` is `person` or `agent` holds no `script`. `needs` and `produces` are allowed only on process steps, `output` only on governance processes, and `contains` only on definitions.
- The keys of another read dataset are declared by key definitions in its repository's governance dataset.

## 7. Domains

A **domain** divides authority, never topic. It is an area of activity with its own accountable owner and approval policy.

- The first record of a governance dataset (`<prefix>-000001`) is its **founding domain**. In this catalogue it is **Governance**.
- Every record names exactly one domain in `governed-by`: the most specific domain whose owner and approval policy govern it. The founding domain names itself.
- On a domain, `governed-by` names its broader domain. Domains form one tree: every domain leads back to the founding domain, with no loops.
- A record belongs to its own domain and to every broader domain above it.
- A domain's `permission` differs from its broader domain's. Where the owner and approval policy would be the same, a collection is used instead.
- A rule applies to the records of its own domain and of every narrower domain. A narrower domain may add stricter rules, but none that contradicts a broader one.
- Collections group records for finding and viewing, and may cross domains. Rules `no-nested-collections` and `membership-grants-no-authority` limit them.

## 8. Changing this file

- Only an account named in `amendment-author` amends this file; while none is named, only the account that owns the repository does. An **amendment** is a pull request that changes this file; one from outside this repository's own branches is refused.
- `validate.py`, and anything under `.github/`, change only in an amendment. This file is never deleted.
- An amendment may also change the tables, so a change of format and the data it needs land together. It is checked by its own `validate.py`, except for approval (section 9): `main`'s `validate.py` must still be able to read its tables. A change of format that it could not read therefore lands in two amendments, the first making `validate.py` read both formats.
- A **founding merge** is the merge that first adds this file to `main`. It creates this file together with everything else.

## 9. The validator

`validate.py` checks:
- sections 2 to 7 of this file;
- the rules in the tables that a script can check.

**Running it.** It needs Python 3.8 or later and its standard library only; no network, packages or secrets. Run it with `python3 -I validate.py` from the root of a git checkout. A baseline commit must be present in that checkout.

- `--catalogue` adds the rules whose scope is `catalogue`. The workflow sets it in the catalogue's own repository only.
- `--interim` leaves out rule `use-every-produced-value`, which looks across records that change in separate commits. The workflow sets it for every commit of a pull request except the last, so a producer can be recorded one commit before what uses it.
- `--baseline <commit>` checks against that commit what sections 2, 3 and 5 say never happens: no record deleted, no immutable value changed or removed, no column key dropped, and no active record made a placeholder. It also refuses a record that section 6 requires to hold `member-of` and that holds none, unless the same was so at that commit. Only a baseline shows this, so a founding merge is not checked for it. Without `--catalogue`, the check on `member-of` leaves out the records that came from the catalogue, numbered up to 500000, since the catalogue has checked them. It may be given more than once. The first `--baseline` also checks rule `short-technical-statement` on each `technical-statement` added or edited since that commit.
- `--cards` first checks the format (sections 2 and 3) and prints no card where that fails. It reports nothing else, and prints, from the files themselves, each governed change since the first `--baseline`, or everything as new where none is given: its group, every line of old and new text that differs, with its line numbers where a file or a value of several lines changed, the unchanged value where neither it nor the technical statement differs, and one **approval line** (`Approved`, the record ID, the file or `catalogue-update`, and a code computed from the whole old and new text). With `--approved <file>` it refuses each change whose approval line is not in that file. One changed character gives another code.
- `--dataset <prefix> <records file> <attributes file>` checks another read dataset's format against sections 2 and 3: columns, record IDs and row grouping. It also refuses each key used in either table that has no active key definition (section 6). It reads the key definitions from the governance dataset in the folder it runs in, and fails where that dataset is missing, empty or not in that format.

**The workflow** always comes from `main`, so a pull request cannot change the check that judges it. A branch must contain the latest `main` before it is checked. For a pull request into `main`, it checks every commit against `main` and against the commit before it, using `main`'s `validate.py`, or the pull request's own for an amendment. For a push to `main`, it checks the new commit against the previous one.

**Approval of the exact text.** A governed change is a change to a record of the governance dataset, to this file, `validate.py` or `.github/`, in the catalogue's own repository to `README.md`, or to those columns and attribute keys of any other records table kept with an attributes table that are not records of the governance dataset. In an adopting repository, everything that comes from the catalogue counts as one change: the update. The owner sees each governed change as `--cards` prints it: only a plain letter, digit, sign or space is printed as it is, a backslash as two, and every other character, a tab and each space that ends a line included, as its code. The approval lines of what the owner approved stand in the pull request's description, each on its own line. For an update, the owner's one approval, as rule `catalogue-update-checks` states, stands for all of them, those of changed references in own records included. The workflow gives that description to `--approved` for the last commit, always with `main`'s `validate.py`, for an amendment too, before any code of the pull request runs, and runs again when the description or the branch changes; a run started again by hand reads the description it first had. Where the pull request's base holds a `validate.py` without `--cards`, the workflow refuses it until its branch is updated from `main`. A push to `main` is not checked for approval lines: the repository's settings must allow none but a merged pull request. Approval lines on a pull request from a fork do not count: its commits are first brought into a branch of the repository. This stops a text that differs from what was shown. It cannot stop anyone who may edit the pull request's description from writing an approval line the owner never gave.

**The first run.** A founding merge has no workflow and no baseline on `main` yet. Before merging it, run `python3 -I validate.py` with the repository's flags on the files of the founding commit. Its governed changes are approved as rule `founding-merge-checks` states; no workflow checks their approval lines.

A commit that fails its checks does not merge. For a commit that is not the last of its pull request, those checks leave out what `--interim` leaves out.
