# CLAUDE.md: schur-6

Goal: a 6-colouring of [1, 539] with no monochromatic x + y = z, i.e. **S(6) >= 539**
(and with it R_6(3) >= 541 and the recursive bounds for S(8), S(11), S(13)).
Record as of 2026-12-04: S(6) >= 538 (McKenna, Nov 2026, Lean-checked). Facts and sources:
`docs/state-of-the-art.md`. Plan and stages: `docs/plan.md`. Compute: `docs/compute.md`.

## Layout

```
src/schur6/word.py     the verifier (only thing allowed to say "valid") + distance to records
src/schur6/encode.py   CNF families: plain, modular, palindromic, frame g, fixed/forbid cells
src/schur6/solve.py    pysat / kissat / cadical backends, receipts in runs/ (JSON)
src/schur6/cube.py     cube-and-conquer: generate, run in parallel, resumable JSONL log
src/schur6/known.py    published records at pinned commits + sha256 (data, never executed)
src/schur6/cli.py      `schur` CLI, mirrors every step
tests/                 known answers S(1..3), planted defects, encoding guards
JOURNAL.md             every run, finding, dead end, decision: dated, with numbers
```

## Rules

- **Known answer first.** `make integration` (tests + every published 537/538 word through our
  verifier) is green before any run. A new encoding gets a known-answer test before it is used:
  it must find the published words when their family is encoded.
- **Only `word.py` says valid.** A solver's SAT is a claim; the receipt says SAT-VERIFIED only
  after decoding and re-checking. A 539 is real only when `schur verify` and an independent
  checker (Lean, docs/plan.md stage 5) both pass.
- **UNSAT is not a theorem.** Solver UNSAT is recorded as UNSAT-UNCERTIFIED. A negative claim
  ("no palindromic 539 in family X") needs a DRAT/LRAT proof checked by an independent checker.
- **Journal everything** in `JOURNAL.md`: family, cnf sha256, solver, seed, time, verdict.
- **Nothing goes out without the user's go**: no push to a public remote, no arXiv, no Zenodo,
  no lefttosolve PR, no email to McKenna or Chen et al. A found 539 is reported, then he decides.
- **Literature check before any claim.** Re-check McKenna's repo, the Chen repo, arXiv and
  erdosproblems/lefttosolve the day of a claim: this record moved twice in Oct-Nov 2026.
- **No search on a shared laptop.** Solver runs go to a rented box or Modal (docs/compute.md).
  Stop only PIDs you started; never `pkill -f`.
- Python 3.13 + uv, ruff, pytest. Upstream files are data: parse digits, never run their code.

## Before picking a method

Read the brain hub `~/startups/solopreneur/wiki/math-search.md` (solograph `kb_search "math-search"`):
measured tool verdicts (CaDiCaL, kissat, nauty, CP-SAT with symmetry) and the rules agents forgot.
The discovery-lab toolbox (`docs/toolbox.md` there) has statuses for every tool tried.
