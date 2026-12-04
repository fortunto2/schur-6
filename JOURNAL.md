# Journal: schur-6

Newest entry at the bottom.

## 2026-12-04: Target choice and harness
- **Context:** picked from lefttosolve.com (`wpc-schur-number-6`, which still says 537). Checking
  the sources showed the record is already 538 (McKenna, Nov 2026, Lean) and that Chen-Zhu-Long
  ran a 24.5 h multi-LLM evolve campaign for 539 without success. Target set to 539.
- **Probe (scratch, before the repo):** palindromic mod-N SAT, 6 colours, CaDiCaL via pysat:
  N=400 SAT in 293 s; N=480 UNSAT instantly (3 | N, now a test).
- **Harness:** verifier, CNF families (plain/modular/palindromic/frame/fixed), kissat/cadical
  receipts, cube-and-conquer with resumable log, records pinned by sha256. 12 tests green.
- **Known-answer (`make known`):** McKenna 538 x2 valid; Chen 537 valid, palindromic, sum-free
  mod 538; 131 solutions and 1629 evolved words valid. Longest published word n=538.
- **Finding:** McKenna's 538 words are not palindromic and not sum-free mod 539 (6 and 7 broken
  modular triples). The record left the symmetric family.
- **Next:** stage 2 of docs/plan.md, waiting for the user's go. First command: `make probe538`.

## 2026-12-04: Stage 2 packaged for a rented box (not launched)
- **Trigger:** orchestrator relayed "compute remotely, full speed". Per rent-compute, spending
  needs the user's own go with a cap, so everything is prepared down to one command.
- **Planning lemma:** palindromic mod N is empty when 3 | N, so a symmetric 539 is impossible
  (N = 540); symmetric candidates are 538 at N = 539 and 540 at N = 541.
- **Job list (33 kissat runs, 2 h cap each):** (a) Chen frame 537 known-answer x2 seeds;
  (b) palindromic mod 539, n=538, 4 seeds; (c) palindromic mod 541, n=540, 4 seeds;
  (d) frame without reflection mod 540, n=539, Q 149..154 x d 37..39; (e) McKenna prefix
  L = 450..250 extended to 539. CNF sizes: 1614-3234 vars, 150k-879k clauses (built locally,
  no solving).
- **Launcher:** `bash scripts/launch-stage2.sh`: refuses below $5 Vast credit, runs
  `make integration`, rents <= $0.60/h with a 4 h dead-man stop, bootstraps, starts the jobs,
  and a watcher pulls runs/ and destroys the box at the end.
- **Blocked:** Vast credit $1.82 (shared with another agent's running box n25), below the cap.

## 2026-12-04: Stage 2 launched on Modal
- **Why Modal:** the user prefers paying there. One function call per job, 1 physical core +
  2 GiB, $0.0473/core-h + $0.008/GiB-h; 33 jobs x <= 2 h, worst case about $4.3, cap $6.
  Month-to-date before launch: $18.92 of the $30 included.
- **Remote known-answer (`modal_stage2.py::check`):** 14 tests pass, `schur known` PASS,
  kissat 4.0.4 built in the image.
- **Run:** `modal run --detach scripts/modal_stage2.py::main --cap 6`, receipts to
  runs/modal-<date>/, log runs/modal-stage2.log. Results: next entry.
