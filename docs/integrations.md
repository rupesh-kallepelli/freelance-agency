# Integrations

None are connected by default. Without them the agency prepares the work, and you carry out the outside step.

| Integration | What it enables | Why it is needed | Cost | Permissions | Security |
| :- | :- | :- | :- | :- | :- |
| Email | Reading replies, saving drafts, sending approved messages | Otherwise you copy text to and from your mail app | Connector is free; the mail account may not be | Start with read and draft only | A mailbox holds private data. Use a separate business mailbox. |
| Browser | Pages that need scripts, and testing web applications | Research otherwise uses search and simple page reading | Free | Per-site access | It may use your signed-in sites. Allow only the sites you need. |
| Git | Version control for every project | Required | Free | Local files | Never commit secrets or client data |
| GitHub or another host | Backup, review and pipelines for client code | Projects otherwise exist only on one machine | Free tier | Access to chosen repositories only | Make client repositories private |
| Cloud hosting | Staging and production | You otherwise run the prepared commands | Free tiers are limited; cost grows with use | A role limited to one project | Use the client's account, a budget alert, and no owner-level keys |
| Issue tracker | Sharing work with a client's team | `business/register.json` is enough until then | Often a free tier | One project | Keep internal notes out of it |
| Calendar | Meetings and reminders | Dates are otherwise kept in the register | Free | Read, then create events | Invitations contact people, so each needs approval |
| Accounting and e-signature | Invoices and contracts | Do these yourself | Varies | None given to agents | Keep outside Claude |

## Set up

- **Email, calendar:** connect them in claude.ai under Settings, Connectors, or add an MCP server that you trust with `claude mcp add`. Run `/mcp` to check.
- **Browser:** start with `claude --chrome` and the Claude in Chrome extension, or add the Playwright MCP server.
- **Git:** install Git for Windows.
- **GitHub:** install the `gh` command, and run `gh auth login` yourself.
- **Hosting:** install the provider's command line tool, and sign in yourself. Set a budget alert first.

## Rules for a new connector

- Give it the least access that works. Never paste a password or key into the chat, or store one in a file here.
- The guard lets clearly read-only connector tools through to the normal permission check. It checks sending and deploying tools against an approval, asks you about everything else, and refuses changes by any agent except the manager.
- The guard compares the full plain text of a message. If a tool sends a saved draft by id, or converts the text to HTML, the call is refused. Send that message yourself.
- Test a new connector by sending to your own address first.
