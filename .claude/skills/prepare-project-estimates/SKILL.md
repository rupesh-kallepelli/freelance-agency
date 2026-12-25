---
name: prepare-project-estimates
description: Estimate effort, timeline and cost for a project or change from its requirements, with checked arithmetic and labelled third-party costs. Use before a proposal or a priced change.
argument-hint: "[slug]"
---
# Prepare a project estimate

Client: $ARGUMENTS

## Purpose
Reach a price the agency can deliver at a profit, and show how it was reached.

## Trigger conditions
Stage 6 before the proposal, and for each change request.

## Inputs
- `srs.md` and `architecture-outline.md`.
- The India or international rate card in `config/agency.json`.

## Execution procedure
1. Check that the rate card has a currency and a rate. If not, stop and ask the owner.
2. Copy `templates/estimate.json` to `business/proposals/<slug>/estimate.json`. Add one item per requirement, plus design, setup, integration, testing, deployment, meetings, handover and support.
3. Give low, likely and high hours for each. The high figure covers what could reasonably go wrong.
4. Set a risk allowance from the open questions, and give the reason.
5. List other costs: hosting, licences, third-party services, maintenance. Mark one `verified` only with a vendor page you opened, and `estimated` otherwise.
6. Run `python scripts/agency.py estimate business/proposals/<slug>/estimate.json`. It calculates expected hours as (low + 4 x likely + high) / 6 and writes `estimate-internal.md`.
7. Turn hours into calendar weeks, including client review time and work on other projects.
8. Compare with the client's budget and a similar past project, if one exists.
9. Record the proposed value and estimated cost with `python scripts/agency.py finance add`.

## Expected outputs
- `estimate.json` and `estimate-internal.md`, which the client never sees, and a calendar timeline.

## Quality checks
- Every Must requirement has an item.
- The script produced the totals.
- No third-party price is called verified without a source.

## Approval requirements
None to prepare it. Any price shown to a client needs `quote_price` first.

## Failure and escalation
Stop and tell the agency-manager when:
- A rate is missing, or the price is below the minimum.
- A requirement is too unclear to estimate. Propose a small paid discovery phase.
- The estimate exceeds the client's budget by more than 20%.
