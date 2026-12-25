---
name: qualify-leads
description: Import researched leads, remove duplicates and score them on evidence to decide which to pursue. Use after research, or when new information changes a lead.
argument-hint: "[research file or lead id]"
---
# Qualify leads

Target: $ARGUMENTS

## Purpose
Spend the owner's attention only on leads that can become good projects.

## Trigger conditions
Stage 2, after discovery or research, or when a lead's facts change.

## Inputs
- A research JSON file, or the id of a lead already imported.
- `config/scoring.json`.

## Execution procedure
1. Import with `python scripts/agency.py lead import <file>`. The script rejects records without sources and skips duplicates. Send rejected records back to market-researcher with the reason.
2. Read each new lead's facts, assumptions and unknowns.
3. Reject anything that is really a job or a staffing role, even if it is worded as freelance work.
4. Score five criteria from 0 to 5:

| Criterion | 1 | 3 | 5 |
| :- | :- | :- | :- |
| business_need | No clear problem | Visible daily friction | The business states the problem itself |
| fit | Far from our services | Fits, with some unknowns | Matches a service we list, and is feasible |
| urgency | No sign | A cause for change this year | A dated event, deadline or tender |
| buying_indicators | None known | Staff, premises, a public enquiry channel | Budget, recent investment, or a named decision role |
| project_value | One small page | A useful small system | A larger or repeating need |

5. Save the scores in `business/leads/scores/<lead-id>.json`, in the format of `templates/lead-score.json`. Quote the fact behind each score above 1.
6. Run `python scripts/agency.py lead score <lead-id> <file>`. It calculates the total and the status.
7. Review the top results against their weakest evidence. Lower a score you cannot defend.

## Expected outputs
- Updated `leads.json`, written by the script.
- A ranked summary: score, status, reason, main doubt, suggested contact channel, and the decision-maker role to look for.

## Quality checks
- Every score above 1 names its evidence.
- Two similar leads have similar scores.
- A lead with no public contact channel is not marked QUALIFIED.

## Approval requirements
None. Scoring a lead does not permit contact.

## Failure and escalation
Stop and tell the agency-manager when:
- The owner might know a business, or it competes with a current client.
- Fewer than one lead in ten qualifies. The target market may be wrong.
