# Numbers and coverage

A green result is only as good as what it looked at.

## Coverage first

- Compare items checked with items that exist. Put both numbers in the first line of the report.
- Count partly read items apart from checked ones. Skipped tests follow `run-evidence-and-freeze.md`.
- A bulk run that stops at a size cap can still exit quietly. Count the outputs, not the exit code.
- Items the tool could not check need another method or an open row. Never drop them.

## Numbers

- Name the version, the machine and the date next to each number. If the version changed since, say "not rerun".
- Mark a simulated or stubbed run inside the raw file and in the report. Never put it in one table with real runs.
- Keep the raw runs. Build the report from them with a script, so a number cannot be typed wrong.
- Compare like with like: same input, same limits, same moment.

## Flags and scores

- Open the flagged line before you accept a severity. Text that warns about an attack can look like the attack.
- Report how many flags you opened and how many you did not.
- State what a clean result does not prove.

```
CHECKED: <n> of <total>     PARTLY: <n>     NOT CHECKED: <n, listed in <file>>
KIND: real | simulated     VERSION: <id>     DATE: <date>
FLAGS OPENED: <n> of <n>     REAL ISSUES: <n>
DOES NOT PROVE: <one line>
```
