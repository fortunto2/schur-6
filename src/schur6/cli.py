"""`schur` CLI: every step the agent takes, runnable by hand.

  schur fetch                         download published records (pinned commits)
  schur known                         verify every published record (known-answer control)
  schur verify FILE [--mod N]         check one word
  schur encode FAMILY --out f.cnf     write DIMACS, print size and sha256
  schur solve FAMILY [--backend ...]  solve, verify, save a receipt in runs/
  schur cube gen FAMILY --cells ...   split into cubes (JSON)
  schur cube run FAMILY --cubes F     solve cubes in parallel, resumable JSONL log
  schur distance A B --mod N          distance to a record, as in Chen et al.

FAMILY options: --n N [--mod M] [--pal] [--frame Q,d] [--nomid] [--prefix WORDFILE:L]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import known
from .encode import Frame, Spec, build
from .word import (
    distance,
    is_palindromic,
    load,
    modular_violations,
    violations,
)


def _family_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--n", type=int, required=True, help="colour 1..n")
    p.add_argument("--k", type=int, default=6)
    p.add_argument("--mod", type=int, help="sum-free modulo N (needs n = N-1)")
    p.add_argument("--pal", action="store_true", help="c(x) = c(N-x)")
    p.add_argument("--frame", help="Q,d of the Chen-Zhu-Long frame")
    p.add_argument("--nomid", action="store_true", help="frame without the solid middle (F4)")
    p.add_argument("--prefix", help="WORDFILE:L fixes c(1..L) from a known word")


def _spec(a: argparse.Namespace) -> Spec:
    frame = None
    if a.frame:
        q, d = (int(t) for t in a.frame.split(","))
        frame = Frame(Q=q, d=d, solid_middle=not a.nomid)
    fixed: dict[int, int] = {}
    if a.prefix:
        path, length = a.prefix.rsplit(":", 1)
        w = load(path)
        fixed = {x: w[x - 1] for x in range(1, int(length) + 1)}
    return Spec(
        n=a.n,
        k=a.k,
        modulus=a.mod,
        palindromic=a.pal,
        frame=frame,
        fixed=fixed,
        break_symmetry=not fixed,
    )


def cmd_known(_: argparse.Namespace) -> int:
    rows = []
    for i, w in enumerate(known.mckenna_538()):
        rows.append((f"mckenna-538[{i}]", w, 539))
    rows.append(("chen-537", known.chen_537(), 538))
    sols = known.chen_solutions_537()
    evolved = known.chen_evolved()
    ok = True
    for name, w, N in rows:
        bad = violations(w)
        mod_bad = len(modular_violations(w, N)) if len(w) == N - 1 else None
        pal = is_palindromic(w, N) if len(w) == N - 1 else None
        print(
            f"{name}: n={len(w)} colours={max(w) + 1} violations={len(bad)} "
            f"mod{N}-violations={mod_bad} palindromic={pal}"
        )
        ok &= not bad
    bad_sols = sum(1 for w in sols if violations(w, 1))
    print(f"chen-solutions537: {len(sols)} words, {bad_sols} invalid")
    lengths: dict[int, int] = {}
    bad_ev = 0
    for w in evolved:
        lengths[len(w)] = lengths.get(len(w), 0) + 1
        bad_ev += bool(violations(w, 1))
    print(
        f"chen-evolved: {len(evolved)} words, {bad_ev} invalid, by length "
        f"{dict(sorted(lengths.items()))}"
    )
    longest = max([len(w) for _, w, _ in rows] + list(lengths))
    print(f"longest verified published word: n = {longest}  (target: {longest + 1})")
    ok &= bad_sols == 0 and bad_ev == 0 and len(sols) == 131
    print("KNOWN-ANSWER: PASS" if ok else "KNOWN-ANSWER: FAIL")
    return 0 if ok else 1


def cmd_verify(a: argparse.Namespace) -> int:
    w = load(a.file)
    bad = violations(w, limit=10)
    print(f"n={len(w)} colours={max(w) + 1} violations(first 10)={bad}")
    if a.mod:
        print(
            f"mod {a.mod}: violations={len(modular_violations(w, a.mod))} "
            f"palindromic={is_palindromic(w, a.mod)}"
        )
    return 1 if bad else 0


def cmd_encode(a: argparse.Namespace) -> int:
    cnf = build(_spec(a))
    if a.out:
        Path(a.out).write_text(cnf.dimacs())
    print(
        json.dumps(
            {
                "label": cnf.spec.label(),
                "vars": cnf.nvars,
                "clauses": len(cnf.clauses),
                "sha256": cnf.sha256(),
            }
        )
    )
    return 0


def cmd_solve(a: argparse.Namespace) -> int:
    from .solve import solve_external, solve_pysat

    cnf = build(_spec(a))
    if a.backend == "pysat":
        r = solve_pysat(cnf)
    else:
        r = solve_external(cnf, binary=a.backend, timeout=a.timeout, seed=a.seed)
    path = r.save()
    print(f"{r.status} {r.label} {r.seconds}s -> {path}")
    if r.word:
        print(r.word)
    return 0 if r.status != "SAT-REJECTED" else 1


def cmd_cube(a: argparse.Namespace) -> int:
    from . import cube

    cnf = build(_spec(a))
    if a.action == "gen":
        cells = [int(t) for t in a.cells.split(",")]
        cubes, dropped = cube.generate(cnf, cells)
        Path(a.cubes).write_text(
            json.dumps({"label": cnf.spec.label(), "cells": cells, "cubes": cubes})
        )
        print(f"{len(cubes)} cubes, {dropped} refuted by propagation -> {a.cubes}")
        return 0
    data = json.loads(Path(a.cubes).read_text())
    if data["label"] != cnf.spec.label():
        print(f"cube file is for {data['label']}, not {cnf.spec.label()}", file=sys.stderr)
        return 2
    only = None
    if a.sample:
        import random

        n = len(data["cubes"])
        only = sorted(random.Random(a.sample_seed).sample(range(n), min(a.sample, n)))
        print(f"sample {len(only)} of {n} cubes (seed {a.sample_seed})")
    tally = cube.run(
        cnf,
        data["cubes"],
        Path(a.log),
        jobs=a.jobs,
        binary=a.backend,
        timeout=a.timeout,
        seed=a.seed,
        only=only,
    )
    print(tally)
    return 0


def cmd_distance(a: argparse.Namespace) -> int:
    print(f"{distance(load(a.a), load(a.b), a.mod):.3f}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="schur")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fetch")
    sub.add_parser("known")
    v = sub.add_parser("verify")
    v.add_argument("file")
    v.add_argument("--mod", type=int)
    e = sub.add_parser("encode")
    _family_args(e)
    e.add_argument("--out")
    s = sub.add_parser("solve")
    _family_args(s)
    s.add_argument("--backend", default="kissat", choices=["pysat", "kissat", "cadical"])
    s.add_argument("--timeout", type=float, default=600)
    s.add_argument("--seed", type=int, default=1)
    c = sub.add_parser("cube")
    c.add_argument("action", choices=["gen", "run"])
    _family_args(c)
    c.add_argument("--cells", help="comma-separated 1-based cells to split on (gen)")
    c.add_argument("--cubes", required=True)
    c.add_argument("--log", default="runs/cubes.jsonl")
    c.add_argument("--jobs", type=int, default=4)
    c.add_argument("--backend", default="kissat", choices=["kissat", "cadical"])
    c.add_argument("--timeout", type=float, default=3600)
    c.add_argument("--seed", type=int, default=1)
    c.add_argument("--sample", type=int, help="run only this many cubes, chosen at random")
    c.add_argument("--sample-seed", type=int, default=0)
    d = sub.add_parser("distance")
    d.add_argument("a")
    d.add_argument("b")
    d.add_argument("--mod", type=int, required=True)
    a = p.parse_args(argv)
    if a.cmd == "fetch":
        for path in known.fetch():
            print(f"{known.sha256(path)}  {path.name}")
        return 0
    return {
        "known": cmd_known,
        "verify": cmd_verify,
        "encode": cmd_encode,
        "solve": cmd_solve,
        "cube": cmd_cube,
        "distance": cmd_distance,
    }[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
