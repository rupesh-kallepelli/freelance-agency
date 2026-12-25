---
name: prepare-deployment
description: Prepare build, hosting, configuration, monitoring, backup, cost estimate and rollback for a release, up to but not including the production deployment. Use when a tested build is ready.
argument-hint: "[slug]"
---
# Prepare a deployment

Project: $ARGUMENTS

## Purpose
Make release a small, reversible step that the owner can approve with full information.

## Trigger conditions
Stage 10, and before each maintenance release.

## Inputs
- `test-report.md` that recommends release.
- `architecture.md`, and the client's choice of hosting account.

## Execution procedure
1. Confirm the release commit is the one tested. Tag it.
2. Build from a clean checkout. Record the command and result.
3. Prepare only the configuration the architecture needs: host settings, container, pipeline, scheduled jobs.
4. List environment variables by name, purpose and where the owner enters each. Leave out values.
5. Write the database migration and how to reverse it. Try both on a copy with fake data.
6. Plan monitoring, alerts, backups and a restore test.
7. Estimate one-time and monthly cost from official price pages, with dates.
8. Write the rollback: trigger, steps, time needed, who decides. Rehearse it locally if possible.
9. Fill `docs/deployment-checklist.md` from the template. Give the exact deploy command, the target name and the checks to make afterwards.
10. Request approval with `--type deploy_production --ref <slug> --target <name that appears in the command> --artifact projects/active/<slug>/docs/deployment-checklist.md`.
11. After approval, the agency-manager runs the command, and the owner confirms the prompt. Run the checks and record the results.

## Expected outputs
- Deployment files, `deployment-checklist.md`, and a pending approval.

## Quality checks
- The release commit equals the tested commit.
- No secret value appears in any file or log.
- Rollback steps are specific enough to follow under pressure.

## Approval requirements
`deploy_production` for the exact target and checklist. `purchase` or `paid_api` before anything that costs money.

## Failure and escalation
Stop and tell the agency-manager when:
- Anything costs money or needs an account the client has not provided.
- Tests failed, or the release cannot be reversed.
