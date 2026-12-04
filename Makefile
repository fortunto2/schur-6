.PHONY: setup tools fetch test lint known integration probe538

setup:            ## python env
	uv sync

tools:            ## SAT solvers on PATH (kissat, cadical); on Linux servers see docs/compute.md
	brew install kissat cadical

fetch:            ## published records at pinned commits -> data/external/
	uv run schur fetch

test:             ## offline: classical S(1..3), planted defects, encoding guards
	uv run pytest -q

lint:
	uv run ruff check src tests
	uv run ruff format --check src tests

known: fetch      ## known-answer: every published 537/538 word passes our verifier
	uv run schur known

integration: test known   ## must be green before any run
	@echo "integration: PASS"

# Stage 2, first measurement (NOT started yet; over 10 min -> run under discovery-lab
# scripts/power-gate.sh on the Mac, or on a rented box, docs/compute.md).
probe538:         ## is there a palindromic, mod-539 colouring of 1..538? (McKenna's is not)
	uv run schur solve --n 538 --mod 539 --pal --backend kissat --timeout 3600
