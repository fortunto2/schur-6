#!/usr/bin/env bash
# Stage 3 measurement on one Vast.ai box (128 threads, <= $0.60/h, dead-man 3 h => <= ~$1.8).
#   VASTBOX=/path/to/vastbox.py bash scripts/launch-stage3.sh
set -euo pipefail
VB=${VASTBOX:?set VASTBOX to the path of vastbox.py}
LABEL=schur6-s3; MAX_DPH=0.60; MAX_HOURS=3; CAP=5
cd "$(dirname "$0")/.."
credit=$(vastai show user --raw | python3 -c 'import json,sys; print(json.load(sys.stdin).get("credit",0))')
python3 -c "import sys; sys.exit(0 if float('$credit') >= $CAP else 1)" \
  || { echo "Vast credit \$$credit < \$$CAP"; exit 3; }
tmp=$(mktemp -d); tar=$tmp/schur6.tgz
git archive --format=tar --prefix=schur-6/ HEAD > "$tmp/s.tar"
tar -rf "$tmp/s.tar" -s ',^data,schur-6/data,' data/external
gzip -c "$tmp/s.tar" > "$tar"
"$VB" up "$LABEL" --offer auto --min-threads 128 --max-dph "$MAX_DPH" --max-hours "$MAX_HOURS"
"$VB" ssh "$LABEL" 'mkdir -p /root/w'
"$VB" push "$LABEL" "$tar" /root/w/
"$VB" ssh "$LABEL" 'cd /root/w && tar xzf schur6.tgz && bash schur-6/scripts/box-setup.sh' | tail -3
"$VB" run "$LABEL" "bash /root/w/schur-6/scripts/stage3_measure.sh"
echo "- $(date '+%F %H:%M') vast $LABEL up, max \$$MAX_DPH/h, dead-man ${MAX_HOURS}h, stage 3 measurement" >> docs/ledger.md
out=runs/box-s3-$(date +%Y%m%d); mkdir -p "$out"
nohup "$VB" watch "$LABEL" --pull /root/w/schur-6/runs/ --local "$out" --then down --every 600 \
  > "$out/watch.log" 2>&1 &
echo "watcher pid $! -> $out"
