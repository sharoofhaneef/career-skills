# Contributing

Thanks for helping. The most useful contributions right now are:

- **Market packs** for countries and roles you know first-hand.
  See [docs/adding-a-market.md](docs/adding-a-market.md).
- **Prompt-injection samples** that get past `tools/textsafety.py`.
  Please report working bypasses privately first (see [SECURITY.md](SECURITY.md)).
- **Bug reports** with steps to reproduce.

## Ground rules

1. **No network code, no dependencies.** Scripts use the Python standard
   library only. CI will fail otherwise.
2. **No personal data.** Never commit a real story bank, profile or CV.
   Use made-up examples.
3. **Tests with changes.** New checks need a test that fails without them.
4. **Credit adapted work.** If you adapt code from another project, add its
   licence and copyright to [NOTICE.md](NOTICE.md).

## Before opening a pull request

```bash
python -m unittest discover -s tests
python tools/security_scan.py
python tools/validate.py --all
```

All three must pass.
