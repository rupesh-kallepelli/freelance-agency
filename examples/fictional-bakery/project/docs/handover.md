# Handover: Bakery pre-orders

FICTIONAL EXAMPLE

## Delivered against the proposal

| Item | Status | Where |
| :- | :- | :- |
| Pre-order page, FR-01 to FR-05 | Delivered | index.html |
| Short guide | Delivered | This document |
| Installation on the client's website | Not delivered, because this example is never deployed | None |

## User guide

To read an order, open the order mailbox and look for "Pre-order for" and the date. Check the prices and the day, then reply to confirm.

To change the menu, edit the list at the top of `order.js`. Prices are in cents. Run `node --test` afterwards. TC-04 and TC-08 use the current prices, so update them too.

## Operations

Static files. To roll back, publish the previous version.

## Accounts and renewals

| Account | Owner | Renewal | How access is transferred |
| :- | :- | :- | :- |
| Website hosting | Client | Unknown | Client already has access |

## Known defects and limits

The page cannot tell whether the customer sent the email.

## Support

30 days of free defect fixes after launch, as in the proposal.

## Sign-off

Pending
