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
- **Blocked:** Vast credit $1.82 (shared with another project's running box), below the cap.

## 2026-12-04: Stage 2 launched on Modal
- **Why Modal:** the user prefers paying there. One function call per job, 1 physical core +
  2 GiB, $0.0473/core-h + $0.008/GiB-h; 33 jobs x <= 2 h, worst case about $4.3, cap $6.
  Month-to-date before launch: $18.92 of the $30 included.
- **Remote known-answer (`modal_stage2.py::check`):** 14 tests pass, `schur known` PASS,
  kissat 4.0.4 built in the image.
- **Run:** `modal run --detach scripts/modal_stage2.py::main --cap 6`, receipts to
  runs/modal-<date>/, log runs/modal-stage2.log. Results: next entry.

## 2026-12-04: Stage 2 results (31 of 33; two n=540 seeds still running)
- **Known-answer:** Chen frame 537 (mod 538, Q=151, d=38) SAT-VERIFIED for both seeds, 210 s and 231 s.
- **Frame without reflection, n=539 mod 540, Q 149..154 x d 37..39:** all 18 UNSAT
  (kissat, uncertified), 14 min to 59 min each. In this frame family 539 does not exist.
- **McKenna prefix L=450..250 extended to 539:** UNSAT in about 0.1 s for every L. Control: the
  same prefix L=450 with n=538 is SAT-VERIFIED in 0.08 s (pysat), so the encoding is not at fault.
- **Palindromic mod 539 (n=538):** 4 of 4 seeds TIMEOUT at 2 h. Symmetric 538 is neither
  found nor ruled out.
- **Palindromic mod 541 (n=540):** seeds 3 and 4 TIMEOUT at 2 h; seeds 1 and 2 were preempted
  by Modal, restarted, and are still running.
- **Cost:** 19.2 core-h in receipts, about $1.2, plus preempted reruns and the last two jobs
  (<= $0.5). Month metered cost went $18.92 -> $38.39, but most of that is another project's
  app on the same workspace. Billed over the $30 credit so far: $8.39 (whole workspace).
- **Conclusion:** the cheap structured families are closed for 539 (frame) or too hard at 2 h on
  one core (palindromic). Next, if we continue: cube-and-conquer on the palindromic families
  across many cores, and DRAT certificates for the frame UNSATs before any of them is cited.

## 2026-12-04: Stage 2 closed
- The last two jobs (palindromic mod 541, n=540, seeds 1 and 2) were preempted over and over
  and restarted from zero each time. By 21:54 neither had a result. The local `modal run`
  client had died earlier, so no receipts for them would have reached runs/. Stopped the app
  (`modal app stop`). Final tally: 31 of 33 jobs with a result, as in the previous entry. The
  workspace month total went $38.39 -> $38.88 over the last hour.
- Lesson: a 2 h single-core job on Modal can be preempted several times. For a long job,
  checkpoint (cubes with a resumable log) or use a box that is not preemptible.

## 2026-12-04: Stage 3 measurement on Vast: palindromic cubes do not finish in 1 h
- **Box:** Vast 64125007, AMD EPYC 7C13, 128 threads, $0.61/h, 1.03 h, ~$0.63. On-box
  `make integration` PASS (tests + known answer), kissat 4.0.4.
- **Cubes:** cells 3..8 with c(1)=0, c(2)=1 and colours 2..5 in first-use order (new filter,
  tested: covers S(3)=13, refutes 14). Both families split into 1074 cubes after 2161
  were refuted by propagation (palindromic mod 539 n=538 and mod 541 n=540, same counts).
- **Run:** a random sample of 128 cubes per family (seed 1), 1 h cap, 64 at a time per family.
  First wave: **64/64 TIMEOUT in both families**. Stopped after the first wave (the second
  could only repeat it), results pulled to runs/box-s3-20261204/, box destroyed.
- **What it means:** a complete search costs more than 1074 thread-hours per family, i.e.
  more than ~$5 per family at this price. That is a lower bound only: nothing finished, so the
  real time per cube is unknown (it could be 2 h or 200 h).
- **Next, if resumed:** one 8 h wave of 128 cubes (~$5) to learn whether cubes end at all;
  or split deeper (cells 3..10) and look at the hardness of the hardest cubes first.
