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
