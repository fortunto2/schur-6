# Plan

Status 2026-12-04: stages 1-2 done (results in JOURNAL.md and README.md). **Paused**: stage 3
needs tens of cores for the palindromic families.

Our edge over the failed 24.5 h evolve campaign: they searched *incompletely* (heuristic
programs, partial residue-class sweeps). We can search *completely* inside chosen families with
SAT + cube-and-conquer on many cores, so every family ends as either a 539 or a certified
"no 539 here". Both outcomes are publishable; only the first is the headline.

## Stage 1: harness (done)
- verifier, encodings, receipts, cubes, pinned records, known-answer tests.

## Stage 2: cheap measurements on the Mac (hours)
1. `make probe538`: palindromic mod-539 family at n=538. SAT -> a symmetric 538 McKenna missed
   (and a strong 539 lead); UNSAT -> explains why the record is asymmetric.
2. Reproduce Chen's frame g at n=537 (N=538, Q=151, d=38) with kissat: time-to-solution is the
   unit cost for everything else. Known-answer for the frame encoding.
3. Same frame shifted to N=540 (n=539), sweep (Q, d) near (151, 38): the cheapest real shot.
4. Measure McKenna's structure: least elements, class sizes, which modular triples break,
   distance to Chen's family (`schur distance`). Turn it into a family to encode.

## Stage 3: families for 539 (server)
Candidates, each one CNF + cubes, ordered by cost:
- near-symmetric: mod-540 sum-free except a small set of allowed broken triples (McKenna has 6-7);
- McKenna's shape with a free prefix: fix the tail structure, split cubes on the first 60-150 cells;
- residue templates mod 5/7/8/11/13 at N=539/540 *completed* where Chen covered 0-83%;
- 160-prefix not 5-coloured (their negative says the sixth colour must enter before 160).
Decision rule: a family whose cubes do not finish in the budget is dropped, journal says why.

## Stage 4: certify negatives
kissat/cadical with DRAT/LRAT output on every UNSAT cube; check with cake_lpr or drat-trim.
Only then "no 539 in family X" goes into a paper.

## Stage 5: if a 539 appears
1. `schur verify`, independent re-check (their check.py logic re-implemented, not executed).
2. Lean 4 proof in McKenna's style (core Lean only, no native_decide). AI-TODO: emitter.
3. Derived bounds (R_6(3) >= 541, S(8), S(11), S(13)) via the published templates.
4. Literature re-check the same day; then the user decides: paper, Zenodo, lefttosolve PR,
   note to McKenna and Chen et al.

## Success metric
Primary: S(6) >= 539. Secondary: number of families closed with certified UNSAT.
