"""CNF encodings of "6-colour [1, n] with no monochromatic x + y = z".

One `Spec` describes a family of colourings; `build` turns it into clauses.
Families, from loose to tight:
  plain        any colouring of 1..n
  modular N    every class sum-free modulo N, on 1..N-1 (all 537/538 records have this)
  palindromic  also c(x) = c(N - x): one variable block per pair {x, N-x}, half the variables
  frame        Chen-Zhu-Long frame g(N, Q, d): least elements 1,2,3,4,d,Q and a solid middle
  fixed/forbid single cells pinned or excluded (prefixes, residue templates, cubes)

Exactly-one per cell (ALO + pairwise AMO), so decoding is unambiguous: Chen's gen.py has no
AMO and warns that its decoder can break the frame; this one cannot.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

from .word import Word


@dataclass(frozen=True)
class Frame:
    """Chen-Zhu-Long frame g, stated on the fold f(x) = min(x, N - x)."""

    Q: int
    d: int
    solid_middle: bool = True  # family F4 drops this


@dataclass(frozen=True)
class Spec:
    n: int
    k: int = 6
    modulus: int | None = None
    palindromic: bool = False
    frame: Frame | None = None
    fixed: dict[int, int] = field(default_factory=dict)  # 1-based position -> 0-based colour
    forbid: frozenset[tuple[int, int]] = frozenset()  # (position, colour) pairs
    break_symmetry: bool = True  # c(1) = 0, c(2) = 1

    def __post_init__(self) -> None:
        if self.modulus is not None and self.n != self.modulus - 1:
            raise ValueError("modular families colour exactly 1..N-1")
        if self.palindromic and self.modulus is None:
            raise ValueError("palindromic needs a modulus")
        if self.frame is not None and self.modulus is None:
            raise ValueError("a frame is defined on the fold, so it needs a modulus")

    def label(self) -> str:
        parts = [f"n{self.n}", f"k{self.k}"]
        if self.modulus:
            parts.append(f"mod{self.modulus}")
        if self.palindromic:
            parts.append("pal")
        if self.frame:
            f = self.frame
            parts.append(f"frameQ{f.Q}d{f.d}" + ("" if f.solid_middle else "-nomid"))
        if self.fixed:
            parts.append(f"fix{len(self.fixed)}")
        if self.forbid:
            parts.append(f"forbid{len(self.forbid)}")
        return "-".join(parts)


@dataclass
class CNF:
    spec: Spec
    nvars: int
    clauses: list[list[int]]

    def dimacs(self, extra_units: list[int] | None = None) -> str:
        units = [[u] for u in (extra_units or [])]
        body = self.clauses + units
        lines = [f"c {self.spec.label()}", f"p cnf {self.nvars} {len(body)}"]
        lines += [" ".join(map(str, c)) + " 0" for c in body]
        return "\n".join(lines) + "\n"

    def sha256(self) -> str:
        return hashlib.sha256(self.dimacs().encode()).hexdigest()

    def var(self, x: int, colour: int) -> int:
        return (_rep(self.spec, x) - 1) * self.spec.k + colour + 1

    def decode(self, model: list[int] | set[int]) -> Word:
        true = {v for v in model if v > 0}
        word = []
        for x in range(1, self.spec.n + 1):
            colours = [c for c in range(self.spec.k) if self.var(x, c) in true]
            if len(colours) != 1:
                raise ValueError(f"cell {x} has colours {colours}: model is not exactly-one")
            word.append(colours[0])
        return tuple(word)


def _rep(spec: Spec, x: int) -> int:
    if spec.palindromic:
        assert spec.modulus is not None
        return min(x, spec.modulus - x)
    return x


def _triples(spec: Spec):
    n, N = spec.n, spec.modulus
    for x in range(1, n + 1):
        for y in range(x, n + 1):
            if N is None:
                z = x + y
                if z > n:
                    break
            else:
                z = (x + y) % N
                if z == 0:
                    continue
            yield x, y, z


def _frame_clauses(spec: Spec, cnf_var) -> list[list[int]]:
    assert spec.frame is not None and spec.modulus is not None
    N, Q, d = spec.modulus, spec.frame.Q, spec.frame.d
    out: list[list[int]] = []
    for x in range(1, spec.n + 1):
        fx = min(x, N - x)
        for j in range(4):  # colours 0..3 have least elements 1..4
            if fx < j + 1:
                out.append([-cnf_var(x, j)])
        if fx < d or Q - d < fx < Q:
            out.append([-cnf_var(x, 4)])
        if fx in (d, N - 2 * Q):
            out.append([cnf_var(x, 4)])
        if fx < Q:
            out.append([-cnf_var(x, 5)])
        if fx == Q or (fx > N - 2 * Q and spec.frame.solid_middle):
            out.append([cnf_var(x, 5)])
    return out


def build(spec: Spec) -> CNF:
    k = spec.k
    reps = sorted({_rep(spec, x) for x in range(1, spec.n + 1)})
    nvars = max(reps) * k
    cnf = CNF(spec, nvars, [])
    v = cnf.var
    seen: set[tuple[int, ...]] = set()
    out: list[list[int]] = []
    for r in reps:
        out.append([(r - 1) * k + c + 1 for c in range(k)])
        for a in range(k):
            for b in range(a + 1, k):
                out.append([-((r - 1) * k + a + 1), -((r - 1) * k + b + 1)])
    for x, y, z in _triples(spec):
        cells = tuple(sorted({_rep(spec, x), _rep(spec, y), _rep(spec, z)}))
        if cells in seen:
            continue
        seen.add(cells)
        for c in range(k):
            out.append([-((r - 1) * k + c + 1) for r in cells])
    if spec.frame is not None:
        out += _frame_clauses(spec, v)
    if spec.break_symmetry and spec.frame is None:
        out += [[v(1, 0)], [v(2, 1)]] if spec.n >= 2 else [[v(1, 0)]]
    for x, c in spec.fixed.items():
        out.append([v(x, c)])
    for x, c in spec.forbid:
        out.append([-v(x, c)])
    cnf.clauses = out
    return cnf
