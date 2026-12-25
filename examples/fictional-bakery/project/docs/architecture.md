# Technical architecture: Bakery pre-orders

FICTIONAL EXAMPLE

## Decision

One static page with no dependencies. `order.js` holds the rules, and `page.js` connects them to the form.

## Options considered

See the architecture outline in the proposal folder. The choice is unchanged.

## Interface between files

`window.Orders` offers `validate(order, today)`, `totalCents(quantities)`, `orderText(order)`, `mailLink(order)` and `firstPickup(today)`.

## Security

| Asset | Threat | Control | Remaining risk |
| :- | :- | :- | :- |
| Order mailbox | A name that adds recipients or mail fields | Line breaks removed, text encoded (TC-09) | Anyone can email a public address |
| Customer details | Leak to other sites | No storage or requests, strict content policy (TC-11) | Email itself is not end-to-end encrypted |

The customer can edit the email, so the bakery must check prices and dates when it arrives.

## How each NFR is met

NFR-01: native form controls. NFR-02: no server. NFR-03: four small files.

## Build order and file ownership

`order.js` with tests first, then `index.html`, `style.css` and `page.js`.
