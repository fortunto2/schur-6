"""Colour words and the one check that counts.

A word is a sequence of colours c(1)..c(n), stored 0-based as a tuple of ints in 0..k-1.
It is a Schur colouring when no colour class contains x, y, x + y (x = y allowed).

This module is the verifier. Everything a solver returns is re-checked here before it is
called a result; nothing else in the repository is trusted to say "valid".
"""

from __future__ import annotations

from itertools import permutations
from math import gcd
from pathlib import Path

Word = tuple[int, ...]


def parse(text: str) -> Word:
    """Digits, one per integer, any base offset (1..6 or 0..5). Whitespace ignored."""
    digits = [int(ch) for ch in text if ch.isdigit()]
    if not digits:
        raise ValueError("empty word")
    low = min(digits)
    if low not in (0, 1):
        raise ValueError(f"colours must start at 0 or 1, got min {low}")
    return tuple(d - low for d in digits)


def load(path: str | Path) -> Word:
    return parse(Path(path).read_text())


def dump(word: Word) -> str:
    """1-based digits, the format of the published .word files."""
    return "".join(str(c + 1) for c in word)


def violations(word: Word, limit: int | None = None) -> list[tuple[int, int, int]]:
    """Monochromatic triples (x, y, x+y) with x <= y, 1-based. Empty list = valid."""
    n = len(word)
    bad: list[tuple[int, int, int]] = []
    for x in range(1, n + 1):
        cx = word[x - 1]
        for y in range(x, n - x + 1):
            if word[y - 1] == cx and word[x + y - 1] == cx:
                bad.append((x, y, x + y))
                if limit is not None and len(bad) >= limit:
                    return bad
    return bad


def is_schur(word: Word, k: int = 6) -> bool:
    return max(word) < k and not violations(word, limit=1)


def modular_violations(word: Word, modulus: int) -> list[tuple[int, int, int]]:
    """Triples monochromatic modulo N, for a word on 1..N-1 (the 536/537 record structure)."""
    if len(word) != modulus - 1:
        raise ValueError(f"modular check needs a word of length N-1 = {modulus - 1}")
    bad = []
    for x in range(1, modulus):
        for y in range(x, modulus):
            z = (x + y) % modulus
            if z and word[x - 1] == word[y - 1] == word[z - 1]:
                bad.append((x, y, z))
    return bad


def is_palindromic(word: Word, modulus: int) -> bool:
    """c(x) = c(N - x) for x in 1..N-1."""
    return all(word[x - 1] == word[modulus - x - 1] for x in range(1, modulus))


def canonical(word: Word) -> Word:
    """Rename colours in order of first use."""
    rename: dict[int, int] = {}
    return tuple(rename.setdefault(c, len(rename)) for c in word)


def agreement(a: Word, b: Word, k: int = 6) -> int:
    """Max positions on which a and b agree over all colour renamings of b."""
    if len(a) != len(b):
        raise ValueError("lengths differ")
    m = [[0] * k for _ in range(k)]
    for ca, cb in zip(a, b, strict=True):
        m[ca][cb] += 1
    return max(sum(m[i][p[i]] for i in range(k)) for p in permutations(range(k)))


def distance(a: Word, b: Word, modulus: int, k: int = 6) -> float:
    """1 - best agreement after a unit multiplier mod N and a colour renaming.

    Same measure as Chen-Zhu-Long's evolve538 report, so "new cluster" claims compare.
    Both words must have length N - 1.
    """
    n = modulus - 1
    if len(a) != n or len(b) != n:
        raise ValueError("distance needs both words of length N - 1")
    best = 0
    for m in range(1, modulus):
        if gcd(m, modulus) != 1:
            continue
        bm = tuple(b[(m * x) % modulus - 1] for x in range(1, modulus))
        best = max(best, agreement(a, bm, k))
    return 1 - best / n
