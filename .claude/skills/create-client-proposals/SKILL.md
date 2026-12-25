---
name: create-client-proposals
description: Write a client proposal from structured requirements and a finished estimate, for India or international clients, and track versions and acceptance. Use in stage 6 after the estimate exists.
argument-hint: "[slug]"
---
# Prepare a proposal

Client: $ARGUMENTS

## Purpose
Give the owner a proposal they can approve with confidence, and the client one they can accept without surprises.

## Trigger conditions
Stage 6, and for a large change that needs a new proposal.

## Inputs
- `brd.md`, `srs.md`, `architecture-outline.md` and `estimate-internal.md`.
- `agency_name` and `deposit_percent` in `config/agency.json`.

## Execution procedure
1. Check the inputs. Ask the owner for any missing setting. If there is no estimate, run prepare-project-estimates first.
2. Copy `templates/proposal-india.md` for a client in India, or `templates/proposal-international.md` otherwise, to `business/proposals/<slug>/proposal.md`.
3. Build the scope from requirement ids. List each Must requirement as included or excluded.
4. Take the price from the estimate. Set milestones that each end in something the client can see, and tie payments to them.
5. Separate the price from running costs. Mark each running cost as a verified vendor price, with page and date, or as an estimate.
6. Offer a smaller first phase if the full scope exceeds the stated budget.
7. Give the owner one page: price, estimated profit, biggest risk, points to negotiate, and your recommendation.
8. Request `quote_price` approval. The script keeps a copy of each version put up for approval in `business/approvals/snapshots/`. For a new version, raise the version number and request approval again.
9. When the client accepts, fill `acceptance.md` with their exact words, and request `accept_project`. Then record the value with `python scripts/agency.py finance add --kind approved`.

## Expected outputs
- `proposal.md`, marked as a draft until approved, and later `acceptance.md`.

## Quality checks
- Each Must requirement is in scope or listed as excluded.
- Totals, milestones and payments add up.
- The proposal has assumptions, exclusions, client duties, change process and expiry date.

## Approval requirements
`quote_price` for the proposal, `accept_project` for the acceptance record, and `send_message` for the message that delivers it. `payment_terms` if terms change later.

## Failure and escalation
Stop and tell the agency-manager when:
- A setting is missing, or the budget and scope do not match.
- Tax, contract, data protection or liability wording needs a professional.
- The client wants fixed penalties, unlimited changes, or unusual ownership or liability terms.
