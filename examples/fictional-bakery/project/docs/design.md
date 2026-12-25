# Design specification: Bakery pre-orders

FICTIONAL EXAMPLE

## Users and journeys

A customer on a phone: open the page, choose items, pick a day, enter name and phone, check the text, send the email. What can go wrong: impossible day, missing details, no mail app.

## Screens

| Screen | Wireframe | Requirements | States |
| :- | :- | :- | :- |
| Order form | Single column: items, total, pickup, button | FR-01 to FR-04 | Empty, error beside each field |
| Order ready | Panel below the form with text and mail link | FR-05 | Hidden until valid, hidden again after any edit |

## Visual direction

Serif type from the device, white page on a flour-coloured ground, crust brown for actions. Calculated contrast: text 16.3:1, brown on white 7.5:1, error on white 8.0:1, field border 4.1:1.

## Words on screen

Errors say what to do, for example "We are closed on Mondays. Choose another day."

## Accessibility

Labels on every field. Errors linked with `aria-describedby`. Focus moves to the first error, or to the result heading. Targets are at least 48 px high.

## Assets and licences

None. The page uses device fonts and no images.

## Decisions for the owner

One long page, or a step-by-step form. Recommended: one page, because there are only seven fields.
