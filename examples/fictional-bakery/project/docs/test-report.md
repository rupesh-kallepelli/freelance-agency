# Test report: Bakery pre-orders

FICTIONAL EXAMPLE of a report. The test results are real.

Commit: example as shipped. Date: 2026-12-25. Environment: Linux, Node 22, Chromium.
Command and evidence: `node --test`, and a browser script. Output in docs/test-evidence.txt.

| Result | Count |
| :- | -: |
| Automated tests passed | 13 |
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
| BUG-02 | Medium | After Back, quantities were restored but the total showed $0.00 | Fixed |
| BUG-03 | Medium | Pressing Enter in the wrong field gave a screen reader nothing new to read | Fixed, not heard in a real screen reader |
| BUG-04 | Low | At 360 px with 200% text, quantity boxes run off screen | Open, accepted |
| BUG-05 | Low | Half an emoji in a cut-off name broke the mail link | Fixed |

BUG-02 to BUG-05 were found by the quality-devops-client-success agent in a live test run.

## Recommendation

Release after a check on an iPhone, because most customers use phones.
