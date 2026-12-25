---
name: discover-business-opportunities
description: Find real businesses with a visible, sourced need for a website, app, automation, integration or custom software. Use when the owner asks for leads, prospects or new clients in a place or industry.
argument-hint: "[industry] [place] [how many]"
---
# Discover clients

Request: $ARGUMENTS

## Purpose
Produce a short list of real businesses, each with evidence of a problem the agency can solve.

Two kinds of lead count:
- `posted_project`: someone has publicly asked for a piece of software to be built, such as a freelance project, a request for proposals or a tender.
- `business_need`: a business with a visible problem that software would solve.

The first entry in `target_regions` is the home market. Unless the request says otherwise, local businesses there come first, and posted projects and other regions fill any places left.

The agency sells finished software for a price. It does not look for employment. Never record a job, a staffing or body-shopping role, an hourly contractor seat, an internship, or anything that asks for a CV or an interview for a position.

## Trigger conditions
Stage 1, or whenever the pipeline has too few qualified leads. To study one business that is already known, use research-prospects.

## Inputs
- An industry and a place, from the request or from `target_industries` and `target_regions` in `config/agency.json`.
- If the industry is "any", the agency-manager names one sector for each search.
- How many candidates to find. Default: 10.

## Execution procedure
1. Read `services` in `config/agency.json`, and the names already in `business/leads/leads.json`.
2. Write down 3 to 5 signals that suit the industry and can be seen from outside. Look for operating problems before cosmetic ones: orders or bookings by phone, email or spreadsheet; a company hiring for manual data entry, which shows a process to automate (the advert is evidence, and the vacancy is never the lead); customer portals that fail; several systems with no visible link; growth to new sites; a public tender for software.
3. Search for local businesses with varied queries: industry and place, including the areas and industrial estates within a city, public directories, trade associations, chambers of commerce, recent openings and expansions. Use professional networks only where their terms and your access allow it, and never copy data in bulk. Continue past the first page of results.
4. If places are left, or the request asks for them, look for posted projects: public freelance project listings, requests for proposals, tender portals, and community posts asking for a developer to build something. Keep one only if it has a defined result, is still open, and can be read without signing in. Record its budget, deadline and how to bid.
5. Open each business's own site. Drop it if it has closed, is outside the target, is a franchise with central technology, or shows no signal.
6. For each survivor, run research-prospects.
7. Stop at the requested number or when two new searches in a row find nothing useful. Report a smaller list honestly.

## Expected outputs
- One JSON file, `business/leads/research/<date>-<industry>-<place>.json`, holding an array in the format of `templates/lead-record.json`.
- A summary: searches made, businesses opened, businesses kept, and why the others were dropped.

## Quality checks
- Every record is a project to deliver or a business that needs software. None is a job.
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
