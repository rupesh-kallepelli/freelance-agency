---
name: discover-clients
description: Find real businesses with a visible, sourced need for a website, app, automation, integration or custom software. Use when the owner asks for leads, prospects or new clients in a place or industry.
argument-hint: "[industry] [place] [how many]"
---
# Discover clients

Request: $ARGUMENTS

## Purpose
Produce a short list of real businesses, each with evidence of a problem the agency can solve.

## When to use
Stage 1, or whenever the pipeline has too few qualified leads. To study one business that is already known, use research-business.

## Required inputs
- An industry and a place, from the request or from `target_industries` and `target_regions` in `config/agency.json`.
- If the industry is "any", the agency-manager names one sector for each search.
- How many candidates to find. Default: 10.

## Steps
1. Read `services` in `config/agency.json`, and the names already in `business/leads/leads.json`.
2. Write down 3 to 5 signals that suit the industry and can be seen from outside. Examples: orders taken only by phone, a PDF menu or price list, no mobile layout, broken pages, a job advert for manual data entry, reviews that complain about booking.
3. Search with varied queries: industry and place, local directories, trade associations, chambers of commerce, recent openings and expansions. Continue past the first page of results.
4. Open each business's own site. Drop it if it has closed, is outside the target, is a franchise with central technology, or shows no signal.
5. For each survivor, run research-business.
6. Stop at the requested number or when two new searches in a row find nothing useful. Report a smaller list honestly.

## Expected outputs
- One JSON file, `business/leads/research/<date>-<industry>-<place>.json`, holding an array in the format of `templates/lead-record.json`.
- A summary: searches made, businesses opened, businesses kept, and why the others were dropped.

## Quality checks
- Every business has an address on the web that you opened today.
- Each opportunity rests on at least one recorded fact.
- No business is already in the database.

## Escalate when
- The industry or place is missing.
- Web search or page access is unavailable.
- The industry is regulated or sensitive, such as health, finance, or services for children.
