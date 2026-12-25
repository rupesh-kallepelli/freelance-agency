# Approval and safety controls

## What protects you

| Layer | What it does | Strength |
| :- | :- | :- |
| `CLAUDE.md` and agent instructions | Tell agents what needs approval | Guidance. A model can make mistakes. |
| Agent tool lists | Specialists have no email, browser or hosting tools. The researcher, who reads the most untrusted pages, has no shell. | Enforced by Claude Code |
| `.claude/settings.json` | Blocks credential files and approval records, asks before pushes, turns off bypass mode | Enforced by Claude Code |
| `guard.py` hook | Checks shell commands, file edits and connector calls before they run | Enforced, but it recognises patterns |
| Approval ledger | Records only decisions you type as a whole message, tied to a hash of the file | Written by a hook, not by agents |
| Claude Code's own prompt | Shows the exact call for you to accept or refuse | Final check |

In a trusted folder, if the guard crashes or Python is missing, the call is blocked.

## How the guard treats actions

| Action | Result |
| :- | :- |
| Send a message with a connected tool | Refused without a live approval for the same recipient, subject and text. Then you are asked. |
| Send a message from the shell | Always refused |
| Deploy command | Refused without a live approval naming the target. Then you are asked. |
| Push, publish, GitHub changes, cloud or hosting tools, remote servers, paid APIs, sending data out, deleting files, other connector actions | You are asked every time |
| Read credential files, change the ledger, switch off the controls | Always refused |
| Change agents, skills, hooks or config | Specialists are refused. The manager must ask you. |
| Any connector action that changes something, by an agent other than the manager | Refused |

Message and deployment approvals work once and expire after 7 days. Any change to the file cancels the approval.

## Decisions you can type

```
APPROVE APR-0001
REJECT APR-0002: price too low
REVOKE APR-0003
```

Type it alone, as the whole message. Claude confirms what was recorded. Check that line before accepting a later prompt.

## Limits you should know

- The guard reads command text. A script that hides what it does could get past it. Keep email, hosting and payment credentials off this computer's environment, and review the prompts.
- Price, promises and contracts are words, so no hook can spot them all. They reach a client only through a message, and you approve the exact text of every message.
- Do not choose "don't ask again" for a risky action.
- Claude Code ignores this folder's hooks until you accept its "trust this folder" question. If the first reply does not mention the agency's state, stop and check.
- The controls load only when Claude Code starts in this folder. Do not start it inside `projects/active/<slug>`.
- For stronger isolation, use WSL2 with Claude Code's sandbox.

`logs/approvals/audit.jsonl` records each guard decision and owner decision.
