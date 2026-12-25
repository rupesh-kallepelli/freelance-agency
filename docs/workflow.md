# The 12 stages

`config/workflow.json` is the source for this table. `python scripts/agency.py engagement check <slug>` shows what a stage still needs, and `advance` refuses to move until the outputs and approvals exist.

| # | Stage | Agent in charge | Main input | Outputs | Owner approval |
| :- | :- | :- | :- | :- | :- |
| 1 | Find clients | business-researcher | Target market | Sourced lead records | None |
| 2 | Qualify clients | lead-qualifier | Lead records | Scored lead database | None |
| 3 | Prepare outreach | outreach-specialist | Qualified lead | Outreach draft | `send_message` |
| 4 | Client communication | outreach-specialist | Approved draft | Communication log | `send_message` for each message |
| 5 | Requirement discovery | business-analyst | Interested client | Profile, discovery, BRD, SRS | None |
| 6 | Proposal | proposal-specialist | BRD, SRS | Architecture outline, proposal | None |
| 7 | Approval | agency-manager | Proposal | Acceptance record | `quote_price`, `accept_project` |
| 8 | Design | ui-ux-designer | SRS, acceptance | Design, architecture | `design_signoff` |
| 9 | Development | agency-manager | Design, architecture | Code, plan, traceability, review | None |
| 10 | Quality assurance | qa-engineer | Built project | Test plan, evidence, report | None |
| 11 | Deployment | devops-engineer | Test report | Deployment checklist | `deploy_production` |
| 12 | Delivery and maintenance | client-success | Deployed release | Handover, maintenance report | `client_delivery` |

A stage is `active`, `on hold` or complete. Stages 1 and 2 are tracked on the lead, with status `new`, `qualified`, `nurture`, `rejected` or `engaged`.

Approving a proposal at stage 7 does not send it. Sending the proposal is a message, so it needs its own `send_message` approval for the covering note.

To go back, for example after a change request: `python scripts/agency.py engagement reopen <slug> --stage 9 --note "CR-01"`. Anything that changed since it was approved must be approved again.
