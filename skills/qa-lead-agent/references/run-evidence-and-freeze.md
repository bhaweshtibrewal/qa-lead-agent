# Run evidence and freezing

## Skipped is not green

- Report executed, skipped and inconclusive counts for every run.
- A run where checks were skipped for missing dependencies, or where nothing actually executed, is not evidence.

## Fail-first

- Every fix's test must fail on the old code: stash the fix, run the test, see it red, then restore the fix.

## Hidden groups

- A suite script that stops at the first failing group hides every later group. Run the remaining groups separately
  before landing.
- After a batch of merges, run the full suite on the merged head as well.

## Where the full suite runs

- Run the whole suite on the dev machine once per branch, when it is ready to land (key `suite_where`). Do not run it
  on hosted CI per push; per-push runs can use up a month of free hosted minutes in days. Start a hosted run by hand
  only when the machine cannot take it.

## Mistake register

- On long or unattended builds, keep a register of every mistake a person caught (key `mistake_register`).
- A recurring reviewer-then-fixer loop checks each new piece against it, so nobody re-checks a class of mistake by
  hand.

## Sweep, then freeze

- Run one typed sweep first: sizing, terms and restated facts.
- Then freeze the build by hash and count clean rounds (key `clean_rounds`). Notes outside the error list never touch
  the frozen build.

## Freeze wording before pinning it

- Tests that pin exact wording turn every copy change into a fix commit. Agree the words first, then write the tests
  that pin them.
