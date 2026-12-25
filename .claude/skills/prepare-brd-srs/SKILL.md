---
name: prepare-brd-srs
description: Turn discovery findings into a business requirements document and a software requirements specification with user stories and acceptance criteria. Use after discovery or for an approved change.
argument-hint: "[slug]"
---
# Write the BRD and SRS

Client: $ARGUMENTS

## Purpose
State why the project exists (BRD) and what the software must do (SRS), clearly enough to price, build and test.

## Trigger conditions
The end of stage 5, and when an approved change alters requirements.

## Inputs
- `profile.md` and `discovery.md` with answers from the client.

## Execution procedure
1. Write `brd.md` from the template: problem, goals with measures, people affected, scope, out of scope, limits, risks.
2. Write `srs.md` from the template. Number functional requirements `FR-01` and non-functional requirements `NFR-01`. Never reuse a number.
3. For each requirement give the source (a discovery answer or a labelled assumption), a priority (Must, Should, Could), and acceptance criteria in Given, When, Then form.
4. Write a user story for each main user task, and link it to its requirements.
5. Include failure cases: wrong input, no connection, duplicates, no permission, empty data.
6. Set measurable non-functional requirements for performance, security, privacy, accessibility, browsers and backup.
7. Describe the data kept, why it is needed, how long, and who can see it.
8. Compare both documents with discovery line by line. List open questions with an owner for each.

## Expected outputs
- `business/clients/<slug>/brd.md` and `srs.md`.

## Quality checks
- Every requirement has an id, a source, a priority and a testable criterion.
- Every Must requirement supports a goal in the BRD.
- Assumptions are labelled, and each has a question.

## Approval requirements
None to write them. `send_message` to send them to the client.

## Failure and escalation
Stop and tell the agency-manager when:
- An open question would change cost, architecture or legal duties.
- The client asks for something unlawful, deceptive or unsafe.
