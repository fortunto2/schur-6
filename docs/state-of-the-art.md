# State of the art, 2026-12-04

S(k): the largest n such that 1..n splits into k sum-free sets (x = y allowed).

| k | value / bounds | source |
|---|---|---|
| 5 | S(5) = 160 | Heule 2017, SAT with a verified proof |
| 6 | 538 <= S(6) <= 1836 | lower: McKenna, Nov 2026 (below); upper: as listed on lefttosolve, source not checked yet |

## Timeline of the S(6) lower bound

- **536**: Fredricksen and Sweet, EJC 7 (2000) R32, search over symmetric sum-free partitions.
- **537**: Chen, Zhu, Long, arXiv:2610.31362 (22 Oct 2026). 131 inequivalent partitions, all
  palindromic and sum-free modulo 538, frame g with N=538, Q=151, d=38; families F1..F5.
  Repo github.com/jeffchen006/Schur-Number-6 (pinned 5148494). Kissat on the frame CNF.
- **538**: A. McKenna, Nov 2026, doi:10.5281/zenodo.23937655, github.com/mysticflounder/schur-538
  (pinned 47c01b3), Lean 4 proof without native_decide. Found by an LLM-evolved search program.
  Derived: S(8) >= 5382, S(11) >= 204588, S(13) >= 2045882.

## The 539 attempt that failed (what not to repeat)

Chen et al., evolve538/ (21-22 Nov 2026): FunSearch/AlphaEvolve-style loop, 47 generations,
about 24.5 h, 8 islands (3 Claude Opus 5.5, 3 GPT-6.2, 2 Gemini 4 Neon), 1676 programs,
2359 long runs of 900 CPU-s. Result: 13 programs reach 538 from a blank start in 120 CPU-s;
1021 words of n=538; **no 539**; every evolved 538 within distance 0.139 of McKenna's (no new
cluster). Their scoped negatives (not proofs):
- first 160 numbers in 5 colours: stops at 535-536; no 537 has this (cube-and-conquer over the
  1616 Heule backdoors of S(5)=160);
- a fixed prefix of length >= 50 never grew to a new length;
- residue-class structures at N=539 and N=540 (moduli 5, 7, 8, 11, 13, ...) searched exactly,
  0-83% of cells covered, no solution.

## Measured here (2026-12-04, `make known`)

- McKenna's two 538 words are valid, **not palindromic and not sum-free modulo 539**
  (6 and 7 modular violations). So the record left the symmetric modular family that produced
  536 and 537. Open question with a clean answer: is there any palindromic mod-539 colouring
  of 1..538? (`make probe538`, not run yet.)
- Chen's 537 certificate: valid, palindromic, sum-free mod 538. 131 solutions and 1629 evolved
  words: all valid by our verifier.
- Plain palindromic mod-N SAT is slow already far below the record: N=400 took 293 s in
  CaDiCaL (pysat) on the M5. Structure has to come from somewhere.
- N divisible by 3 is empty for modular families: x = N/3 gives {x, 2x} with 2x = -x.

## Why 539 matters beyond one integer

S(6) >= 539 gives R_6(3) >= 541 (R_k(3) >= S(k) + 2) and, through the published templates,
larger S(8), S(11), S(13). A Lean certificate in McKenna's style makes it machine-checked.

## Lemma used in planning (checked by test, trivial)

A palindromic colouring sum-free mod N is impossible when 3 | N: for x = N/3, 2x = N - x has
the colour of x, and x + x = 2x is monochromatic. So **no symmetric 539 exists** (it would
need N = 540). The symmetric family jumps from 538 (N = 539, open: `probe538`) to 540
(N = 541). A 539 is either asymmetric or a symmetric 540.
