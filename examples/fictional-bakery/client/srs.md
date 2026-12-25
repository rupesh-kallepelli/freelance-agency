# Software requirements: Bakery pre-orders

FICTIONAL EXAMPLE. Based on BRD version 1.0. Date: 2027-01-09.

## User stories

- US-01: As a customer, I want to prepare an order on my phone at any hour, so that I need not call. Requirements: FR-01 to FR-05.

## Functional requirements

### FR-01 Choose items

- Priority: Must. Goal: G-01. Source: discovery 1 and the industry questions.
- Given the menu, when a customer sets quantities from 0 to 20, then those items are in the order.
- Given a quantity that is negative, fractional or above 20, when they continue, then an error names the item.
- Given no items, when they continue, then the page asks for at least one.

### FR-02 Show the total

- Priority: Must. Goal: G-01. Source: discovery 2.
- Given chosen items, when a quantity changes, then the exact total appears.

### FR-03 Allow only possible pickup days

- Priority: Must. Goal: G-02. Source: industry questions.
- Given today, when the customer picks a day less than two full days away, a Monday, or an invalid date, then an error explains why.

### FR-04 Require contact details

- Priority: Must. Goal: G-01. Source: discovery 4.
- Given a missing name or a phone number with fewer than 7 digits, when they continue, then an error explains what to add.

### FR-05 Prepare the order email

- Priority: Must. Goal: G-01. Source: discovery 7.
- Given a valid order, when they continue, then the page shows the order text and a link that opens it in their mail app, addressed to the bakery.
- Given special characters or line breaks in the name, then they cannot change the recipient or add mail fields.

## Non-functional requirements

### NFR-01 Accessible

- Requirement: every field has a label, and errors are announced and linked to their field. Source: agency standard. Checked by: automated test and browser check.

### NFR-02 Private

- Requirement: the page stores nothing and makes no network requests of its own. Source: discovery 8. Checked by: automated test and browser check.

### NFR-03 Light

- Requirement: the page is under 50 KB in total. Source: Assumption, because most customers use phones. Checked by: automated test.

## Data

| Data | Purpose | Kept for | Who can see it |
| :- | :- | :- | :- |
| Name, phone, order | Prepare the order | Not stored by the page | The customer, then the bakery mailbox |
