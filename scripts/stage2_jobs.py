"""Stage-2 job list. Each job is the argument string of one `schur solve` (kissat, one core).

Order = priority: the known-answer job first, then the cheapest real shots.
`python scripts/stage2_jobs.py [T]` prints shell commands for `xargs -P` (Vast path);
scripts/modal_stage2.py imports `jobs()` (Modal path).
"""

import sys


def jobs(t: int = 7200) -> list[str]:
    out = []
    # (a) known answer on the remote CPU: Chen's frame g at 537 must come back SAT
    out += [f"--n 537 --mod 538 --pal --frame 151,38 --seed {s}" for s in (1, 2)]
    # (b) probe538: any palindromic mod-539 colouring of 1..538? (McKenna's is not one)
    out += [f"--n 538 --mod 539 --pal --seed {s}" for s in range(1, 5)]
    # (c) symmetric 540 (mod 541). N=540 is empty (3 | N): no symmetric 539 exists.
    out += [f"--n 540 --mod 541 --pal --seed {s}" for s in range(1, 5)]
    # (d) frame g without reflection (Chen's F3 shape) at N=540, (Q, d) around (151, 38)
    out += [f"--n 539 --mod 540 --frame {q},{d} --seed 1" for q in range(149, 155) for d in (37, 38, 39)]
    # (e) McKenna's word as a fixed prefix, extended to 539 (complete search where theirs was not)
    out += [f"--n 539 --prefix data/external/mckenna-538.word:{L} --seed 1" for L in (450, 400, 350, 300, 250)]
    return [f"{j} --backend kissat --timeout {t}" for j in out]


if __name__ == "__main__":
    t = int(sys.argv[1]) if len(sys.argv) > 1 else 7200
    print("\n".join(f"uv run schur solve {j}" for j in jobs(t)))
