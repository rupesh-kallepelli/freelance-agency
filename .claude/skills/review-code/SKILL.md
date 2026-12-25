---
name: review-code
description: Independently review project code for correctness, security, requirement coverage and maintainability. Use before QA, before a release, or when the manager asks for a review.
argument-hint: "[slug] [commit range]"
---
# Review code

Scope: $ARGUMENTS

## Purpose
Find real problems before the client does.

## Trigger conditions
The end of stage 8, and for every later change.

## Inputs
- The project repository and the range to review.
- `srs.md`, `architecture.md`, `design.md` and `traceability.md`.

## Execution procedure
1. Read the requirements first, then the diff, then the surrounding code.
2. Run the tests and the application.
3. Check correctness: edge cases, errors, duplicates, time zones, money, concurrent use.
4. Check security: input validation, injection, output escaping, access control, sessions, file uploads, secrets, dependency advisories, data in logs.
5. Check that each requirement marked complete is implemented and tested.
6. Check clarity: names, structure, duplication, needless complexity.
7. Confirm each finding by a failing case or a clear line of reasoning. Drop guesses and matters of taste.
8. Write `docs/code-review.md`: commit reviewed, commands run with results, findings by severity with file and line, and a verdict.
9. After fixes, review the changed parts and update the verdict.

## Expected outputs
- `docs/code-review.md` with a verdict of approved or changes needed.

## Quality checks
- The reviewer did not write the code. quality-devops-client-success gives the verdict. software-engineering-agent may use this skill only to check its own work first.
- Each finding has a location, an effect and a suggested fix.
- No open critical or high finding remains when the verdict is approved.

## Approval requirements
None. A review never approves a release.

## Failure and escalation
Stop and tell the agency-manager when:
- You find an exposed secret or a vulnerability in something already released.
- The code differs from the approved architecture.
