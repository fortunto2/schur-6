#!/usr/bin/env bash
# Stage 3 measurement on the box: how expensive is a complete search of the two palindromic
# families? Split each into cubes on cells 3..8, run a random sample with a 1 h cap per cube,
# half the threads per family. Run from /root/w/schur-6:  bash scripts/stage3_measure.sh
set -uo pipefail
cd /root/w/schur-6
export PATH="$HOME/.local/bin:$PATH"
T=${T:-3600}; SAMPLE=${SAMPLE:-128}; CELLS=3,4,5,6,7,8
J=$(( $(nproc) / 2 ))
fam() {  # name, family args
  local name=$1; shift
  uv run schur cube gen "$@" --cells $CELLS --cubes runs/$name.cubes.json > runs/$name.gen.txt 2>&1
  uv run schur cube run "$@" --cubes runs/$name.cubes.json --log runs/$name.cubes.jsonl \
    --jobs $J --timeout $T --sample $SAMPLE --sample-seed 1 > runs/$name.run.txt 2>&1
}
fam pal540 --n 540 --mod 541 --pal &
fam pal538 --n 538 --mod 539 --pal &
wait
for f in runs/pal*.cubes.jsonl; do
  echo "== $f"; python3 -c "import json,sys,collections; c=collections.Counter(json.loads(l)['status'] for l in open(sys.argv[1])); print(dict(c))" "$f"
done > runs/stage3.summary
cat runs/pal*.gen.txt >> runs/stage3.summary
