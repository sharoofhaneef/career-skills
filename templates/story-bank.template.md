# Story bank

This file is the only source of facts the skills may use about you. If a
number, result or achievement is not written here, the skills will not put it
in your profile, posts or messages. They mark it `[NEEDS RECEIPT]` instead.

Keep your real copy at `~/.career-skills/story-bank.md`. Never commit it.
The `story-bank` skill can interview you and fill this in.

## Format

One story per `##` heading. The ID must be `S-` plus three digits and unique.
Fields are `- key: value` lines. Required: what, result, when, where.

| Field | Required | Meaning |
| --- | --- | --- |
| what | yes | What you did, in one or two sentences |
| result | yes | What changed because of it. Put real numbers here. |
| when | yes | `YYYY` or `YYYY-MM` |
| where | yes | Company, client type or project |
| proof | no | A link, or `private` if you can show it on request |
| can_share | no | `yes`, `no` or `anonymised` (default `anonymised`) |
| tags | no | Comma-separated, e.g. `automation, security` |

---

## S-001: Example - automated booking-to-cleaning handoff
- what: Built a workflow that turns each new short-let booking into a cleaning job with checklist and time slot.
- result: Cut manual scheduling from about 5 hours a week to under 30 minutes.
- when: 2025-06
- where: Short-let cleaning business
- proof: private
- can_share: anonymised
- tags: automation, operations

## S-002: Example - replace with your own
- what: Describe what you did.
- result: Describe what changed, with numbers you can back up.
- when: 2026
- where: Where it happened
- can_share: no
