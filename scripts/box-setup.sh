#!/usr/bin/env bash
# Bootstrap a rented Ubuntu 24.04 box for schur-6 (run on the box, as root).
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq build-essential git tmux rsync curl ca-certificates >/dev/null
# kissat: Ubuntu's package if present, else build the pinned release from source
if ! command -v kissat >/dev/null; then
  apt-get install -y -qq kissat >/dev/null 2>&1 || {
    git clone -q --depth 1 --branch rel-4.0.4 https://github.com/arminbiere/kissat /opt/kissat
    (cd /opt/kissat && ./configure -q && make -s -j"$(nproc)") && ln -sf /opt/kissat/build/kissat /usr/local/bin/kissat
  }
fi
command -v cadical >/dev/null || apt-get install -y -qq cadical >/dev/null 2>&1 || true
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
cd /root/w/schur-6
make setup integration
{ echo "nproc $(nproc)"; lscpu | grep -E 'Model name|^CPU\(s\)'; free -g | head -2; kissat --version; } > runs/machine.txt
echo BOOTSTRAP-OK
