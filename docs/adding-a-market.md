# Adding a market pack

A market pack describes how hiring works for one country (optionally a city
or region), one target role and one goal. Skills read it to tailor every
output.

## Quick start

1. Copy an existing pack from `markets/reference/` and rename it to your new
   `id`, e.g. `ae-cybersecurity-jobs.json`. The file name must match the `id`.
2. Set `country` to the ISO 3166-1 alpha-2 code (`AE`, `DE`, `CA`). The `id`
   must start with the same code in lowercase.
3. Set `language` to a BCP 47 tag such as `en-GB`, `en-US` or `en-IN`.
4. Fill the rule lists. Each rule needs `text` and a `level`.
5. Set `rubric_weights` so the ten sections add up to exactly 100.
6. Run `python tools/validate.py your-pack.json` until it says `ok`.

## Provenance levels

| Level | Use when | Required |
| --- | --- | --- |
| `verified` | A named person with real experience of hiring in that market checked it | `checked` date on the rule, `reviewed_by` on the pack |
| `researched` | It comes from a source you can link | 1 to 5 `https://` URLs in `sources` |
| `unverified` | General knowledge or a reasonable guess | Nothing; skills will ask the user to confirm |

Be honest with levels. An honest `unverified` beats a false `verified`.

## Rule sections

| Section | What goes in it |
| --- | --- |
| `profile_norms` | Spelling, tone, what to include or leave out |
| `hiring_channels` | Where hiring happens: job sites, referrals, recruiters |
| `keywords` | Terms recruiters or buyers search for |
| `credentials` | Certificates or proof that act as filters |
| `outreach_norms` | How direct, how long, how often to follow up |
| `pay_notes` | Currency and conventions; ranges only with a source |
| `avoid` | Things that hurt you in this market |

## Submitting a pack

Open a pull request with the pack and a short note on who checked it and how.
CI must pass. A maintainer reviews before a pack is marked `reference`.
Packs containing hidden characters or instruction-like text are rejected
automatically.
