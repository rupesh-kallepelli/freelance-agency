---
name: manage-maintenance
description: Plan and carry out maintenance for a delivered application, triage support requests, check updates and write maintenance reports. Use after delivery, on a schedule, or when a client reports a problem.
argument-hint: "[slug] [report | issue description]"
---
# Maintain an application

Request: $ARGUMENTS

## Purpose
Keep delivered software secure and working within the agreed support terms.

## Trigger conditions
Stage 11 and afterwards: planned checks, support requests and incidents.

## Inputs
- The handover document, the support terms, and the project repository.
- For an issue: who reported it, when, and what happened.

## Execution procedure
1. Check the support terms. Decide whether the request is a defect, a question, or new scope.
2. Set severity: critical (down, data at risk), high (main task blocked), normal, low.
3. Reproduce a defect locally. Send it through develop-software, review-code and test-software.
4. Send new scope to manage-change-requests. Track other items with `python scripts/agency.py register add --kind maintenance --due <date>`.
5. For planned maintenance, check dependency advisories, runtime support dates, certificate and domain dates, backup restore, error logs the client has shared, and uptime.
6. Update dependencies in small groups on a branch, with the full test suite.
7. Write `docs/maintenance-report.md` from the template: work done, evidence, findings, risks, next steps.
8. Release through prepare-deployment, with a new approval.

## Expected outputs
- A maintenance report, triaged requests, and tested changes ready for approval.

## Quality checks
- Each statement about health names the check and its date.
- Checks that need access the agency lacks are marked "not checked".
- No new scope was done as free support without the owner's decision.

## Approval requirements
`production_access` before touching a live system, and `deploy_production` for each release.

## Failure and escalation
Stop and tell the agency-manager when:
- There may be a breach or data loss. Tell the owner immediately and preserve the evidence.
- The fix needs production access.
- The request is outside the support terms.
