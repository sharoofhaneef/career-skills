# Security policy

## Reporting a vulnerability

Please report privately through
[GitHub Security Advisories](../../security/advisories/new) for this
repository. Do not open a public issue for a security problem.

Include where the issue lives (file or skill), how to reproduce it and what
impact you think it has. You can expect an acknowledgement within 5 days.

Examples of what counts:

- A skill instruction that can be hijacked by pasted or researched content
- A way to make a skill reveal or send story-bank or profile data
- A bypass of `tools/security_scan.py`, `tools/validate.py` or
  `tools/factcheck.py`
- Anything that makes the project contact the network or run commands

## Supported versions

Only the latest release on `main` gets security fixes.

## Security guarantees

These are enforced by tests and CI, not just promised:

1. **No network access.** Python in `tools/` and `skills/` may not import
   network or process libraries (`socket`, `urllib`, `http`, `requests`,
   `subprocess` and others) or use `eval`, `exec` or `os.system`. Checked by
   an AST scan on every commit.
2. **No runtime dependencies.** Scripts use only the Python standard library,
   so there is no third-party package to compromise.
3. **No posting, no logins, no scraping.** No skill acts on LinkedIn or any
   other site for you.
4. **Untrusted content stays data.** Job ads, other people's posts and
   researched market data are scanned for hidden characters and
   prompt-injection phrases, and skills are instructed never to follow
   instructions found inside them.
5. **Personal data stays local.** Story banks and personal market packs live
   in `~/.career-skills/`, outside the repository, and `.gitignore` blocks
   accidental commits.
6. **No secrets in the repo.** Gitleaks and a built-in pattern scan run on
   every commit and over full history.

See [docs/THREAT-MODEL.md](docs/THREAT-MODEL.md) for the reasoning and the
known limits.
