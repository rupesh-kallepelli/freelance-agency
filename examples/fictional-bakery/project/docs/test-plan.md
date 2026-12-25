# Test plan: Bakery pre-orders

FICTIONAL EXAMPLE

Scope: order rules, page structure, main journey in Chromium. Not in scope: real mail apps.
Environment and fake data: Node 22, Chromium, invented names and numbers.

| Test | Requirement | Type | Steps | Expected result |
| :- | :- | :- | :- | :- |
| TC-01 to TC-09 | FR-01 to FR-05 | Unit | `node --test` | Pass |
| TC-43 | FR-05 | Unit | `node --test` | Pass |
| TC-10 to TC-12 | NFR-01 to NFR-03 | Static check | `node --test` | Pass |
| Browser check | FR-01 to FR-05, NFR-01, NFR-02 | Journey | Order at 360 px width, by keyboard and pointer | Correct text and link, no console errors |

Release rule: all tests pass, and no critical or high defect is open.
