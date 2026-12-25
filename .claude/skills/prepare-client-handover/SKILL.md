---
name: prepare-client-handover
description: Prepare the handover pack for a completed project, including user guide, access list, operations, support terms and sign-off. Use when a project is deployed or ends.
argument-hint: "[slug]"
---
# Hand over to the client

Project: $ARGUMENTS

## Purpose
Leave the client able to use, run and own what they paid for.

## Trigger conditions
Stage 11, or when a project ends early.

## Inputs
- The completed deployment checklist, test report, architecture and proposal.
- The names of the client's users and administrators, by role.

## Execution procedure
1. Compare what was delivered with the approved proposal. List each item as delivered, changed or not delivered.
2. Write the user guide as tasks the client's staff do. Follow each instruction in the real application.
3. Write the operations section: where it runs, how to deploy, back up, restore and roll back.
4. Complete the client acceptance checklist, and link the source code, architecture and deployment documents.
5. List every account, licence, domain and renewal date, with its owner. Put no passwords in it. Say how the owner will transfer access.
6. List known defects and limits plainly.
7. Describe support: period, contact, response times and what is included, as approved in the proposal.
8. Fill `docs/handover.md` from the template. Fill the first `docs/maintenance-report.md` as a baseline and plan.
9. Request `client_delivery` approval for `projects/active/<slug>/docs/handover.md`. Sending it to the client needs its own `send_message` approval.

## Expected outputs
- `handover.md`, a user guide, a maintenance plan, and a pending approval.

## Quality checks
- Someone new could operate the system from the pack.
- Every proposal deliverable is accounted for.
- No secrets, internal estimates or other clients' information appear.

## Approval requirements
`client_delivery` for the handover document, and `send_message` to send it.

## Failure and escalation
Stop and tell the agency-manager when:
- Something promised was not delivered.
- Ownership of an account, licence or code is unclear.
- Payment or sign-off is disputed.
