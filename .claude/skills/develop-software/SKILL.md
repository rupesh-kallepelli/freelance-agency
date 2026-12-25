---
name: develop-software
description: Implement an assigned part of a client application with tests, security controls and small commits. Use for features, defect fixes and approved changes.
argument-hint: "[slug] [requirement or defect ids]"
---
# Develop an application

Assignment: $ARGUMENTS

## Purpose
Deliver working, tested code that meets named requirements.

## Trigger conditions
Stage 8, for defects found in stage 9, and for approved changes.

## Inputs
- Approved `design.md`, `architecture.md` and `srs.md`.
- The requirement or defect ids, and the folders or files assigned to you.

## Execution procedure
1. Read the assigned requirements, the design and the API contract. Read the existing code before adding to it.
2. For a new project, run `python scripts/agency.py project init <slug>`. It adds a starter README, `.gitignore`, `.env.example` and docs folder in a new git repository. Work on a branch per feature.
3. Work on one requirement at a time. Turn its acceptance criteria into tests first where practical.
4. Write the simplest code that passes and fits the surrounding style.
5. Handle bad input, failures and permissions as part of the feature.
6. Run the tests, linter and build. Run the application and use the feature.
7. Update `docs/traceability.md`: requirement, implementation file, test id.
8. Check each new dependency: licence, maintenance and known vulnerabilities.
9. Read your own diff. Remove debug code, dead code and secrets. Commit with a message that names the requirement.
10. For a defect, first write a test that fails because of it. Then fix the cause.

## Expected outputs
- Committed code and tests, updated traceability, and setup instructions that work.

## Quality checks
- Tests pass in this session, and you can show the output.
- No secrets, real client data or unexplained dependencies are in the repository.
- A new person can start the project from its README.

## Approval requirements
None for local work. The guard asks before a push. Paid services, real credentials and production data need approval first.

## Failure and escalation
Stop and tell the agency-manager when:
- The design or contract is wrong or incomplete.
- The work needs a paid service, a real credential or production data.
- A requirement would take much longer than estimated.
