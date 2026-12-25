# Test report: Bakery pre-orders

FICTIONAL EXAMPLE of a report. The test results are real.

Commit: example as shipped. Date: 2026-12-25. Environment: Linux, Node 22, Chromium.
Command and evidence: `node --test`, and a browser script. Output in docs/test-evidence.txt.

| Result | Count |
| :- | -: |
| Automated tests passed | 12 |
| Browser checks passed | 12 |
| Failed | 0 |
| Not run | 3 |

## Not tested, and the risk

- Safari and Firefox: date fields can look different.
- A real screen reader: announcements were checked only through page structure.
- Opening a real mail app: long orders might be cut by some apps.

## Defects

| Id | Severity | Steps, expected, actual | Status |
| :- | :- | :- | :- |
| BUG-01 | Low | Field border contrast expected 3:1, actual 2.9:1 | Fixed, now 4.1:1 |

## Recommendation

Release after a check on an iPhone, because most customers use phones.
