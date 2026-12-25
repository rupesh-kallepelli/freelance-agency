---
name: design-software-architecture
description: Choose architecture, technology and hosting, and prepare user journeys, wireframes, security and the project plan. Use for a proposal outline, a full technical design, or a technology decision.
argument-hint: "[slug] [outline | full]"
---
# Plan the architecture

Project: $ARGUMENTS

## Purpose
Pick the simplest design that meets the requirements at a cost the client accepts.

## Trigger conditions
Stage 6 for an outline that supports the estimate, and stage 7 for the full design.

## Inputs
- `srs.md`, especially the non-functional requirements.
- The client's budget, existing systems, and who will maintain the result.

## Execution procedure
1. List the requirements that shape the design: users, data, integrations, privacy, availability, budget.
2. Ask whether an existing product would meet the need. If it would, say so.
3. Compare two or three real options on fit, effort, running cost, security, and ease of maintenance. Include the simplest one.
4. Consider the preferred skills in `capabilities` first, but never force them. A small need may suit one Spring Boot or Python service, or no server at all. Use microservices, Kafka or Kubernetes only when a requirement calls for them.
5. Choose. Record the reason and what would change the decision.
6. Check versions, support dates, licences and prices on official pages. Give the page and date.
7. For the outline, write `business/proposals/<slug>/architecture-outline.md` with the choice, main parts, monthly cost and risks. Stop here.
8. For the full design, write `docs/architecture.md`: a Mermaid diagram, components, authentication, configuration, environments, logging, backup. Use design-database-and-apis for the data and API parts.
9. If people use screens, write the journeys and a wireframe of each screen, phone size first, with empty, loading, error and success states and accessible labels. Put them in `docs/design.md`. If there are no screens, describe the main operator and system flows there.
10. Review threats: what is valuable, how it could be attacked, which control answers it, what risk remains.
11. Write `docs/project-plan.md`: milestones, work items with separate files, build order, risks. Add milestones and deadlines with `python scripts/agency.py register add`.
12. Request `design_signoff` approval for `projects/active/<slug>/docs/design.md`.

## Expected outputs
- An outline, or `architecture.md`, `design.md` and `project-plan.md` with a pending approval.

## Quality checks
- Every non-functional requirement is answered.
- Each screen or flow links to its requirements, and text contrast is at least 4.5:1.
- No component exists without a requirement.

## Approval requirements
`design_signoff` for `docs/design.md`. `purchase` or `paid_api` before using any paid service.

## Failure and escalation
Stop and tell the agency-manager when:
- A paid service is needed, or running cost exceeds the client's budget.
- The project handles payments, health data or other regulated data.
- Requirements need skills or certification the agency lacks.
