#!/usr/bin/env bash
# Stage 2 on one rented Vast.ai CPU box, end to end. Run on the laptop:
#   bash scripts/launch-stage2.sh            (needs the user's go and Vast credit >= CAP)
# Caps: <= $0.60/h, dead-man stop after 4 h, so the worst case is about $2.40 + disk.
set -euo pipefail
# vastbox.py: the rent-compute skill of github.com/fortunto2/solo-factory
VB=${VASTBOX:?set VASTBOX to the path of vastbox.py}
LABEL=schur6-s2; MAX_DPH=0.60; MAX_HOURS=4; CAP=5; JOB_SECONDS=7200
cd "$(dirname "$0")/.."

credit=$(vastai show user --raw | python3 -c 'import json,sys; print(json.load(sys.stdin).get("credit",0))')
python3 -c "import sys; sys.exit(0 if float('$credit') >= $CAP else 1)" \
  || { echo "Vast credit \$$credit < cap \$$CAP: top up in Billing first"; exit 3; }
make integration >/dev/null   # known answer locally before anything is rented

tar=$(mktemp -d)/schur6.tgz
git archive --format=tar --prefix=schur-6/ HEAD > "${tar%.tgz}.tar"
tar -rf "${tar%.tgz}.tar" -s ',^data,schur-6/data,' data/external
gzip -c "${tar%.tgz}.tar" > "$tar"

"$VB" up "$LABEL" --offer auto --max-dph "$MAX_DPH" --max-hours "$MAX_HOURS"
"$VB" ssh "$LABEL" 'mkdir -p /root/w'
"$VB" push "$LABEL" "$tar" /root/w/
"$VB" ssh "$LABEL" 'cd /root/w && tar xzf schur6.tgz && bash schur-6/scripts/box-setup.sh' | tail -3
"$VB" run "$LABEL" "bash /root/w/schur-6/scripts/stage2.sh $JOB_SECONDS"
echo "$(date -u +%FT%TZ) $LABEL up max_dph=$MAX_DPH max_hours=$MAX_HOURS cap=\$$CAP stage2" >> docs/ledger.md
out=runs/box-$(date +%Y%m%d)
mkdir -p "$out"
echo "running. watcher: $VB watch $LABEL --pull /root/w/schur-6/runs/ --local $out --then down"
nohup "$VB" watch "$LABEL" --pull /root/w/schur-6/runs/ --local "$out" --then down --every 600 \
  > "$out/watch.log" 2>&1 &
echo "watcher pid $!"
