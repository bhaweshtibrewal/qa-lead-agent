# Changelog

All notable changes to QA lead are listed here. Versions follow semantic versioning.

## v0.6.4

- Fixed: a file in which `gate_check.py` could break nothing was left out without a word and the gate was still called good. It is named now as "NOT TRIED".
- Fixed: a Python file saved with a byte order mark had no breaks at all. It is broken like any other now.
- Fixed: `--record` into a folder that does not exist crashed after the whole run. It stops before the run now.
- Fixed: a socket of a running server or a file without read permission crashed the script with exit 1, which means "the gate missed something". Sockets stay out of the copy now. An unreadable file gives exit 2 with its name.
- Fixed: `--max 2` with four files made four breaks. It makes two now and names the files it did not reach.
- Fixed: `#` comments in PHP and `=begin` comments in Ruby were broken as if they were code, which gave false misses.

## v0.6.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.6.2

- The page has a new title: "QA Lead: know if your tests would catch a real mistake". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.6.1

- Fixed: `gate_check.py --break` kept a whole copy of the file for every possible break, so a data file of 1 MB with many numbers could fill the memory. It keeps only the place and the new text now. The breaks it tries stay the same.
- Fixed: `--record` asked `git status` about the project. A folder that came with its own `.git/config` could start a program on your computer that way. It compares the files with the last commit itself now and starts nothing that config names. "With changes not committed" is about the folder you check (`--root`), not about the rest of a larger repo.

## v0.6.0

- New: `scripts/gate_check.py` breaks your code on purpose in a temporary copy, one small mistake at a time. It lists the ones
  your tests did not notice. It also proves a check of one file with a good and a bad example. It never says a gate is fine when
  it could not prove it.
- New: a sample price with weak tests, a worked example made with it and tests.
- Changed: a founder with a coding agent is the default. The table of proof by risk and the verdicts are in `SKILL.md`.
- Changed: `how-we-review.md`, `numbers-and-coverage.md` and `run-evidence-and-freeze.md` are one file now,
  `references/teams-and-long-builds.md`. Nothing was cut.
- `SKILL.md` is shorter and gives a first result before it asks.

## v0.5.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.4.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.3.0

- Added `references/numbers-and-coverage.md`: what was measured, what was skipped and how to word it.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `qa-lead-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
