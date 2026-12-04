"""Run a SAT solver on an encoding and record a receipt.

Backends:
  pysat     CaDiCaL inside Python (python-sat). No timeout: tests and small instances only.
  kissat    external binary on PATH, with a wall-clock timeout (real runs).
  cadical   external binary on PATH, same.

Every SAT answer is decoded and re-checked by word.violations before the receipt says
SAT-VERIFIED. An UNSAT from a solver is reported as UNSAT-UNCERTIFIED: a negative claim in a
paper needs a DRAT/LRAT proof checked independently (docs/plan.md, stage 4).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from .encode import CNF
from .word import dump, is_schur, modular_violations

RUNS = Path(__file__).resolve().parents[2] / "runs"


@dataclass
class Receipt:
    label: str
    cnf_sha256: str
    nvars: int
    nclauses: int
    backend: str
    status: str  # SAT-VERIFIED | SAT-REJECTED | UNSAT-UNCERTIFIED | TIMEOUT | ERROR
    seconds: float
    seed: int | None = None
    assumptions: list[int] | None = None
    word: str | None = None
    note: str = ""

    def save(self, directory: Path = RUNS) -> Path:
        directory.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        path = directory / f"{stamp}-{self.label}-{self.backend}.json"
        path.write_text(json.dumps(asdict(self), indent=1) + "\n")
        return path


def _check(cnf: CNF, model) -> tuple[str, str | None, str]:
    word = cnf.decode(model)
    if not is_schur(word, cnf.spec.k):
        return "SAT-REJECTED", dump(word), "decoded word fails the verifier: encoding bug"
    note = ""
    if cnf.spec.modulus and modular_violations(word, cnf.spec.modulus):
        return "SAT-REJECTED", dump(word), "not sum-free modulo N: encoding bug"
    for x, c in cnf.spec.fixed.items():
        if word[x - 1] != c:
            return "SAT-REJECTED", dump(word), f"fixed cell {x} lost"
    return "SAT-VERIFIED", dump(word), note


def solve_pysat(cnf: CNF, assumptions: list[int] | None = None) -> Receipt:
    from pysat.solvers import Solver

    t0 = time.time()
    with Solver(name="cadical195", bootstrap_with=cnf.clauses) as s:
        ok = s.solve(assumptions=assumptions or [])
        model = s.get_model() if ok else None
    secs = time.time() - t0
    base = dict(
        label=cnf.spec.label(),
        cnf_sha256=cnf.sha256(),
        nvars=cnf.nvars,
        nclauses=len(cnf.clauses),
        backend="pysat",
        seconds=round(secs, 3),
        assumptions=assumptions,
    )
    if not ok:
        return Receipt(status="UNSAT-UNCERTIFIED", **base)
    status, word, note = _check(cnf, model)
    return Receipt(status=status, word=word, note=note, **base)


def solve_external(
    cnf: CNF,
    binary: str = "kissat",
    timeout: float = 600,
    seed: int = 1,
    assumptions: list[int] | None = None,
    workdir: Path | None = None,
) -> Receipt:
    exe = shutil.which(binary)
    base = dict(
        label=cnf.spec.label(),
        cnf_sha256=cnf.sha256(),
        nvars=cnf.nvars,
        nclauses=len(cnf.clauses) + len(assumptions or []),
        backend=binary,
        seconds=0.0,
        seed=seed,
        assumptions=assumptions,
    )
    if exe is None:
        return Receipt(status="ERROR", note=f"{binary} not on PATH (make tools)", **base)
    with tempfile.TemporaryDirectory(dir=workdir) as tmp:
        path = Path(tmp) / "f.cnf"
        path.write_text(cnf.dimacs(assumptions))
        args = [exe, f"--seed={seed}", str(path)]
        t0 = time.time()
        try:
            proc = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            base["seconds"] = round(time.time() - t0, 1)
            return Receipt(status="TIMEOUT", **base)
        base["seconds"] = round(time.time() - t0, 3)
    # SAT competition convention: 10 = SAT, 20 = UNSAT
    if proc.returncode == 20:
        return Receipt(status="UNSAT-UNCERTIFIED", **base)
    if proc.returncode != 10:
        return Receipt(status="ERROR", note=f"exit {proc.returncode}", **base)
    model = [
        int(t)
        for line in proc.stdout.splitlines()
        if line.startswith("v")
        for t in line.split()[1:]
    ]
    status, word, note = _check(cnf, model)
    return Receipt(status=status, word=word, note=note, **base)
