---
name: design-database-and-apis
description: Design the data model, constraints, migrations and API contract for a project. Use in stage 7, for integrations, or when a change affects stored data or an interface.
argument-hint: "[slug]"
---
# Design the database and APIs

Project: $ARGUMENTS

## Purpose
Agree the data and the interfaces precisely, so that people can build and test each side separately.

## Trigger conditions
Stage 7, and for any change to stored data, an API or an integration.

## Inputs
- `srs.md`, including its data section, and the architecture decision.
- Documentation or samples for each system to be integrated.

## Execution procedure
1. List the business entities, their identifiers and their lifecycles. Decide whether a database is needed at all.
2. Define tables or collections with types, keys, required fields, unique rules and relationships. Let the database enforce the rules that must never break.
3. Add indexes for the queries the requirements need. Name the query each one serves.
4. Mark personal data. Set who may see it, how long it is kept, and how it is deleted.
5. Plan migrations that can be reversed, and how existing data will be imported and checked.
6. Define each API operation: method, path, who may call it, input rules, output, errors, limits, and what happens when it is repeated.
7. Use one error format, versioning rule, paging style and date format throughout. Prefer an OpenAPI file for a REST API.
8. For each integration, state the owner, authentication, limits, timeouts, retries, and what users see when it is down.
9. Record the result in `docs/architecture.md`, using `templates/data-and-api.md`. Check it against every requirement.

## Expected outputs
- The data model and API contract, and `docs/openapi.yaml` where useful.

## Quality checks
- Every stored field has a purpose in the SRS.
- Each operation states its permission and its errors.
- Money, time zones, duplicates and simultaneous changes are handled.

## Approval requirements
Covered by `design_signoff` for the stage. Changing a client's live data or system needs `production_access`.

## Failure and escalation
Stop and tell the agency-manager when:
- A system to be integrated has no documentation, test account or permission.
- Regulated or sensitive data appears that the SRS does not mention.
- A change would break an interface already in use.
