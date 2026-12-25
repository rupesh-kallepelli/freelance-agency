# AI software freelancing agency for Claude Code

Thirteen Claude Code agents that work as a small software company. They find and research businesses, qualify leads, draft outreach, gather requirements, write proposals, design, build, test, and prepare deployment and handover. You are the owner. They prepare the work, and you approve anything that reaches a client, costs money or cannot be undone.

There is no app, server or database. It is a folder of Claude Code configuration, Markdown, JSON and a few Python scripts.

## Install on Windows 11

You need:

- Claude Code, a recent version (built and checked with 2.1.358), signed in
- Python 3.10 or later, from python.org or `winget install Python.Python.3.12`
- Git for Windows
- Node.js 20 or later, for web projects and the example application

In PowerShell:

```powershell
git clone https://github.com/rupesh-kallepelli/freelance-agency
cd freelance-agency
python --version
python scripts/validate.py
python -m unittest discover -s tests
```

If `python --version` opens the Microsoft Store or prints nothing, install Python, then turn off the `python.exe` alias under Settings > Apps > Advanced app settings > App execution aliases. The safety guard needs `python`, and it blocks actions without it.

## Start

```powershell
claude
```

1. Accept the question about trusting this folder. **Without this, Claude Code ignores the safety hooks.**
2. The header shows `@agency-manager`. Type `What needs my attention?`. The answer should mention the agency's state and the missing settings.
3. Open `config/agency.json`, which is created on first start, and fill in your agency name, sender identity, postal address, currency, hourly rate, deposit and target market. This file stays off git.

Always start in this folder, not inside `projects/<slug>`. If your settings start another agent, use `claude --agent agency-manager`.

## Use

Ask in plain words, or use a skill command:

```
/discover-clients dental clinics in Pune, 8 leads
Import and score the latest research file
Start an engagement for LEAD-0001 as green-dental and draft the first email
APPROVE APR-0001
```

[docs/examples.md](docs/examples.md) has a request for every stage. [docs/workflow.md](docs/workflow.md) explains the 12 stages and what each one needs.

To see records without Claude: `python scripts/agency.py status`, `lead list`, `approval list`, or `engagement check <slug>`.

## Run it without you

A daily scheduled task in a claude.ai project can run the agency in the cloud while your computer is off. It moves clients forward, finds and scores leads, drafts outreach, saves the records privately and reports what needs you. It never sends, prices, commits or deploys. [docs/daily-run.md](docs/daily-run.md) is the routine it follows.

The records of the daily run live in the project's private files, not on your computer. Use one place at a time.

## Approvals

When something needs you, the manager shows it and gives an id. Type `APPROVE APR-0001`, or `REJECT APR-0001: reason`, as the whole message. For sending and deploying, Claude Code then also shows you the exact call to confirm. If the file changes after you approve it, the approval no longer counts. Details and limits are in [docs/safety.md](docs/safety.md).

## Agents

| Agent | Responsibility |
| :- | :- |
| agency-manager | Coordinates, reviews, tracks stages, brings you decisions |
| business-researcher | Finds businesses with a real, sourced need |
| lead-qualifier | Removes duplicates, scores leads, keeps the lead database |
| outreach-specialist | Drafts messages and replies, tracks follow-ups |
| business-analyst | Discovery, BRD, SRS, user stories |
| proposal-specialist | Estimates, proposals, terms |
| ui-ux-designer | Journeys, wireframes, UI specification |
| solution-architect | Architecture, technology, cost, code review |
| frontend-developer | User interfaces |
| backend-developer | APIs, data, integrations |
| qa-engineer | Test plans, testing, defect reports |
| devops-engineer | Builds, environments, deployment and rollback plans |
| client-success | Progress reports, handover, support, maintenance |

## Folders

```
.claude/agents/      13 agents
.claude/skills/      15 skills
.claude/hooks/       safety guard, approval recorder, session status
.claude/settings.json
CLAUDE.md            rules for every agent
config/              workflow stages, scoring, your settings
business/            leads, clients, outreach, proposals, approvals
projects/            one git repository per client project
templates/           document templates
scripts/             agency.py (records), state.py (daily run storage), validate.py (checks)
examples/            a complete fictional client
tests/               safety tests and a fictional end-to-end run
docs/                workflow, safety, integrations, examples
reports/  logs/
```

Everything in `business/`, `projects/`, `reports/` and `logs/` is excluded from git, because it holds client information. Back up those folders yourself, somewhere private. Do not force-add them, least of all to a public repository.

## Integrations

None are included. Email, browser control, GitHub, hosting and CRM each need your own account and sign-in. See [docs/integrations.md](docs/integrations.md). Until you add one, the agency gives you the approved text or command to use yourself.

## Limits

- It is semi-autonomous. It works in an open session or on a daily schedule, and stops when it needs a decision from you.
- Research covers public pages that web search and page reading can open. It will miss businesses with little online presence.
- Agents can be wrong. Check facts, estimates and code that matter. Have contracts, tax and data protection reviewed by a professional.
- Rules on unsolicited business messages differ by country. Check yours, and your prospect's, before sending.
- The guard recognises risky commands by pattern. It is a strong safety net, not a sandbox.
- The daily run was tested on a fictional client and starts cautiously. Read its first drafts closely.
- Agent work uses your Claude plan's limits. Several agents at once use them faster.

## Change it

Edit the scoring in `config/scoring.json`, stages in `config/workflow.json`, agents in `.claude/agents/` and skills in `.claude/skills/`. Then run the two checks from the install section.
