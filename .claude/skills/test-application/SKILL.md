---
name: test-application
description: Plan and run functional, integration, regression, accessibility and security-oriented tests, save raw evidence and report defects. Use before release, after fixes, or to verify a requirement.
argument-hint: "[slug]"
---
# Test an application

Project: $ARGUMENTS

## Purpose
Give the owner an honest basis for deciding whether to release.

## When to use
Stage 10, after each defect fix, and before each maintenance release.

## Required inputs
- `srs.md`, `design.md`, `traceability.md`, and a build that runs.

## Steps
1. Write `docs/test-plan.md` from the template. Give each requirement at least one `TC-` case, including a failure case for each Must requirement.
2. Record the commit, environment, versions and test data. Use fake data only.
3. Run the automated suite. Save the unedited output to `docs/test-evidence.txt`, with the command and commit.
4. Test the main journeys as a user. Use a browser tool or Playwright if available. If neither is, mark those cases "not run".
5. Check keyboard use, labels, contrast and small screens.
6. Check security basics on the local build: wrong user, missing login, hostile input, oversized input, exposed errors, dependency audit. Never test a system without permission.
7. Report each defect as `BUG-` with steps, expected and actual results, severity and evidence. Send it to the developer through the manager.
8. After fixes, run the failed cases again, then the whole suite once.
9. Update the test ids in `traceability.md`. Write `docs/test-report.md` with counts of passed, failed and not run, open defects, and a recommendation.

## Expected outputs
- `test-plan.md`, `test-evidence.txt`, `test-report.md`, and defects.

## Quality checks
- Counts in the report match the evidence.
- Everything not tested is listed with its risk.
- No test was weakened or skipped to pass.

## Escalate when
- A critical or high defect is open at the planned release.
- A requirement cannot be tested as written.
- Testing would need production access or real personal data.
