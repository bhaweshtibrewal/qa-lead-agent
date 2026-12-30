# Worked example: proof plan and verdict for an invite flow at Company A

Invented company, invented ids. Company A ships team invites. Done when: (1) an admin can invite by email, (2) the
invitee can join from the email link, (3) the admin sees the new member in the members list, (4) an expired link is
refused.

## 1. Risk and strategy

Invites touch permissions, so `severity-and-risk.md` says: automated tests with an outsider test, plus a production
proof run. One exploratory charter on invite links.

## 2. Proof plan (short form)

```text
Environment: production   Deployment: dep-example-41   Commit: 3f9a2c1
Approved by: product owner (test account writes only)

| # | Proves clause | Action | Evidence expected |
| 1 | 1 | Admin test account invites qa-invitee-1 at the test domain | invite id, status pending |
| 2 | 2 | Open link from the test inbox, join | member id, team id |
| 3 | 3 | Admin reloads members list | screenshot showing qa-invitee-1 |
| 4 | 4 | Open a link created 8 days ago | refusal screen, status 410 |

Data created: 2 invites, 1 member row. Cleanup: remove by test-domain email.
Kept data: real team members (never touched).
```

## 3. Record and judgement

| Clause | Evidence line | Result |
|---|---|---|
| 1 | step 1, invite inv-example-88, 09:14 UTC | shown |
| 2 | step 2, member mem-example-12, 09:16 UTC | shown |
| 3 | step 3, screenshot members-after.png, 09:17 UTC | shown |
| 4 | step 4 | missing: the run used a link 2 days old, so it was accepted |

Right code: deployment commit matches the reviewed branch, source diff empty. Cleanup query returns 0 rows.

**Verdict: PARTIAL.** Clause 4 has no evidence. To show it: create an invite, set its expiry in the past in the test
account and open it.

Findings:

```text
1. Major Step 4: expired link should be refused / the run used a link 2 days old. Evidence: step 4 line. Owner: QA.
```

## 4. Exploratory charter result

45 minutes on invite links. One Minor found: "1 members" on the members header. Logged with an owner.

## 5. Second run and hand-back

Clause 4 shown at 11:02 UTC with a 410 refusal. **Verdict: VERIFIED.** The feature joins the ready-to-mark list with
a link to its record. The owner gives the final go.
