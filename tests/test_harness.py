"""Known-answer tests: the verifier and the encoding must reproduce numbers proved by others.

S(1)=1, S(2)=4, S(3)=13 are classical; the encoding must find a colouring at S(k) and
prove none at S(k)+1. The verifier must reject planted defects (a checker we have not seen
say "no" is not trusted).
"""

from pathlib import Path

import pytest

from schur6 import known
from schur6.encode import Frame, Spec, build
from schur6.solve import solve_pysat
from schur6.word import (
    agreement,
    canonical,
    distance,
    is_palindromic,
    is_schur,
    modular_violations,
    parse,
    violations,
)

# Classical 3-colouring of 1..13: {1,4,10,13}, {2,3,11,12}, {5,6,7,8,9}
S3 = tuple({1: 0, 4: 0, 10: 0, 13: 0, 2: 1, 3: 1, 11: 1, 12: 1}.get(x, 2) for x in range(1, 14))


def test_verifier_accepts_classical_s3():
    assert is_schur(S3, k=3)


def test_verifier_rejects_planted_defects():
    for x in range(13):
        for c in range(3):
            if c == S3[x]:
                continue
            w = S3[:x] + (c,) + S3[x + 1 :]
            # recolouring may stay valid; when the verifier says valid, check by brute force
            brute = not any(
                w[a - 1] == w[b - 1] == w[a + b - 1]
                for a in range(1, 14)
                for b in range(1, 14)
                if a + b <= 13
            )
            assert is_schur(w, k=3) == brute


def test_verifier_catches_x_equals_y():
    assert violations((0, 0)) == [(1, 1, 2)]


@pytest.mark.parametrize("k,s", [(1, 1), (2, 4), (3, 13)])
def test_encoding_reproduces_small_schur_numbers(k, s):
    assert solve_pysat(build(Spec(n=s, k=k))).status == "SAT-VERIFIED"
    assert solve_pysat(build(Spec(n=s + 1, k=k))).status == "UNSAT-UNCERTIFIED"


def test_modulus_divisible_by_three_is_empty():
    # 3x = N puts {x, 2x} in one triple with fold f(2x) = x: every colour excluded at x
    cnf = build(Spec(n=479, modulus=480, palindromic=True))
    assert solve_pysat(cnf).status == "UNSAT-UNCERTIFIED"


def test_palindromic_modular_decode_is_symmetric():
    r = solve_pysat(build(Spec(n=12, k=3, modulus=13, palindromic=True)))
    assert r.status == "SAT-VERIFIED"
    w = parse(r.word)
    assert is_palindromic(w, 13) and not modular_violations(w, 13)


def test_frame_rejects_too_small_modulus():
    # frame g needs room for least elements 1,2,3,4,d,Q; a tiny N cannot hold it
    cnf = build(Spec(n=40, modulus=41, palindromic=True, frame=Frame(Q=15, d=5)))
    assert solve_pysat(cnf).status == "UNSAT-UNCERTIFIED"


def test_canonical_and_agreement():
    assert canonical((2, 2, 0, 1)) == (0, 0, 1, 2)
    assert agreement((0, 1, 2), (2, 0, 1), k=3) == 3


def test_distance_zero_to_itself_and_to_multiplier_image():
    w = S3[:12]  # length 12 = N - 1 for N = 13
    assert distance(w, w, 13, k=3) == 0
    w5 = tuple(w[(5 * x) % 13 - 1] for x in range(1, 13))
    assert distance(w, w5, 13, k=3) == 0


def test_spec_guards():
    with pytest.raises(ValueError):
        Spec(n=10, modulus=13)
    with pytest.raises(ValueError):
        Spec(n=12, palindromic=True)


needs_data = pytest.mark.skipif(
    not (Path(__file__).resolve().parents[1] / "data/external/chen-537.col").exists(),
    reason="run `make fetch` first",
)


@needs_data
def test_frame_encoding_admits_chen_537():
    """Known answer for the frame family: Chen's word, pinned cell by cell, must be SAT."""
    w = known.chen_537()
    spec = Spec(n=537, modulus=538, palindromic=True, frame=Frame(Q=151, d=38))
    # their colours are numbered by least element; ours by the frame (same order: 1,2,3,4,38,151)
    fixed = {x: w[x - 1] for x in range(1, 538)}
    r = solve_pysat(build(Spec(**{**spec.__dict__, "fixed": fixed})))
    assert r.status == "SAT-VERIFIED"


@needs_data
def test_plain_encoding_admits_mckenna_538():
    w = known.mckenna_538()[0]
    fixed = {x: c for x, c in enumerate(canonical(w), start=1)}
    r = solve_pysat(build(Spec(n=538, fixed=fixed, break_symmetry=False)))
    assert r.status == "SAT-VERIFIED"


def test_cube_colour_symmetry_filter():
    from itertools import product

    from schur6.cube import first_use_ordered

    assert first_use_ordered((0, 1, 2, 2, 3), 2)
    assert not first_use_ordered((3,), 2)
    assert not first_use_ordered((2, 4), 2)
    # one representative per renaming of colours 2..5 over 3 cells
    reps = [c for c in product(range(6), repeat=3) if first_use_ordered(c, 2)]
    canon = set()
    for c in product(range(6), repeat=3):
        m: dict[int, int] = {0: 0, 1: 1}
        canon.add(tuple(m.setdefault(x, len(m)) for x in c))
    assert sorted(reps) == sorted(canon)


def test_cube_cover_finds_known_solution_small():
    """Cubes with the symmetry filter still cover a solution: S(3) = 13 is SAT in some cube."""
    from pysat.solvers import Solver

    from schur6.cube import generate

    cnf = build(Spec(n=13, k=3))
    cubes, _ = generate(cnf, [3, 4, 5])
    with Solver(name="cadical195", bootstrap_with=cnf.clauses) as s:
        assert any(s.solve(assumptions=c) for c in cubes)
    cnf14 = build(Spec(n=14, k=3))
    cubes14, _ = generate(cnf14, [3, 4, 5])
    with Solver(name="cadical195", bootstrap_with=cnf14.clauses) as s:
        assert not any(s.solve(assumptions=c) for c in cubes14)
