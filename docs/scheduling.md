# Scheduled work

Claude Code does not run by itself. Something must start it. No schedule can approve anything: a run prepares work and waits for you.

| Work | When | Where it is defined |
| :- | :- | :- |
| Research, qualification, outreach drafts | Daily | `docs/daily-run.md`, steps 6 and 7 |
| Response review and follow-ups | Daily | Step 5. Without an email connector, paste replies into the chat. |
| Project status checks, deadlines, maintenance reminders | Daily | Steps 3 and 4 |
| Performance report | Mondays | Step 8 |

## Option 1: claude.ai project (used now)

A scheduled task in the project starts a cloud session each day. Your computer can be off. Records are kept in the project's private files. The routine tells the run not to use connectors. If you connect an account that can send or spend, remember that this is an instruction and not a technical block.

## Option 2: Windows Task Scheduler

This runs on your computer, which must be on and signed in. Records stay in this folder. It has not been tested by the author of this repository.

1. Run `claude` once in this folder, and accept the trust question.
2. In Task Scheduler, create a daily task with program `powershell.exe` and these arguments, using your own path:

```
-NoProfile -Command "Set-Location 'C:\path\to\freelance-agency'; claude -p 'Do the daily run in docs/daily-run.md on this computer. Skip steps 1 and 9, because the records are already here.' --permission-mode acceptEdits | Out-File reports/daily/last-run.txt"
```

Nobody can answer a permission question in this mode, so an action that needs one is refused.

Use one option at a time. Two sets of records will drift apart.
