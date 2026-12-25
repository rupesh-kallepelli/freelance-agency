---
name: qualify-leads
description: Import researched leads, remove duplicates and score them on evidence to decide which to pursue. Use after research, or when new information changes a lead.
argument-hint: "[research file or lead id]"
---
# Qualify leads

Target: $ARGUMENTS

## Purpose
Spend the owner's attention only on leads that can become good projects.

## When to use
Stage 2, after discovery or research, or when a lead's facts change.

## Required inputs
- A research JSON file, or the id of a lead already imported.
- `config/scoring.json`.

## Steps
1. Import with `python scripts/agency.py lead import <file>`. The script rejects records without sources and skips duplicates. Send rejected records back to business-researcher with the reason.
2. Read each new lead's facts, assumptions and unknowns.
3. Score five criteria from 0 to 5:

| Criterion | 1 | 3 | 5 |
| :- | :- | :- | :- |
| business_potential | Tiny or unclear | Stable, established | Growing, several sites or services |
| urgency | No sign of need | Visible daily friction | Dated event or public complaint pattern |
| budget_indicators | None known | Staff, premises, paid marketing | Recent investment or a published budget |
| technical_opportunity | Vague | Clear problem, some unknowns | Clear problem that fits our services well |
| conversion_likelihood | No route in | Public enquiry channel | Named decision-maker, or an inbound or referred lead |

4. Save the scores in `business/leads/scores/<lead-id>.json`, in the format of `templates/lead-score.json`. Quote the fact behind each score above 1.
5. Run `python scripts/agency.py lead score <lead-id> <file>`. It calculates the total and the status.
6. Review the top results against their weakest evidence. Lower a score you cannot defend.

## Expected outputs
- Updated `leads.json`, written by the script.
- A ranked summary: score, status, reason, main doubt, suggested contact channel.

## Quality checks
- Every score above 1 names its evidence.
- Two similar leads have similar scores.
- A lead with no public contact channel is not marked qualified.

## Escalate when
- The owner might know a business, or it competes with a current client.
- Fewer than one lead in ten qualifies. The target market may be wrong.
