<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="QA Lead Agent: Your tests are green. See which mistakes they would let through. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# QA Lead: know if your tests would catch a real mistake

AI agent skill for any AI assistant or agent.

<h3>Your tests are green. See which mistakes they would let through.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.6.3" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/qa-lead-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of gate_check.py: it makes 15 small mistakes in a copy of a price file and the green tests notice 8. The other 7 are listed with their line." width="100%"></picture></p>

</div>

**QA Lead Agent** is a free, open-source AI agent skill. It shows which mistakes your tests would let through, turns features into proof plans and decides when a feature can be called verified. It runs the release test gate and a flaky-test register. It works in any AI assistant or agent that loads the open Agent Skills format, local agents included (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>Six checks later</h3>

<img align="right" src="assets/row-1.svg" alt="Six checks later: a captured run" width="470">

The missing tests are named one by one. What is left changes nothing and is written down as such.

<br clear="all">

<h3>A verdict for each promise</h3>

<img align="right" src="assets/row-2.svg" alt="A verdict for each promise: quoted from the worked example" width="470">

A feature is verified only when every clause of it was shown.

<br clear="all">

<h3>Proof sized by the risk</h3>

<img align="right" src="assets/row-3.svg" alt="Proof sized by the risk: quoted from the worked example" width="470">

A feature that touches money, sign-in or permissions gets heavier proof than a copy change.

<br clear="all">

<h3>Flaky tests tracked, not ignored</h3>

<img align="right" src="assets/row-4.svg" alt="Flaky tests tracked, not ignored: quoted from the worked example" width="470">

A failing test is rerun alone first. One that passes alone is registered with an owner.

<br clear="all">

**What it won't do:** running the plan or writing the tests (use the [QA Engineer Agent](https://github.com/bhaweshtibrewal/qa-engineer-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

1. **Tests that notice.** `gate_check.py` breaks the code in a copy and lists the breaks the tests did not see.
2. **A verdict on "done".** One row per promise, then VERIFIED, PARTIAL or FAILED with what is missing.
3. **Proof by risk.** Money, sign-in and deleting need a run in the live product. A small setting needs a test.
4. **A plan.** At most ten steps, the risky ones first, each with the evidence to keep.
5. **GO or NO-GO.** A release gate with the open lines on top.
6. **Tests that fail sometimes.** Run alone first, then registered or fixed.
7. **Checks you can trust.** Seven rules and a record of when each was last seen red.
8. **With other people.** Review with one judge, coverage numbers and freezing a build.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/qa-lead-agent
cd qa-lead-agent/skills/qa-lead-agent/scripts/sample
python3 ../gate_check.py --gate "python3 check_price.py" --break price.py | sed -n '2p;4,99p'
python3 ../gate_check.py --gate "python3 check_price_after.py" --break price.py | sed -n 2p
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/qa-lead-agent
```

It works in any AI assistant or agent that loads the open Agent Skills format. The routes are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any AI assistant or agent that speaks MCP with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
npx -y bhaweshtibrewal-crew --only qa-lead-agent
# the whole crew
npx -y bhaweshtibrewal-crew
```

Add the line as an MCP server in your assistant's settings. Setup lines for each kind of client are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

You get a first result from what you point at, before any question. Then the skill reads `.crew/profile.md` (shared by every
crew member) and `.crew/qa-lead-agent.md` if they exist, asks at most 3 short questions with defaults and offers to save the
answers. Say "skip" to use the defaults or "reconfigure" later. It never stores a secret (only the name of an environment
variable) and never overwrites a line you edited.

## How it works

1. The skill is one folder: `skills/qa-lead-agent/SKILL.md`, one script with a sample and reference files that load only when a step
   needs them.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It gives a first result, then asks only for what is missing.
4. The script is Python (standard library). It runs the test command you give it in a temporary copy and leaves your files alone.

## Rules it follows

From `SKILL.md`, word for word:

- A gate nobody has seen red proves nothing when it is green.
- Passing tests and reading the code are not enough to call a feature verified.
- Skipped is not passed. Say how many ran, how many were skipped and what was not looked at.
- Never invent facts, numbers or quotes. No evidence means PARTIAL, however good it looks.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "Write a proof plan for the new invite flow."
- "Here is the proof record. Can we mark this feature verified?"
- "Set up a release gate for this week's release."
- "These three tests fail sometimes. What do we do?"
- "List what is ready to mark done and what still needs proof."
- "Can we trust this new CI gate?"
- "This shipped yesterday. Judge the background proof run and list what goes in the one fix round."

## Example prompts

```text
Write a proof plan for the team invite flow. Done when: an admin can invite by email, the invitee can join and
the admin sees them in the members list.
```

```text
Here is the proof record for the invite flow. Judge it and tell me if it is VERIFIED, PARTIAL or FAILED.
```

```text
Run the release gate for the v2.3 branch and list what blocks it.
```

```text
We added a CI check that blocks merges with broken links. Prove it red once and tell me what it cannot see.
```

</details>

<details>
<summary><b>What it does not do</b></summary>

## What the script does not do

`gate_check.py` works with any test command and changes only a copy of your project. It does not see behaviour nobody wrote a line for,
settings and layout. A few breaks change nothing a customer could notice. Tests that write to a real database or send mail do it
here too, so look first.

</details>

<details>
<summary><b>Use it with any AI assistant or agent</b></summary>

## Use it with

QA Lead Agent is one folder in the open Agent Skills format (`skills/qa-lead-agent/SKILL.md`), so any AI assistant or agent that loads that format can use it as a skill. This repo's CI checks the format with the Agent Skills validator.

| Where you work | How to add it |
| --- | --- |
| A coding agent that loads skills | Copy `skills/qa-lead-agent/` into `.agents/skills/` in the project or `~/.agents/skills/` for every project, or into the skills folder your agent's docs name |
| An assistant with a plugin marketplace | `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install qa-lead-agent@bhaweshtibrewal` |
| A chat assistant that takes skill uploads | Upload the folder, a `.zip` of it (ready on the [latest release](https://github.com/bhaweshtibrewal/qa-lead-agent/releases/latest)) or `SKILL.md` as a skill, with code execution on where it asks |
| A chat assistant without skills | Add `SKILL.md` to a project and ask it to follow the file |
| Any assistant that speaks MCP | Add `npx -y bhaweshtibrewal-crew --only qa-lead-agent` as an MCP server |
| A local agent on a local model | Copy the folder into the agent's skills folder, the same way as a coding agent |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions |

One copy into the shared `.agents/skills/` folder serves every agent that reads it:

```bash
git clone https://github.com/bhaweshtibrewal/qa-lead-agent
mkdir -p ~/.agents/skills && cp -R qa-lead-agent/skills/qa-lead-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. Some hosted assistants give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is QA Lead Agent?

QA Lead Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It turns features into proof plans, judges evidence and decides when a feature can be called verified. Runs the release test gate and a flaky-test register.

### Does QA Lead Agent work with my AI assistant?

Yes. QA Lead Agent is a skill in the open Agent Skills format, so any AI assistant or agent that loads `SKILL.md` folders can use it: coding agents, chat assistants that take skill uploads and local agents. One that does not load skills can follow `AGENTS.md`. Every route is under [Use it with](#use-it-with).

### Can QA Lead Agent run with a local model?

Yes, through any local agent that loads skills. Copy the folder into `~/.agents/skills/` (or the folder that agent's docs name), then start the agent on a local model.

### How is QA Lead Agent installed?

Run `npx skills add bhaweshtibrewal/qa-lead-agent`. The other routes are under [Install](#install): a plugin marketplace, a manual copy or `AGENTS.md`.

### Is QA Lead Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install qa-lead-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/qa-lead-agent
/plugin install qa-lead-agent@qa-lead-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/qa-lead-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/qa-lead-agent
cp -R qa-lead-agent/skills/qa-lead-agent ~/.agents/skills/
```

For one project only, copy into `<project>/.agents/skills/` instead. An agent that reads skills from another folder names it in its docs.

### 5. Any other AI assistant or agent

Copy `skills/qa-lead-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The routes are
under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/qa-lead-agent/SKILL.md          the workflow (Agent Skills format)
skills/qa-lead-agent/references/       playbooks, templates and checklists
skills/qa-lead-agent/references/teams-and-long-builds.md   reference
skills/qa-lead-agent/scripts/   the gate check and a sample with weak tests
tests/                            plain-assert tests (python3 tests/run_all.py)
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
python3 tests/run_all.py   # the tests: standard library only, no network
pip install skills-ref && agentskills validate skills/qa-lead-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/qa-lead-agent/issues/new?template=agent-got-it-wrong.yml&agent=QA%20Lead%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/qa-lead-agent/edit/main/skills/qa-lead-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

QA Lead Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
