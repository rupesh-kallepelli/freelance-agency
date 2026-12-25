# Business requirements: Bakery pre-orders

FICTIONAL EXAMPLE. Client: Example Crumb Bakery. Version: 1.0. Date: 2027-01-09.

## Problem

Staff take about 25 phone orders a day at the busiest time. Days and phone numbers are often written down wrongly.

## Goals

| Id | Goal | Measure today | Target |
| :- | :- | :- | :- |
| G-01 | Receive pre-orders in writing | 0% | 50% within three months |
| G-02 | No order for an impossible day | Unknown | 0 |

## Scope

One page with menu, quantities, pickup day, contact details and a prepared order email.

## Out of scope

Online payment, accounts, stock control, delivery.

## Limits

1,500 sample dollars. Live by 1 March 2027. No customer database.

## Risks

| Risk | Effect | Response |
| :- | :- | :- |
| Customer has no mail app set up | Order cannot be sent | Show the order text and phone number |
| Customer prepares the email but never sends it | Bakery sees no order | Say clearly that the order counts only once sent |
