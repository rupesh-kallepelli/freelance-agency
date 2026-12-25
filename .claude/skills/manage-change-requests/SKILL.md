---
name: manage-change-requests
description: Record, classify, estimate and decide a client's request to change agreed scope, then update requirements and plans. Use when a client asks for anything beyond the approved proposal.
argument-hint: "[slug] [request]"
---
# Manage a change request

Request: $ARGUMENTS

## Purpose
Welcome good changes without losing control of scope, price or dates.

## Trigger conditions
Any request that differs from the approved SRS or proposal, at any stage.

## Inputs
- The client's words, with date and channel.
- The approved proposal, SRS, design and current project state.

## Execution procedure
1. Add it to `business/clients/<slug>/change-requests.md` with the next `CR-` id, and run `python scripts/agency.py register add --kind change_request --ref <slug>`.
2. Compare it with the approved scope. Decide whether it is a defect, a clarification or new scope, and quote the line that shows it. A defect goes to development.
3. Describe the effect on requirements, design, data, tests, dates and risk.
4. Estimate new scope with prepare-project-estimates.
5. Offer choices: add it with a price and date, swap it for something else, plan it for later, or decline it.
6. Give the owner the choices and a recommendation. Draft the reply to the client.
7. After the owner approves and the client accepts, update the SRS version, traceability and plan. Then run `python scripts/agency.py engagement reopen <slug> --stage <n> --note "CR-01"` if work must go back.
8. Close the register entry with the decision.

## Expected outputs
- A decided change request, with updated documents if it was accepted.

## Quality checks
- Work on new scope starts only after approval and acceptance are recorded.
- The change is traceable from the client's words to the test.
- Documents changed after approval have been approved again.

## Approval requirements
`quote_price` for a price, `client_commitment` for a date or promise, and `send_message` for the reply.

## Failure and escalation
Stop and tell the agency-manager when:
- The client believes the change was already included.
- Many small changes together threaten the date or the profit.
- The change adds regulated data, payments or a new security risk.
