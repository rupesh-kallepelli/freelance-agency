# Code review: Bakery pre-orders

FICTIONAL EXAMPLE. Written by the same author as the code, so it is not an independent review. In a real project, solution-architect reviews.

Commit: example as shipped. Date: 2026-12-25.
Commands run and results: `node --test`, 12 passed.

| Severity | File and line | Finding and effect | Suggested fix | Status |
| :- | :- | :- | :- | :- |
| Low | style.css line 1 | Field border contrast was 2.9:1, below the 3:1 minimum | Darken the border | Fixed, now 4.1:1 |
| Low | page.js | The page cannot know whether the customer sent the email | Say so on the page | Accepted, wording added |

Verdict: approved
