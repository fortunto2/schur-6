# schur-6: searching for S(6) >= 539

A 6-colouring of 1..539 with no monochromatic x + y = z would give **S(6) >= 539** (and with it
R_6(3) >= 541). The record is S(6) >= 538 (A. McKenna, Nov 2026, Lean-checked; before that 537
by Chen, Zhu and Long, and 536 by Fredricksen and Sweet, 2000).

This repository is a SAT harness for that search and the results of its first round.
**Status: paused, no 539 found.** Everything below is reproducible from this repository.

## Results so far (2026-12-04)

| Family | Jobs | Outcome |
|---|---|---|
| Known answer: Chen's frame (N=538, Q=151, d=38), n=537 | 2 seeds | found again, 210 s and 231 s |
| Frame without reflection, n=539, mod 540, Q 149..154 x d 37..39 | 18 | all UNSAT (14-59 min each) |
| McKenna's 538 word, first L cells fixed (L=250..450), extended to 539 | 5 | UNSAT in ~0.1 s (control: the same prefix with n=538 is SAT) |
| Palindromic, sum-free mod 539, n=538 | 4 seeds | timeout at 2 h |
| Palindromic, sum-free mod 541, n=540 | 4 seeds | timeout at 2 h (2 seeds preempted, see JOURNAL.md) |

kissat 4.0.4, one core per job on Modal, about 20 core-hours and $1.5 in total.
**UNSAT here means "the solver said so"**: no DRAT/LRAT certificate has been checked yet, so
none of the negative rows is a theorem.

Two facts measured along the way:

- McKenna's 538 words are **not palindromic and not sum-free mod 539** (6 and 7 broken modular
  triples). The record left the symmetric modular family that produced 536 and 537.
- A palindromic colouring that is sum-free mod N is impossible when 3 | N (x = N/3 gives
  x + x = N - x). So **no symmetric 539 exists**; the symmetric family jumps from 538 (N=539)
  to 540 (N=541), and a 539 must be asymmetric or come from a symmetric 540.

## Where to continue

1. Cube-and-conquer on the two palindromic families (`schur cube gen/run`) across tens of cores:
   either a symmetric 538 McKenna missed, a symmetric 540, or a certified "none".
2. DRAT/LRAT certificates for the 18 frame UNSATs before citing them.
3. Near-symmetric families: sum-free mod 540 except a few allowed broken triples, as in McKenna's.

Background, sources and the failed 24.5 h multi-LLM campaign of Chen et al.:
[docs/state-of-the-art.md](docs/state-of-the-art.md). Plan: [docs/plan.md](docs/plan.md).
Every run with numbers: [JOURNAL.md](JOURNAL.md). Receipts: `runs/modal-20261204-1740/`.

## Use

```sh
make setup        # uv env (Python 3.13)
make tools        # kissat, cadical (brew; on Linux build from source, see scripts/box-setup.sh)
make integration  # tests + every published 537/538 word through our verifier
uv run schur --help
uv run schur verify WORDFILE                     # the only check that says "valid"
uv run schur solve --n 538 --mod 539 --pal --backend kissat --timeout 3600
uvx --from modal modal run scripts/modal_stage2.py::main --cap 6   # the whole round on Modal
```

Published records are fetched at pinned commits and checked by sha256 (`schur fetch`); they are
data, never executed. Write-up: https://rustman.org/wiki/schur-number-6-search/

License: MIT.
