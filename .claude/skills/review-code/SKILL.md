---
name: review-code
description: Independently review project code for correctness, security, requirement coverage and maintainability. Use before QA, before a release, or when the manager asks for a review.
argument-hint: "[slug] [commit range]"
---
# Review code

Scope: $ARGUMENTS

## Purpose
Find real problems before the client does.

## When to use
The end of stage 9, and for every later change.

## Required inputs
- The project repository and the range to review.
- `srs.md`, `architecture.md`, `design.md` and `traceability.md`.

## Steps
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
- The reviewer did not write the code.
- Each finding has a location, an effect and a suggested fix.
- No open critical or high finding remains when the verdict is approved.

## Escalate when
- You find an exposed secret or a vulnerability in something already released.
- The code differs from the approved architecture.
