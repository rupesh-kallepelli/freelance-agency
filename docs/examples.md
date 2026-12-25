# Example requests

Type these after starting `claude` in the agency folder. The manager picks the agents.

| Goal | Type |
| :- | :- |
| See where things stand | `What needs my attention?` |
| Find clients | `/discover-business-opportunities logistics companies in Pune, 8 leads` |
| Research one business | `/research-prospects https://example.com` |
| Qualify | `Import and score the latest research file` |
| Draft outreach | `Start an engagement for LEAD-0001 as sample-logistics and draft the first email` |
| Approve a draft | `APPROVE APR-0001` |
| Record a manual send | `I sent outreach-01 to sample-logistics today` |
| Handle a reply | `/manage-client-responses sample-logistics "..."` |
| Change request | `/manage-change-requests sample-logistics "they also want ..."` |
| Reports | `Give me the weekly report` |
| Record a payment | `sample-logistics paid 50,000 INR today by bank transfer` |
| Discovery | `/conduct-client-discovery sample-logistics` |
| Requirements | `/prepare-brd-srs sample-logistics` |
| Proposal | `/prepare-project-estimates sample-logistics` then `/create-client-proposals sample-logistics` |
| Architecture, screens and plan | `/design-software-architecture sample-logistics full` |
| Data and APIs | `/design-database-and-apis sample-logistics` |
| Build | `Plan and build stage 8 for sample-logistics` |
| Review code | `/review-code sample-logistics` |
| Test | `/test-software sample-logistics` |
| Prepare deployment | `/prepare-deployment sample-logistics` |
| Hand over | `/prepare-client-handover sample-logistics` |
| Maintenance | `/manage-maintenance sample-logistics monthly report` |
| Pause | `Put sample-logistics on hold until March` |

To give one agent a job directly, mention it: `@agent-quality-devops-client-success re-test BUG-02 in sample-logistics`.
