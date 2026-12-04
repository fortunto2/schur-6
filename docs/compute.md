# Compute

SAT is CPU-bound and single-threaded per cube: cores matter, GPUs do not.

## Mac (M5, shared): no search here
2026-12-04 the user said the Mac is already overloaded (load ~270 from other agents).
On the Mac only tests and `make known`. Every solver run, stage 2 probes included, goes to a
rented box.

## Rented box (stage 3)
- Shape: 64-192 x86 or ARM cores, 1-2 GB RAM per process, Linux. No GPU.
- Providers and how-to: skill `solo:rent-compute`.
- Setup: `apt install kissat cadical` (or build from source), `curl -LsSf https://astral.sh/uv/install.sh | sh`,
  clone, `make setup integration`, then `schur cube run ... --jobs $(nproc)`.
- The cube log is append-only JSONL: copy it back with rsync; a killed run resumes.
- Budget order of magnitude: $50-300 for days of 64-192 cores. The real cost is unknown until
  stage 2 gives time per cube. Decide the budget after stage 2, not before.
