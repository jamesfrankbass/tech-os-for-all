# tech-os-for-all

A catalogue of proven ways to set up and run work with people and AI agents. Use what fits, and skip what doesn't. It exists to save people time: a decision is made once, takes effect everywhere it applies, and does not come back as a fault.

## What to aim for: set-and-forget

The truest sign that a tech risk is gone is that the thing exists and runs on its own, fully automated, without you. The test: would it continue to do its work after you have died, with nobody acting in your place? That is `set-and-forget`. A bill nobody pays or a key nobody renews is enough to fail it.

Passing shows that, on the day of the test, nothing rested on you or on anyone acting for you. What runs on its own can still lose or leak data, cost more than you agreed, or be hard to replace, so those are judged apart. A step you keep for yourself as a safeguard may stay, with its reason written down, but where the thing stops without that step, it does not pass.

## How to use it

- **Start with [FOUNDATION.md](FOUNDATION.md).** It sets the one format every read dataset follows, how records are identified, named and changed, and how the checks run.
- **Starting with nothing?** You need two things first: your own account at a repository host, and an AI agent program that can reach it. Then ask your agent to read this page and run `adopt-catalogue`.
- **Nothing here binds you until you adopt it.** [FOUNDATION.md section 1](FOUNDATION.md#1-what-binds-whom) explains who is bound by what.

## What's in it

The catalogue lives in two tables:
- [`units-of-governance.csv`](units-of-governance.csv): one row per record, holding its record ID and its name.
- [`units-of-governance-attributes.csv`](units-of-governance-attributes.csv): everything else about each record, including its plain-language `value` and a precise `technical-statement` for agents.

Records are grouped into topics called collections.

Each rule names the process that applies it. `confirm-repository-setup`, `adopt-catalogue`, `take-catalogue-update`, `handle-request`, `triage-request`, `prepare-proposed-change`, `close-request`, `confirm-estate-register`, `confirm-server`, `conduct-grill-session`, `conduct-build-session`, `conduct-session`, `review-tech-estate`, `stress-test`, `red-team`, `hold-agent-vote`, `check-exposed-secret`, `check-weak-sign-in`, `check-excess-access`, `check-known-vulnerability`, `check-public-exposure`, `check-unsafe-setting`, `check-hijack-risk`, `check-agent-manipulation`, `check-intrusion-sign`, `check-recovery-gap`, `check-deception-attempt` and `audit-estate-security` are the working processes. The other processes are **placeholders** until their steps are added and the condition their own record states is met or, where it states none, a trial run, as `try-process-before-use` states, leaves no guess.

## Confirm your repository is set up

A repository is the shared folder where your records live, with the full history of every change. You are its **owner**: you decide on every change. Anyone who uses it and may not change it is a **repository user**: what they ask to have changed reaches you as a request. Your AI agent is the **authorised writer**: it does the typing, checking and filing.

Once a repository has had its founding merge, the process `confirm-repository-setup` checks three things, corrects what it can, and tells you exactly what is left:

1. **Your agent can work.** It acts through your own account, which may administer the repository, and can change it.
2. **Every change is checked.** The validator has passed on the main branch and is allowed to run on each proposed change. Workflows can only read, and only the accounts you name may amend the foundation.
3. **The main branch is protected.** It refuses deletion, rewritten history, and any change that has not passed the check in a pull request.

You are asked for at most three things:

1. Connect your account to your agent.
2. Confirm or correct three suggested values, in one reply.
3. Do the actions your agent lists, if any are left that only you can do.

Your agent does everything else. Ask it to "run `confirm-repository-setup`" whenever you like: a run changes nothing that is already correct. Where your agent cannot check an action, it keeps your yes in the repository, so a later run does not ask you again.

To start a new repository, ask your agent to "run `adopt-catalogue`". You confirm a few suggested values and approve adopting this catalogue, in one reply. Your agent creates the repository and copies the catalogue in under your own record prefix, after showing that the copy is exact. It then runs the checks above. Some of them can only finish once the new repository's first check has run, so your agent runs them again.

To bring a repository that adopted this catalogue up to date, ask your agent to "run `take-catalogue-update`". Your agent tells you what the later copy adds, changes and retires. You confirm a few suggested values and approve the update, in one reply. Your agent then shows that your copy is untouched, takes the later copy and runs the checks above again. Your own records are kept. Only a reference to a record the catalogue retired is pointed at its replacement, and you see each one before you approve. Your own records are numbered from 500001, so they never clash with the catalogue's. A repository whose own records have lower numbers adopts the catalogue afresh instead of taking an update.

**One thing to know.** Your agent works through your account, so the repository host cannot tell the two of you apart. The protection guards against mistakes. What keeps decisions with you is that your agent follows these rules and leaves a record of every change.

Each of these processes works the same whoever owns the records, one person or an organisation. Whoever holds the access the work needs acts as the owner: connect your agent to your own host account, which must be allowed to administer the repository, or to create it where it is new. Their records are in the collection `repository-setup`. The rules for keeping every process this short are in `process-design`.

## Keep a register of what you rely on

In a private repository that adopted this catalogue, ask your agent to "run `confirm-estate-register`". Your agent shows one checklist of the services, data stores, tools and AI agents it can find, with the ones it can fill in listed first. You confirm those with one word, or correct and add lines, in one reply. Your agent writes the register, which never holds a password or code, and lists the details still missing.

## Review what you rely on

In a private repository that holds such a register, ask your agent to "run `review-tech-estate`". Your agent looks at each thing in the register where it is held, and changes nothing while it looks. It writes a private report of what is still as declared, what differs, what it could not see, the monthly cost, what falls due within 60 days, which scheduled tasks failed or stopped, and which assets no recent backup report covers. Where something needs your answer, it asks once, with everything in one message, and writes in the register only what you approve. A review is due every 30 days, or at the interval you set, up to 60. Ask for it then, or at any time.

## Run work on a server you control

In a private repository that adopted this catalogue, ask your agent to "run `confirm-server`". Your agent gives you a text that builds a server, and guides you through your provider's screens. You create the machine, add the key it shows to your repository, and reply when both are done. The server then runs the scheduled tasks in your task register with nobody present and reports each result, which your agent checks.

## Set up everything you rely on

In a private repository that adopted this catalogue, ask your agent to "run `confirm-tech-estate`". Your agent stops for you at most twice, beside the session setup of each agent, each message you paste to one it cannot start itself, and each act only you can do. First it shows every open choice in one list, each with its reason and the answer it recommends; one yes accepts them all. Then it lists what only you can do, provider by provider, each with its link. After that it runs each step you want, in order, and does not ask again for an answer you gave. What must wait for something else is left for a further run. The steps cover your repository, its register, organisations, people, the repositories your agents write their sessions to, server, the session setup of each agent, AI agents, keys, look and feel, tools, the fields their replies hold, data, views, classifiers, the phone copy, files, domain names, pages, entry options and back-ups, and end with a review of the whole. When it finishes, and at each stop after its first run, it shows every step as one numbered list, each marked confirmed, not needed, not built, waiting on you, waiting or not run. You say once which steps you do without. The process is a placeholder until every process it runs is active and it has run once in an adopting repository.

## Run a session with your agent

Give your agent one short instruction file that says where the records it opens with are read, and restates no record. It also holds that the agent follows `conduct-session` and its rules, the values you set, and where your records and the session's written state are kept. The agent reads how to act from the records, so no rule in the file goes out of date.

Ask your agent to "run `confirm-session-setup`" to have its program hand it these records as each session opens, and check that each reply holds its parts. It shows you what it would add to its own program, waits for one yes, and proves it in a new session. Each person who works with an agent does this once for each program on each machine, or one run covers every account of a group that the program's settings reach, approved by the person who may change those settings. The process is a placeholder until it has run once in an adopting repository.

Process `conduct-session` then runs each piece of work you ask for in these steps. A question gets an answer and nothing more; it is not a run.

1. You say what you want.
2. Your agent finds the process that governs that work and names it, or says that there is none.
3. Where you brief a process, your agent finds out whether it exists already. If you keep your own repository and may write to this catalogue, a process the catalogue lacks is built here first, unless you say otherwise or no other repository could use it.
4. It settles what kind of session it is: a goal, a grill or a build.
5. It quotes why you want it, and states the goal in one sentence, with the checks that will show it is reached.
6. Where the session is a grill or a build, that process runs here as a step of its own.
7. It does everything else it can without you, and stops only for what you alone can give.
8. You say whether the goal is reached. Your yes closes the run as confirmed. You can stop it at any time.

For a goal, your agent tells you the goal before it changes anything and starts work without waiting. In a goal or a grill each reply opens with the same parts in the same order: the link to the page of the session, where there is one; the progress; how full the session is; what it needs from you; and what that decides. The details follow. It shows you, and asks, before any action that cannot be undone, spends money or reaches another person. It asks you each question once, tells you only what is new since its last reply, and gathers the results of work in the background into one reply where they can wait. It checks whatever it asks you to decide against every rule that binds it and what you want it for, repairs what fails, and says what it could not check. Where it asks you to approve several things, it puts them in named groups, each approved in one go, and leaves out of that yes whatever is doubtful, needs an answer or needs a yes of its own. It keeps a written state, and offers to continue in a new session only when the session is above the limit you set, its program has shortened what it holds, or you ask.

Say "grill me" to have a plan or idea tested by question until it is agreed (`conduct-grill-session`). Your agent then makes it whole, shows you the finished work once, and merges it when you say yes. It is kept for later only where you say so. Ask for something to be built or fixed and the build goes through fixed steps, with proof run by an agent that did not build it where one can be started, and marked not independent where not (`conduct-build-session`). Their records are in the collections `agent-session`, `grill-work` and `build-work`. A record that an owner's change adds is drafted in words that suit any repository, and in the catalogue first where that owner may write there, unless it is for one repository alone.

### Let agents test and decide before you do

Your agent stops for you at most twice in a goal or a grill: once for everything it needs, once for your final approval of the finished work. It stops again only for something that only you can give, do or decide and that it could not have asked first, and it notes why. To get there it uses fresh agents, which have seen nothing of the session.

- **`stress-test`** finds where a plan fails, what it overlooked and what it contradicts.
- **`red-team`** attacks a plan as the other party would.
- **`hold-agent-vote`** settles the open choices that would otherwise stop you. You set how many agents vote and how many must agree: five of five, unless you say otherwise. One voter who says you must be asked is enough to leave a choice open. Where a choice stays open, can be undone and is not yours alone, your agent takes the answer easiest to undo and shows you at the end; otherwise it waits for you.

No vote decides a goal, a merge, exact wording, a value you set, or anything that cannot be undone, spends money or reaches another person. Your final approval shows what was settled by vote and what the vote left unsettled, and you can overturn any of it. Where your agent's program allows it, a program logs each run with what it cost. In a grill, your agent proposes the reason from your own words and asks every question it can foresee in the same message. What you approve at its end is the finished work, never a summary of it, and your yes merges it. Where you leave one item out, the rest merges at once. The records are in the collections `decision-testing` and `grill-work`.

## Changing this repository

Everything here changes by one route, for people and agents alike. An ask to draft a record takes it too, however small, and ends in the finished change unless you say it stops at the draft. An ask to propose one ends as that request, holding the whole text.
1. **Ask.** Open an issue that says what you want and why, or tell your agent. The issue is the log of the work, never its result. An agent opens it before it shares anything for it; a draft only you and your agents can read may come first. It holds no secrets or private details, and where others can read it, the agent shows you its text and asks first.
2. **Triage.** The owner accepts the request with a priority of now, next or later, or declines it. Work the owner settles with their agent in a session is accepted by that, and starts at once, unless they park it. Process `triage-request` does this.
3. **Draft and review.** Requests are worked highest priority first, one at a time or several in one closing batch, unless the owner says to start one now. Each record drafted has its own sub-issue. Process `prepare-proposed-change`, in the collection `approval`, drafts the change, then has two fresh agents check it against every rule and repairs what they find, until neither finds anything that must stop it.
4. **Decide and merge.** Every change is a reviewed pull request, decided by the owner, who is shown the exact old and new text. The check refuses text that differs from what the pull request's approval lines state. Process `close-request` merges it and closes the request.

Process `handle-request` joins these steps. The records are in the collection `request-handling`.

Before any other work that changes or proposes something, an agent names the process that governs it, or says that there is none: rule `follow-applicable-process`.

[FOUNDATION.md section 8](FOUNDATION.md#8-changing-this-file) covers changes to the foundation itself.

## Licence

[CC0-1.0](LICENSE): public domain. Use it freely.
