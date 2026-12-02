# Changelog

All notable changes are recorded here. Versions follow
[Semantic Versioning](https://semver.org/).

## [0.1.0] - unreleased

### Added
- Market-pack JSON Schema with per-rule provenance (verified, researched,
  unverified) and a 100-point profile rubric.
- Draft market packs: `gb-ai-automation-freelance`, `in-software-jobs`.
- Story bank format and template.
- `tools/validate.py`: schema and meaning checks for market packs, with no
  dependencies.
- `tools/storybank.py`: story bank parser and validator.
- `tools/factcheck.py`: flags figures in a draft that the story bank does not
  back up.
- `tools/security_scan.py`: blocks network and process code, hidden
  characters, prompt-injection phrases and secrets.
- Test suite (64 tests) and CI on Linux and Windows with ruff, bandit and
  gitleaks.
- Threat model, security policy, contributing guide.
