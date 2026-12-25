---
name: plan-architecture
description: Choose architecture, technology and hosting for a project and document components, data, APIs, security and cost. Use for a proposal outline, a full technical design, or a technology decision.
argument-hint: "[slug] [outline | full]"
---
# Plan the architecture

Project: $ARGUMENTS

## Purpose
Pick the simplest design that meets the requirements at a cost the client accepts.

## When to use
Stage 6 for an outline that supports the estimate, and stage 8 for the full design.

## Required inputs
- `srs.md`, especially the non-functional requirements.
- The client's budget, existing systems, and who will maintain the result.

## Steps
1. List the requirements that shape the design: users, data, integrations, privacy, availability, budget.
2. Ask whether an existing product would meet the need. If it would, say so.
3. Compare two or three real options on fit, effort, running cost, security, and ease of maintenance. Include the simplest one.
4. Choose. Record the reason and what would change the decision.
5. Check versions, support dates, licences and prices on official pages. Give the page and date.
6. For the outline, write `business/proposals/<slug>/architecture-outline.md` with the choice, main parts, monthly cost and risks. Stop here.
7. For the full design, write `docs/architecture.md` from the template: components, data model, API contract with errors, authentication, configuration, environments, logging, backup.
8. Review threats: what is valuable, how it could be attacked, which control answers it, what risk remains.
9. Split the work into pieces with separate files and a build order.

## Expected outputs
- An outline or a full architecture document.

## Quality checks
- Every non-functional requirement is answered.
- The API contract is complete enough for two developers to work separately.
- No component exists without a requirement.

## Escalate when
- A paid service is needed, or running cost exceeds the client's budget.
- The project handles payments, health data or other regulated data.
- Requirements need skills or certification the agency lacks.
