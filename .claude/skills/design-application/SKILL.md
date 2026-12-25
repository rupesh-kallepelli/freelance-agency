---
name: design-application
description: Create user journeys, wireframes, visual direction and a UI specification for an approved project. Use before interface development or for a significant redesign.
argument-hint: "[slug]"
---
# Design an application

Project: $ARGUMENTS

## Purpose
Settle how the product works and looks before code makes changes expensive.

## When to use
Stage 8, or when an approved change affects the interface.

## Required inputs
- `srs.md` and the approved proposal.
- The client's brand assets, or a note that none exist.

## Steps
1. List the users and their main tasks from the SRS. Write each journey as steps, including what can go wrong.
2. List the screens, and link each to its requirements.
3. Draw a wireframe of each screen for a small phone first, then desktop. Use simple HTML in `projects/<slug>/design/`, or text sketches.
4. Define the empty, loading, error and success states, with the real words to display.
5. Set a visual direction: type, colours with contrast ratios, spacing, components, image style. Offer two directions if the brand leaves the choice open.
6. Specify accessibility: labels, focus order, keyboard behaviour, target sizes, announcements, reduced motion.
7. Write `docs/design.md`. Link every wireframe and requirement.
8. Walk through each journey on the wireframes, and fix dead ends.
9. Request `design_signoff` approval for `projects/<slug>/docs/design.md`.

## Expected outputs
- `docs/design.md`, wireframes, and a pending design approval.

## Quality checks
- Each interface requirement appears on a screen.
- Text contrast is at least 4.5:1, or 3:1 for large text, by calculation.
- The main task takes the fewest steps that work.

## Escalate when
- Requirements conflict or are missing.
- Brand assets have no clear licence or owner.
- The client's wishes would make the product inaccessible or misleading.
