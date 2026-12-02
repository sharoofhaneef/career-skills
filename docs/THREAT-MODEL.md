# Threat model

career-skills is a set of instructions and small scripts that an AI agent
(Claude or similar) runs on a user's own machine. It handles personal career
data and reads content written by strangers. This document lists what could go
wrong and what the project does about it.

## What we protect

| Asset | Why it matters |
| --- | --- |
| Story bank | Real achievements, employers, sometimes client names |
| Profile drafts | Unpublished positioning, job-search intentions |
| The user's LinkedIn account | Automated activity can get it restricted |
| The user's reputation | A false claim in a profile can cost an offer |
| The user's machine | Skills run inside an agent that can use tools |

## Trust boundaries

- **Trusted:** the user's own messages, this repository's reviewed code and
  skills.
- **Untrusted:** anything pasted (job ads, posts, comments, messages), any
  content found through web research, and any market pack that did not come
  from this repository's `markets/reference/`.

## Threats and mitigations

| # | Threat | Mitigation | Where |
| --- | --- | --- | --- |
| T1 | **Prompt injection** in a job ad, post or web page tells the agent to leak data or act | Content is wrapped and treated as data; injection phrases and hidden characters are flagged; skills never take actions based on content | `tools/textsafety.py`, skill instructions |
| T2 | **Poisoned market pack** from research or a contributor | Schema validation, provenance labels, sources required for "researched" rules, injection scan on all rule text, human review for "reference" status | `tools/validate.py`, CI |
| T3 | **Fabricated achievements** in drafts | Story bank is the only source of facts; `factcheck.py` flags unbacked figures | `tools/factcheck.py` |
| T4 | **Data exfiltration** by a script | No network or process imports allowed, checked by AST scan | `tools/security_scan.py` |
| T5 | **Account risk** from automation | No scraping, no auto-posting, no logins, by design | All skills |
| T6 | **Personal data committed** to a public repo | Data lives in `~/.career-skills/`; `.gitignore` patterns as a backstop | `.gitignore` |
| T7 | **Leaked secrets** | No keys needed at all; gitleaks and pattern scan in CI | CI |
| T8 | **Supply chain** | Zero runtime dependencies; CI linters pinned to exact versions; Dependabot for Actions; read-only CI token | `.github/` |
| T9 | **Hidden text** (zero-width, bidi override, Unicode tags) disguising instructions | Rejected in market packs and story banks; repo scan fails on any occurrence | `tools/textsafety.py` |
| T10 | **Oversized input** used to exhaust resources | Size limits on market packs (256 KB) and story banks (512 KB) | validators |

## Known limits

- **Pattern-based injection detection is not complete.** A determined attacker
  can phrase instructions the patterns miss. The main defence is the rule that
  skills never act on content, and the agent's own safeguards. The scanner is
  a second layer, not the first.
- **The fact checker checks numbers, not meaning.** "Led a team" with no team
  in the story bank will not be caught by the script; the skill instructions
  handle that, and the user reviews every draft.
- **Market rules can be wrong.** Provenance labels tell the user how much to
  trust each rule; they do not make a rule true.
- **The agent environment is out of scope.** If the agent itself is given
  network or posting tools, this project cannot stop it from using them. The
  skills instruct it not to.
