# The 11 stages

`config/workflow.json` is the source for this table. `python scripts/agency.py engagement check <slug>` shows what a stage still needs, and `advance` refuses to move until the outputs and approvals exist.

| # | Stage | Agent in charge | Main input | Outputs | Owner approval |
| :- | :- | :- | :- | :- | :- |
| 1 | Market discovery | market-researcher | Target market | Sourced lead records | None |
| 2 | Opportunity qualification | lead-sales-agent | Lead records | Scored lead database | None |
| 3 | Outreach preparation | lead-sales-agent | Qualified lead | Outreach draft | `send_message` |
| 4 | Client communication | lead-sales-agent | Approved draft, replies | Communication log | `send_message` for each message |
| 5 | Requirement discovery | client-business-analyst | Interested client | Profile, discovery, BRD, SRS | None |
| 6 | Proposal and commercial approval | proposal-commercial-manager | BRD, SRS | Architecture outline, estimate, proposal, acceptance | `quote_price`, `accept_project` |
| 7 | Design and planning | solution-architect | SRS, acceptance | Design, architecture, project plan | `design_signoff` |
| 8 | Development | software-engineering-agent | Design and plan | Code, tests, traceability, review | None |
| 9 | Quality assurance | quality-devops-client-success | Built project | Test plan, evidence, report | None |
| 10 | Deployment preparation | quality-devops-client-success | Test report | Deployment checklist | `deploy_production` |
| 11 | Handover and maintenance | quality-devops-client-success | Release | Handover, maintenance report | `client_delivery` |

Approving a proposal does not send it. The covering message needs its own `send_message` approval.

To go back, for example after a change request: `python scripts/agency.py engagement reopen <slug> --stage 8 --note "CR-01"`. Anything that changed since it was approved must be approved again.

## Statuses

| Record | Statuses |
| :- | :- |
| Document | DRAFT, until an approval request is made for it |
| Approval | READY_FOR_REVIEW, APPROVED, REJECTED, REVOKED, USED |
| Lead | NEW, QUALIFIED, NURTURE, REJECTED, ENGAGED |
| Engagement | IN_PROGRESS, BLOCKED, COMPLETED |
| Client, worked out from the stage | PROSPECT, IN_DISCUSSION, ACTIVE, HANDOVER, MAINTENANCE, LOST, ENDED, ARCHIVED |
| Project, worked out from the stage | NOT_STARTED, PLANNING, DEVELOPMENT, TESTING, RELEASE_PREPARATION, HANDOVER, BLOCKED, COMPLETED |
| Register entry | OPEN, CLOSED |

## Records

| Record | Where | History |
| :- | :- | :- |
| Leads, `LEAD-0001` | `business/leads/leads.json` | `history.jsonl` beside it holds every change |
| Clients | `business/clients/<slug>/engagement.json` | Its `history` list |
| Approvals, `APR-0001` | `business/approvals/` | `ledger.jsonl` is append-only, and `snapshots/` keeps the exact file version of each request |
| Contacts with clients | `business/outreach/<slug>/events.jsonl` | Append-only. `communication-log.md` is built from it. |
| Tasks, deadlines, milestones, risks, issues, defects, changes, `REG-0001` | `business/register.json` | Entries are closed, never removed |
| Money, `FIN-0001` | `business/commercial/finance.json` | Entries are added, never edited. Correct one by adding another and explaining it. |
| Other business documents | `business/` | The guard hook saves the old version in `business/.history/` before an edit |
| Software | `projects/active/<slug>` | Its own git repository. It moves to `completed` or `archived` when the work ends. |
| Activity | `logs/` | Agent starts and stops, approval decisions, guard errors |
