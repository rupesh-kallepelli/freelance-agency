# Data model and API contract

Copy these sections into the project's `docs/architecture.md`.

## Data model

| Entity and field | Type | Rules | Personal data | Kept for |
| :- | :- | :- | :- | :- |
| {{entity.field}} | {{type}} | {{required, unique, default, reference}} | {{yes or no, who can see it}} | {{period}} |

Indexes: {{index and the query it serves}}
Migrations: {{order, how each is reversed, data import and checks}}

## API contract

| Method and path | Who may call it | Input and rules | Success | Errors | If repeated |
| :- | :- | :- | :- | :- | :- |
| {{operation}} | {{role}} | {{input}} | {{status, body}} | {{status, code}} | {{effect}} |

Error format, versioning, paging, dates: {{rules}}

## Integrations

| System | Owner | Authentication | Limits | Timeout and retry | When it is down |
| :- | :- | :- | :- | :- | :- |
| {{system}} | {{owner}} | {{method}} | {{limits}} | {{rule}} | {{what users see}} |
