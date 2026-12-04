#!/usr/bin/env bash
# Run on the box inside tmux:  tmux new -d -s s2 'bash scripts/stage2.sh 7200'
set -uo pipefail
cd /root/w/schur-6
export PATH="$HOME/.local/bin:$PATH"
T=${1:-7200}
uv run python scripts/stage2_jobs.py "$T" > runs/stage2.jobs
P=$(( $(nproc) < $(wc -l < runs/stage2.jobs) ? $(nproc) : $(wc -l < runs/stage2.jobs) ))
xargs -P "$P" -I{} bash -c '{} >> runs/stage2.log 2>&1' < runs/stage2.jobs
echo "EXIT $?" >> runs/stage2.log
grep -h '"status"' runs/*.json | sort | uniq -c > runs/stage2.summary
touch runs/.done
