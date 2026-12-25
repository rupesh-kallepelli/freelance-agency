---
name: prepare-proposal
description: Estimate effort and prepare a client proposal or quotation with scope, price, milestones, assumptions, exclusions and payment terms for owner approval. Use for a new project or a priced change.
argument-hint: "[slug]"
---
# Prepare a proposal

Client: $ARGUMENTS

## Purpose
Give the owner a proposal they can approve with confidence, and the client one they can accept without surprises.

## When to use
Stage 6, and to price a change request.

## Required inputs
- `brd.md`, `srs.md` and `architecture-outline.md`.
- `currency`, `hourly_rate`, `minimum_project_price` and `deposit_percent` in `config/agency.json`.

## Steps
1. Check the inputs. Ask the owner for any null value. Never assume a rate.
2. In `business/proposals/<slug>/estimate-internal.md`, list each requirement and shared task (design, setup, testing, deployment, meetings, handover) with low, likely and high hours. Expected hours are (low + 4 x likely + high) / 6.
3. Add a risk allowance with a reason for it. Multiply by the rate. Check the total with a short calculation, not by eye.
4. Separate one-time price from running costs such as hosting, domains and services. Say who pays each.
5. Turn effort into calendar time, including client review time.
6. Write `proposal.md` from the template. Set milestones that each end in something the client can see. Tie payments to milestones.
7. Offer a smaller first phase if the full scope exceeds the stated budget.
8. Give the owner a one-page view: price, margin assumptions, biggest risk, points they may want to negotiate, and your recommendation.

## Expected outputs
- `estimate-internal.md`, which the client never sees.
- `proposal.md`, marked as a draft until approved.

## Quality checks
- Each Must requirement is in scope or listed as excluded.
- Totals, milestones and payments add up.
- The proposal has assumptions, exclusions, client duties, change process and expiry date.

## Escalate when
- Rates are missing, the budget and scope do not match, or a requirement cannot be estimated.
- The client wants fixed penalties, unlimited changes, or unusual ownership or liability terms.
