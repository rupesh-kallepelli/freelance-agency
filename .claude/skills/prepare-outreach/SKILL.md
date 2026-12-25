---
name: prepare-outreach
description: Draft a personalised first message or follow-up for a qualified lead. Use for stage 3 and for prospects who have not replied. It never sends.
argument-hint: "[lead id or slug] [first | followup]"
---
# Prepare outreach

Request: $ARGUMENTS

## Purpose
Write a short, true and useful message, ready for the owner to approve.

## Trigger conditions
Stage 3 for a first message, and later when a follow-up is due. For someone who has replied, use manage-client-responses.

## Inputs
- An engagement slug whose lead is qualified.
- The lead's facts and a published contact channel.
- `sender_identity` in `config/agency.json`, plus `postal_address` for cold email.

## Execution procedure
1. Read the lead, the communication log and `business/leads/do-not-contact.json`. Stop if the recipient is listed.
2. Choose the published business channel that best fits an enquiry.
3. Pick one fact that matters to this business. Check that its page still says so.
4. Copy `templates/outreach-draft.md` to `business/outreach/<slug>/outreach-01.md`, using the next number each time. Write 60 to 130 words:
   - The specific thing you noticed.
   - Why it may cost them time or customers, worded as a possibility.
   - One idea for improving it, and the business result it could bring.
   - One easy question.
   - Who is writing, and how to opt out.
5. Put exactly the text to send between the `message:start` and `message:end` markers. The send guard compares it with the outgoing message.
6. Read it as the recipient. Cut flattery, jargon, false urgency, and anything that would suit any business.
7. Request approval with `python scripts/agency.py approval request --type send_message --ref <slug> --target <address> --artifact <file> --summary "<purpose>"`.
8. After the owner or manager confirms sending, run `python scripts/agency.py contact log <slug> --event sent --channel email --file <file> --note "<purpose>"`. Suggest a follow-up after 5 to 7 working days, up to `max_followups`.

## Expected outputs
- A numbered draft, a pending approval, and an up-to-date communication log.

## Quality checks
- Each claim about the business appears in its facts.
- There are no invented results, clients or relationships, and no unapproved prices.
- The recipient, subject and body are final.

## Approval requirements
`send_message` for the exact text and recipient, each time. A follow-up needs its own approval.

## Failure and escalation
Stop and tell the agency-manager when:
- Identity details are missing, or the rules on unsolicited messages for that country are unclear.
- The person objects, complains, or asks to stop. Run `python scripts/agency.py dnc add <contact> --reason "<reason>"` first.
- A reply raises price, contract, legal matters or confidential data.
