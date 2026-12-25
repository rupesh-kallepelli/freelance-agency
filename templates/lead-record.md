# Lead record

Leads are stored as JSON, so that scripts can check them. Copy `templates/lead-record.json` and fill in each field:

| Field | Meaning |
| :- | :- |
| lead_type | `posted_project` for a public request to build software, `business_need` for a business with a problem. Never a job. |
| business_name, website | As the business writes them. If it has no website, say in `no_website_evidence` how you checked. |
| country, location, industry | Where it operates and what it does |
| description | One sentence on the business |
| problem | The business problem software could solve |
| facts | Evidence: statement, source address, date checked |
| assumptions, unknowns | What you infer, and what you could not find |
| proposed_solution | A possible software solution |
| contacts | Published business channels, with the page each is on, and the role |
| confidence | low, medium or high |
| researched_on | Date of the research |

The script adds the id, timestamps, score and status: NEW, QUALIFIED, NURTURE, REJECTED or ENGAGED.
