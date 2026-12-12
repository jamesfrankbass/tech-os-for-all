# tech-os-for-all

`Tech OS for All` helps people reduce technology risk and reclaim time for their own pursuit of happiness. Human connection, physical health and mental health all require time. 

Technology can give us time back. It can also take time through rising costs, constant change and tools that take longer to manage than the work they were meant to simplify.

**Slow is smooth, smooth is fast.** In the age of AI, you really can start from first principles, build each step on an established foundation, adopt what helps you get time back and theoretically, `set-and-forget`. The dataset provides reusable rules and setup procedures in dependency order.

You choose which proposals to adopt in your repository and set the values that apply there. The governance rules in this dataset apply when changing Tech OS for All itself.

## Start Here

The first rule, `repository-file-limit`, requires exactly three tracked files, all at the repository root. Their names are `README.md`, `units-of-governance.csv` and `units-of-governance-attributes.csv`.

The [units table](units-of-governance.csv) and [attributes table](units-of-governance-attributes.csv) form one dataset. Offline use requires both tables, this README, a local repository with a `main` branch, an AI agent and an authorised human reviewer.

Find the original `create-and-ratify-unit-of-governance` record. Follow its `superseded-by` links to the active governance process. Read its `governance-process-occurrence` references in CSV row order and resolve each occurrence through `derived-from`.

Select the active rules applicable to the staged change. Check `simple-variables-and-values` before `dont-repeat-yourself` and `easy-to-change`. For each `rule-execution` value, follow `superseded-by` to the active unit pointer, resolve its `derived-from` target, and follow any process successor links. Use the rule and candidate as inputs to the compliance assessment. Review and merge once for the entire approved change. For historical lookup, read the stored pointer and its original target without advancing to a successor.

## First-Write Authorisation

For the first write, the repository owner confirms the founding record and identifier allocation rule, approves all three files together, and names the authorised reviewer and writer. Record the approval against the exact revision. The seed is ratified when that revision lands on `main`. It then governs subsequent changes to this repository.

The root is `governance-records`. Its `domain` attribute refers to itself as classification. Only the explicit `dependency` attribute imposes prior declaration order. A series can receive a rule as a runtime input after the series has been declared. This input is a use of the series, so it adds no declaration dependency from the series back to the rule. Keep both tables together in one revision.

Each seed variable has a `variable-assessment` referencing a locally bundled `terminology-evidence` entry on the founding domain record. An assessment may retain a domain-specific name where the compared term would change its meaning. Review that choice before approving the seed. The source summaries are sufficient to replay the recorded comparison offline.

Seed table hashes for review:

- `units-of-governance.csv` · `ad79a7016c8035c9f44fda41f226b0145ac87909076605e36bd86e5a07d57381`
- `units-of-governance-attributes.csv` · `0d8088a9476cb89fee15f5b6e4e0fa471a4a7000438d33564b71218453f53913`

## First New Unit After the Seed

Try defining `merge` from the bundled `branch-integration-terminology` evidence record `unit-000020`. The example is a draft and stays off `main` until approved.

- Proposed value. A merge integrates changes from one or more development histories into the current branch.
- Proposed identifier. `unit-000055` if it is still the next unused identifier when staged.
- Proposed attributes. `variable` = `merge`, `unit-of-governance-type` = `definition`, `domain` = `unit-000001`, `dependency` = `unit-000020`, `ubiquitous-language-alternate` = `branch integration`.
- Record the artificial intelligence agent's terminology assessment on the staged row and use the governance process described in Start Here. For this example the evidence supports the preferred term `merge` and the alternate helps readers recognise it. The approval and merge steps remain human-authorised.
- If the dataset lacks suitable evidence for a different term, hold that proposal until domain evidence is available. The local evidence here supports this example and does not establish vocabulary for every domain.
