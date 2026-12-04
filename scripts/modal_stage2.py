"""Stage 2 on Modal: one CPU function call per job, billed per second, nothing to destroy.

  uvx --from modal modal run scripts/modal_stage2.py::check          # known answer remotely, cents
  uvx --from modal modal run scripts/modal_stage2.py::main --cap 6   # all jobs, refuses over cap

Each call: 1 physical core, 2 GiB, kissat with the job's own timeout. Receipts come back as
JSON and are written locally to runs/modal-<date>/ (the container disk is discarded).
"""

import json
import subprocess
import sys
import time
from pathlib import Path

import modal  # ty: ignore  (runs through uvx, not a project dependency)

ROOT = Path(__file__).resolve().parents[1]
CPU, MEM_MB = 1.0, 2048
RATE_CORE_H, RATE_GIB_H = 0.0473, 0.008  # `modal billing rates`, 2026-12-04

image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("build-essential", "git")
    .run_commands(
        "git -c advice.detachedHead=false clone -q --depth 1 --branch rel-4.0.4 https://github.com/arminbiere/kissat /opt/kissat",
        "cd /opt/kissat && ./configure && make -j8 && cp build/kissat /usr/local/bin/",
    )
    .pip_install("python-sat==1.9.dev25", "requests", "pytest")
    .env({"PYTHONPATH": "/app/src"})
    .add_local_dir(ROOT / "src", "/app/src")
    .add_local_dir(ROOT / "tests", "/app/tests")
    .add_local_dir(ROOT / "data" / "external", "/app/data/external")
    .add_local_file(ROOT / "pyproject.toml", "/app/pyproject.toml")
)
app = modal.App("schur6-stage2", image=image)


def _machine() -> str:
    cpu = subprocess.run("grep -m1 'model name' /proc/cpuinfo; nproc", shell=True,
                         capture_output=True, text=True).stdout
    ver = subprocess.run(["kissat", "--version"], capture_output=True, text=True).stdout
    return f"{cpu.strip()} | kissat {ver.strip()}"


@app.function(cpu=CPU, memory=MEM_MB, timeout=1800)
def known_answer() -> str:
    t = subprocess.run([sys.executable, "-m", "pytest", "-q", "/app/tests"], cwd="/app",
                       capture_output=True, text=True)
    k = subprocess.run([sys.executable, "-m", "schur6.cli", "known"], cwd="/app",
                       capture_output=True, text=True)
    return f"{_machine()}\n--- pytest exit {t.returncode}\n{t.stdout[-600:]}\n--- known\n{k.stdout}"


@app.function(cpu=CPU, memory=MEM_MB, timeout=3 * 3600, retries=0)
def solve(args: str) -> dict:
    t0 = time.time()
    p = subprocess.run([sys.executable, "-m", "schur6.cli", "solve", *args.split()], cwd="/app",
                       capture_output=True, text=True)
    receipts = sorted(Path("/app/runs").glob("*.json"))
    rec = json.loads(receipts[-1].read_text()) if receipts else {}
    rec.update(args=args, exit=p.returncode, wall=round(time.time() - t0, 1),
               machine=_machine(), stdout=p.stdout[-400:], stderr=p.stderr[:400])
    return rec


@app.local_entrypoint()
def check():
    print(known_answer.remote())


@app.local_entrypoint()
def main(cap: float = 6.0, job_seconds: int = 7200):
    sys.path.insert(0, str(ROOT / "scripts"))
    from stage2_jobs import jobs

    todo = jobs(job_seconds)
    worst = len(todo) * (job_seconds / 3600 + 0.05) * (CPU * RATE_CORE_H + MEM_MB / 1024 * RATE_GIB_H)
    print(f"{len(todo)} jobs, worst case ${worst:.2f} (cap ${cap})")
    if worst > cap:
        raise SystemExit("over the cap: lower job_seconds or raise --cap")
    out = ROOT / "runs" / f"modal-{time.strftime('%Y%m%d-%H%M')}"
    out.mkdir(parents=True, exist_ok=True)
    with (ROOT / "docs" / "ledger.md").open("a") as led:
        led.write(f"- {time.strftime('%F %T')} modal schur6-stage2: {len(todo)} jobs x "
                  f"<= {job_seconds}s, worst ${worst:.2f}, cap ${cap}\n")
    tally: dict[str, int] = {}
    for i, rec in enumerate(solve.map(todo, order_outputs=False, return_exceptions=True)):
        if isinstance(rec, Exception):
            rec = {"status": "ERROR", "note": repr(rec)}
        (out / f"{i:03d}.json").write_text(json.dumps(rec, indent=1) + "\n")
        st = rec.get("status", "?")
        tally[st] = tally.get(st, 0) + 1
        print(f"{st:18} {rec.get('seconds', '')!s:>8}s  {rec.get('args', '')}", flush=True)
        if st == "SAT-VERIFIED" and "--n 537" not in rec.get("args", ""):
            print("!!! SAT-VERIFIED beyond the known answer:", rec.get("word"))
    print(tally)
    (out / "summary.json").write_text(json.dumps(tally) + "\n")
