# How we review QA work

Review is there to catch real problems. Every extra reviewer costs time and rarely finds more. These are the defaults.
A team can make any of them stricter in its own rules.

## The path for ordinary work

1. **Self-check first.** Whoever ran the proof plan reads the record once against "done when" and fixes gaps before
   handing it up. A record with a missing clause goes back without a review.
2. **One independent judge.** Someone who did not run the steps judges the evidence. They get the plan, the record and
   the deployment and commit. They do not get the runner's opinion of how it went.
3. **Specialists only on a trigger.** Add a security check when the flow touches sign-in, permissions or secrets. Add a
   legal check when it changes policy words. Add one browser run when it changes what a user sees. Nothing else.
4. **One fix round.** Approve it, or return it one time in writing. Later findings ship as tracked follow-ups.
5. **No audit of an audit.** A small fix to a finding gets no second judging. Nobody reviews the review.
6. **Ship first, prove after.** Ordinary work may go live before the proof run. The proof then runs in the background
   and its findings become the one fix round.

## The full path (never lean)

Money, sign-in and permissions, data loss, migrations and legal words keep every check:

- automated tests on changed code and the full suite before release
- a production proof run as `severity-and-risk.md` requires
- a rollback or cleanup path written before the run
- the owner's approval for any production write

## Findings line

Use one line per finding, most serious first. It matches the code review format so one tracker can hold both:

```text
WHERE | severity | problem | fix
```

`WHERE` is `FILE:LINE` for code, or `step <n>` plus the evidence line for a proof run. Severity follows
`severity-and-risk.md`. When a finding moves to a code reviewer, Blocker reads as Critical. Major and Minor keep
their names.

## Decision rules

- When unsure whether a full-path area applies, treat it as applying.
- A passing test proves only what it checks. It is never the whole verdict.
- A judge who finds nothing says so in one line. A review is not graded by how many findings it has.
