---
name: discover-business-opportunities
description: Find real businesses with a visible, sourced need for a website, app, automation, integration or custom software. Use when the owner asks for leads, prospects or new clients in a place or industry.
argument-hint: "[industry] [place] [how many]"
---
# Discover clients

Request: $ARGUMENTS

## Purpose
Produce a short list of real businesses, each with evidence of a problem the agency can solve.

## Trigger conditions
Stage 1, or whenever the pipeline has too few qualified leads. To study one business that is already known, use research-prospects.

## Inputs
- An industry and a place, from the request or from `target_industries` and `target_regions` in `config/agency.json`.
- If the industry is "any", the agency-manager names one sector for each search.
- How many candidates to find. Default: 10.

## Execution procedure
1. Read `services` in `config/agency.json`, and the names already in `business/leads/leads.json`.
2. Write down 3 to 5 signals that suit the industry and can be seen from outside. Look for operating problems before cosmetic ones: orders or bookings by phone, email or spreadsheet; job adverts for manual data entry or for old technology; customer portals that fail; several systems with no visible link; growth to new sites; a public tender for software.
3. Search with varied queries: industry and place, public directories, trade associations, chambers of commerce, public tenders, job adverts, recent openings and expansions. Use professional networks only where their terms and your access allow it, and never copy data in bulk. Continue past the first page of results.
4. Open each business's own site. Drop it if it has closed, is outside the target, is a franchise with central technology, or shows no signal.
5. For each survivor, run research-prospects.
6. Stop at the requested number or when two new searches in a row find nothing useful. Report a smaller list honestly.

## Expected outputs
- One JSON file, `business/leads/research/<date>-<industry>-<place>.json`, holding an array in the format of `templates/lead-record.json`.
- A summary: searches made, businesses opened, businesses kept, and why the others were dropped.

## Quality checks
- Every business has an address on the web that you opened today.
- Each opportunity rests on at least one recorded fact.
- No business is already in the database.

## Approval requirements
None for public research. Never register on a site, submit a form, or pay for data without the owner's approval.

## Failure and escalation
Stop and tell the agency-manager when:
- The industry or place is missing.
- Web search or page access is unavailable.
- The industry is regulated or sensitive, such as health, finance, or services for children.
