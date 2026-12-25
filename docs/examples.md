# Example requests

Type these after starting `claude` in the agency folder. The manager picks the agents.

| Goal | Type |
| :- | :- |
| See where things stand | `What needs my attention?` |
| Find clients | `/discover-clients dental clinics in Pune, 8 leads` |
| Research one business | `/research-business https://example.com` |
| Qualify | `Import and score the latest research file` |
| Draft outreach | `Start an engagement for LEAD-0001 as green-dental and draft the first email` |
| Approve a draft | `APPROVE APR-0001` |
| Record a manual send | `I sent outreach-01 to green-dental today` |
| Handle a reply | `They replied: "..." Draft an answer` |
| Discovery | `/client-discovery green-dental` |
| Requirements | `/write-brd-srs green-dental` |
| Proposal | `/prepare-proposal green-dental` |
| Design | `/design-application green-dental` |
| Architecture | `/plan-architecture green-dental full` |
| Build | `Plan and build stage 9 for green-dental` |
| Review code | `/review-code green-dental` |
| Test | `/test-application green-dental` |
| Prepare deployment | `/prepare-deployment green-dental` |
| Hand over | `/client-handover green-dental` |
| Maintenance | `/maintain-application green-dental monthly report` |
| Pause | `Put green-dental on hold until March` |

To give one agent a job directly, mention it: `@agent-qa-engineer re-test BUG-02 in green-dental`.
