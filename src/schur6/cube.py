"""Cube-and-conquer: split one family into independent sub-problems and run them in parallel.

A cube fixes the colours of a few chosen cells. Cubes that unit propagation already refutes
are dropped at generation time (recorded as such). The rest are solved one per process with
a timeout, and every finished cube appends one line to a JSONL log, so a run on a rented
server can be killed and resumed without losing work.

A family is refuted only when every cube is UNSAT **with a checked proof**; this module
records solver verdicts, it does not certify them (see solve.py).
"""

from __future__ import annotations

import itertools
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from .encode import CNF
from .solve import solve_external


def first_use_ordered(colours: tuple[int, ...], used: int) -> bool:
    """New colours appear in increasing order: the next unused colour is always `used`.

    With c(1)=0, c(2)=1 fixed, colours 2..k-1 are interchangeable, so every solution has a
    renaming in which they first appear in order along 3, 4, 5, ... Keeping only such cubes
    on cells 3..m loses no solution and divides the cube count by up to (k-2)!.
    """
    for c in colours:
        if c > used:
            return False
        if c == used:
            used += 1
    return True


def generate(cnf: CNF, cells: list[int]) -> tuple[list[list[int]], int]:
    """All colour assignments to `cells` (1-based) that survive unit propagation.

    Colour symmetry is broken when it is safe: symmetry breaking on, no frame, and the cells
    are exactly 3, 4, ..., in order. Returns (cubes, refuted_by_propagation).
    """
    from pysat.solvers import Solver

    k = cnf.spec.k
    canon = (
        cnf.spec.break_symmetry
        and cnf.spec.frame is None
        and not cnf.spec.fixed
        and cells == list(range(3, 3 + len(cells)))
    )
    cubes, dropped = [], 0
    with Solver(name="cadical195", bootstrap_with=cnf.clauses) as s:
        for colours in itertools.product(range(k), repeat=len(cells)):
            if canon and not first_use_ordered(colours, 2):
                continue
            lits = [cnf.var(x, c) for x, c in zip(cells, colours, strict=True)]
            ok, _ = s.propagate(assumptions=lits)
            if ok:
                cubes.append(lits)
            else:
                dropped += 1
    return cubes, dropped


def _one(args):
    cnf, idx, lits, binary, timeout, seed = args
    r = solve_external(cnf, binary=binary, timeout=timeout, seed=seed, assumptions=lits)
    return idx, r


def run(
    cnf: CNF,
    cubes: list[list[int]],
    log: Path,
    jobs: int,
    binary: str = "kissat",
    timeout: float = 3600,
    seed: int = 1,
    only: list[int] | None = None,
) -> dict[str, int]:
    """Solve every cube (or the indices in `only`) not already in `log`.

    Stops early on the first SAT-VERIFIED."""
    done: set[int] = set()
    if log.exists():
        for line in log.read_text().splitlines():
            rec = json.loads(line)
            if rec["status"] not in ("TIMEOUT", "ERROR"):
                done.add(rec["cube"])
    pick = set(range(len(cubes))) if only is None else set(only)
    todo = [
        (cnf, i, c, binary, timeout, seed)
        for i, c in enumerate(cubes)
        if i in pick and i not in done
    ]
    tally: dict[str, int] = {}
    with ProcessPoolExecutor(max_workers=jobs) as pool, log.open("a") as out:
        futures = [pool.submit(_one, t) for t in todo]
        for fut in as_completed(futures):
            idx, r = fut.result()
            tally[r.status] = tally.get(r.status, 0) + 1
            out.write(
                json.dumps({"cube": idx, "status": r.status, "seconds": r.seconds, "word": r.word})
                + "\n"
            )
            out.flush()
            if r.status == "SAT-VERIFIED":
                r.save()
                for f in futures:
                    f.cancel()
                break
    return tally
