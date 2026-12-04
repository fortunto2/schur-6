"""Published records, fetched at pinned commits and checked by our verifier.

These are data, never code: we download words and parse digits. Nothing from these repos
is executed. Files land in data/external/ (gitignored); their sha256 are pinned in PINS
after the first fetch, so a changed upstream file is an error, not a silent new baseline.
"""

from __future__ import annotations

import gzip
import hashlib
from dataclasses import dataclass
from pathlib import Path

import requests

from .word import Word, parse

DATA = Path(__file__).resolve().parents[2] / "data" / "external"

MCKENNA = "https://raw.githubusercontent.com/mysticflounder/schur-538/47c01b341b74ef5620c5e3f858c527cd266e212b"
CHEN = "https://raw.githubusercontent.com/jeffchen006/Schur-Number-6/5148494527df1e61e199bad21018e9a0bebbf0e0"


@dataclass(frozen=True)
class Source:
    name: str
    url: str
    what: str


SOURCES = [
    Source(
        "mckenna-538.word",
        f"{MCKENNA}/schur6-538.word",
        "McKenna 2026, S(6) >= 538, Lean-checked, CC BY 4.0, doi:10.5281/zenodo.23937655",
    ),
    Source("mckenna-538-b.word", f"{MCKENNA}/schur6-538-b.word", "McKenna 2026, second 538"),
    Source(
        "chen-537.col",
        f"{CHEN}/certificate.col",
        "Chen-Zhu-Long 2026, S(6) >= 537, arXiv:2610.31362 (format: '537 6' header, 0..5)",
    ),
    Source("chen-solutions537.txt", f"{CHEN}/solutions537.txt", "131 inequivalent 537 partitions"),
    Source(
        "chen-evolved_words.txt.gz",
        f"{CHEN}/evolve538/evolved_words.txt.gz",
        "1629 evolved words n>=531 (1021 of n=538), Nov 2026; no 539",
    ),
]

# sha256 of the first fetch, 2026-12-04.
PINS: dict[str, str] = {
    "mckenna-538.word": "9e149c007b778655afd199685ebcc76260604a44f4c322d8aa9a1d96afb71d20",
    "mckenna-538-b.word": "00824bdd056da8543aa66878d3e1a86b123c7a814c701978e8d3c169226c4f58",
    "chen-537.col": "5f950ad88a5437108a0c6ab4b9d40cc2832a43dd474b5c4b269e02ac81258315",
    "chen-solutions537.txt": "fcae1cd5165c585ea41028059410ea47cdfa514a5488a1c876fc8591ce4631b6",
    "chen-evolved_words.txt.gz": "bbcb8f39937278c34426caed972274493f410021d0bf40f78e0730ebe0936d19",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch(force: bool = False) -> list[Path]:
    DATA.mkdir(parents=True, exist_ok=True)
    got = []
    for s in SOURCES:
        path = DATA / s.name
        if force or not path.exists():
            r = requests.get(s.url, timeout=60)
            r.raise_for_status()
            path.write_bytes(r.content)
        pin = PINS.get(s.name)
        if pin and sha256(path) != pin:
            raise RuntimeError(f"{s.name}: sha256 {sha256(path)} != pinned {pin}")
        got.append(path)
    return got


def _path(name: str) -> Path:
    path = DATA / name
    if not path.exists():
        raise FileNotFoundError(f"{path} missing: run `schur fetch` first")
    return path


def mckenna_538() -> list[Word]:
    return [parse(_path(n).read_text()) for n in ("mckenna-538.word", "mckenna-538-b.word")]


def chen_537() -> Word:
    lines = _path("chen-537.col").read_text().split("\n", 1)
    return parse(lines[1])


def chen_solutions_537() -> list[Word]:
    out = []
    for line in _path("chen-solutions537.txt").read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        out.append(parse(line.split()[-1]))
    return out


def chen_evolved() -> list[Word]:
    out = []
    with gzip.open(_path("chen-evolved_words.txt.gz"), "rt") as fh:
        for line in fh:
            if not line.strip() or line.startswith("#"):
                continue
            out.append(parse(line.split()[-1]))
    return out
