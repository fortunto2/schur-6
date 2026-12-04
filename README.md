# schur-6

Search for a 6-colouring of 1..539 with no monochromatic x + y = z, which would give
S(6) >= 539. Current record: S(6) >= 538 (McKenna 2026).

```sh
make setup        # uv env
make tools        # kissat, cadical (brew)
make integration  # tests + every published 537/538 word through our verifier
uv run schur --help
```

Status, sources and plan: `docs/state-of-the-art.md`, `docs/plan.md`, `JOURNAL.md`.
