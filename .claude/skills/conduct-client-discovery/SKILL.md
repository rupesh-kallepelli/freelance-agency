---
name: conduct-client-discovery
description: Prepare and run requirement discovery with an interested client, record answers and find gaps. Use when a client wants to talk about a project, or when requirements are vague.
argument-hint: "[slug]"
---
# Client discovery

Client: $ARGUMENTS

## Purpose
Understand the problem, the people, the limits and the measure of success before proposing a solution.

## Trigger conditions
The start of stage 5, and again when a client asks for something new.

## Inputs
- Evidence that the client is interested, in the communication log.
- The lead record and anything the client has sent.

## Execution procedure
1. Fill `business/clients/<slug>/profile.md` from the template with what is already known.
2. Copy `templates/discovery-questionnaire.md` to `discovery.md`. Remove questions that are already answered, and add ones specific to this business. Mark the ten that matter most.
3. Give the owner the questions to ask in a call or an approved message. Never answer for the client.
4. Record each answer with who said it, when and where. Keep the client's own words for goals and problems.
5. Walk through one real case from start to finish: who, what, how long, what goes wrong.
6. Record the existing systems, their data, who runs them, and what must connect.
7. Establish success in numbers, the budget range, the deadline and its reason, and who decides.
8. List contradictions, gaps and risks. Draft follow-up questions.
9. Summarise the understanding in half a page for the client to confirm. The owner approves that message.

## Expected outputs
- `profile.md` and `discovery.md` with sourced answers, open questions and a summary.

## Quality checks
- Each answer has a source and date.
- The problem is stated without naming a solution.
- The decision-maker, budget and deadline are known, or are listed as open.

## Approval requirements
`send_message` before questions or a summary go to the client. `share_confidential` before using one client's information with anyone else.

## Failure and escalation
Stop and tell the agency-manager when:
- The client asks for a price, promise or date.
- The work involves payments, health data, children, or another regulated area.
- The answers show the project is a poor fit for the agency.
