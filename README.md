# career-skills

**LinkedIn and career skills for Claude that adapt to your country, your role
and your goal, and never invent your achievements.**

Most LinkedIn tools give everyone the same advice. Hiring doesn't work that
way. A profile that wins clients in Manchester reads differently from one that
gets interviews in Bengaluru or Dubai. career-skills starts by building a
*market pack* for where you want to work, then tailors everything to it.

> **Status: v0.1, foundations.** The data formats, validators, fact checker,
> security scanner and CI are done and tested. The skills themselves are
> being built next. See the [roadmap](#roadmap).

## What makes it different

| | Typical LinkedIn AI tools | career-skills |
| --- | --- | --- |
| Market | One generic playbook | A market pack for any country, region, role and goal |
| Facts | Will happily write "grew revenue 40%" | Every figure must trace to your story bank, or it is marked `[NEEDS RECEIPT]` |
| Trust | Advice presented as fact | Every market rule is labelled **verified**, **researched** (with sources) or **unverified** |
| Privacy | Often scrapes LinkedIn or calls third-party APIs | Fully offline scripts. No scraping, no API keys, no telemetry |
| Posting | Some auto-post | Never posts or logs in for you. It drafts; you publish |
| Security | Rarely tested | CI blocks network code, hidden characters, prompt injection and leaked secrets |

## How it works

```
  you ──► market-setup ──► market pack (country, role, goal)
   │                            │
   └──► story-bank ──► your facts (the only source of truth)
                                │
                                ▼
        profile-audit · jd-match · post-writer · outreach
                                │
                                ▼
                 factcheck.py ── every figure backed?
                                │
                                ▼
                      drafts you review and post
```

1. **Market pack.** Pick a country (any ISO code), optionally a city, a target
   role and a goal: `job-seeking`, `freelance-clients` or `authority`. Your
   own Claude researches the hiring norms there and the pack records where
   each rule came from.
2. **Story bank.** A short interview captures your real wins, with numbers.
   This file never leaves your machine.
3. **Skills.** Audit your profile against that market, match yourself to a
   pasted job ad, write posts and outreach, all from your own facts.
4. **Fact check.** `tools/factcheck.py` flags any figure in a draft that your
   story bank doesn't back up.

## Try the tools now

Python 3.10 or newer. No packages to install.

```bash
git clone https://github.com/<your-username>/career-skills.git
cd career-skills

# Check a market pack
python tools/validate.py markets/reference/gb-ai-automation-freelance.json

# Check a story bank
python tools/storybank.py templates/story-bank.template.md

# Find unbacked numbers in a draft
python tools/factcheck.py my-draft.txt templates/story-bank.template.md

# Run the security scan and the test suite
python tools/security_scan.py
python -m unittest discover -s tests
```

## Repository layout

```
.claude-plugin/     plugin manifest for Claude Code
markets/reference/  market packs maintained in this repo
schemas/            JSON Schema for market packs
skills/             the skills (in progress)
templates/          story bank template
tools/              validators, fact checker, security scanner (stdlib only)
tests/              unit tests, including prompt-injection samples
docs/               threat model, how to add a market
```

## Market packs included

| Pack | Country | Goal | Status |
| --- | --- | --- | --- |
| `gb-ai-automation-freelance` | United Kingdom | freelance-clients | draft, awaiting review |
| `in-software-jobs` | India | job-seeking | draft, awaiting review |

Any other country is built on demand by `market-setup`. To contribute a
reviewed pack, see [docs/adding-a-market.md](docs/adding-a-market.md).

## Roadmap

- [x] **v0.1 Foundations:** market-pack schema, story bank format, validators,
      fact checker, security scanner, CI on Linux and Windows
- [ ] **v0.2 Core skills:** `market-setup`, `story-bank`, `profile-audit`, `jd-match`
- [ ] **v0.3 Writing skills:** `post-writer`, `humanizer`, `outreach`
- [ ] **v1.0 Release:** evaluations for each skill, worked case study, demo
- [ ] Later: comments and replies, content planner, CV export, non-English markets

## Security

Security is a design goal, not an add-on. Read the
[threat model](docs/THREAT-MODEL.md) and [SECURITY.md](SECURITY.md) for how
the project handles prompt injection, personal data and supply-chain risk,
and how to report a vulnerability.

## Credits and licence

MIT licence. See [NOTICE.md](NOTICE.md) for projects that informed the design.
