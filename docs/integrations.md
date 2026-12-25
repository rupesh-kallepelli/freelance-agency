# Integrations

The agency works without any of these. Without them, it prepares and you carry out the outside step yourself.

| Capability | Without it | How to add it | Cost |
| :- | :- | :- | :- |
| Email | You paste the approved draft into your mail app and tell the manager it was sent | Connect a mail connector in claude.ai settings, or add an MCP server that you trust with `claude mcp add`. Run `/mcp` to check. | Depends on provider |
| Browser | Research uses web search and page reading only. Pages that need scripts may be unreadable. | Start with `claude --chrome` and the Claude in Chrome extension, or add the Playwright MCP server | Free |
| GitHub | Project history stays on this computer | Install the `gh` CLI and run `gh auth login` yourself | Free tier |
| Hosting | You receive a checklist and exact commands | Install the host's CLI and sign in yourself, using the client's account | Check the host's price page |
| CRM | Leads stay in `business/leads/leads.json` | Add only if you outgrow the file | Varies |
| E-signature and payments | You handle contracts and invoices outside Claude | Keep these manual | Varies |

## Rules for a new connector

- Give it the least access that works. Prefer read and draft access to send access.
- Sign in yourself. Never paste a password or key into the chat.
- The guard lets clearly read-only connector tools through to the normal permission check. It checks sending and deploying tools against an approval, and asks you about everything else.
- The guard compares the full plain text of a message. If a tool sends a saved draft by id, or converts the text to HTML, the call is refused. Send that message yourself.
- Test a new connector by sending to your own address first.
