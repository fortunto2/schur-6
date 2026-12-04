"""Print the stage-2 job list, one shell command per line, for `xargs -P`.

Each job is one kissat run with a wall-clock cap; `schur solve` writes a receipt in runs/.
Order = priority: the known-answer job first, then the cheapest real shots.
"""

import sys

T = int(sys.argv[1]) if len(sys.argv) > 1 else 7200  # seconds per job
S = "uv run schur solve --backend kissat"
jobs = []
# (a) known answer on this machine: Chen's frame g at 537 must come back SAT
jobs += [f"{S} --n 537 --mod 538 --pal --frame 151,38 --seed {s} --timeout {T}" for s in (1, 2)]
# (b) probe538: any palindromic mod-539 colouring of 1..538? (McKenna's is not one)
jobs += [f"{S} --n 538 --mod 539 --pal --seed {s} --timeout {T}" for s in range(1, 5)]
# (c) symmetric 540: palindromic mod 541. N=540 is empty (3 | N), so a symmetric 539 must be
#     a symmetric 540: the next symmetric record is +2, not +1.
jobs += [f"{S} --n 540 --mod 541 --pal --seed {s} --timeout {T}" for s in range(1, 5)]
# (d) frame g without reflection (Chen's F3 shape) at N=540, (Q, d) around (151, 38)
for q in range(149, 155):
    for d in (37, 38, 39):
        jobs.append(f"{S} --n 539 --mod 540 --frame {q},{d} --seed 1 --timeout {T}")
# (e) McKenna's word as a prefix, extend to 539; SAT is complete where their programs were not
for L in (450, 400, 350, 300, 250):
    jobs.append(
        f"{S} --n 539 --prefix data/external/mckenna-538.word:{L} --seed 1 --timeout {T}"
    )
print("\n".join(jobs))
