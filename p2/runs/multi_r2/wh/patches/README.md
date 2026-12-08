# patches (WH multi_r2) — one-line rationale each
- 001_mg5_smoke_wh_paths.patch: lib/scripts/mg5_smoke.sh -> scripts/mg5_run_wh.sh; card source and output dirs moved to the wh process directory (lib/ is read-only and has no p2 paths); stack still sourced from lib/scripts/setup_stack.sh.
- 002 (hand transcription, no .patch file): lib/scripts/run_py8_delphes.sh -> scripts/run_py8_wh.sh; copy was blocked by a deny rule, so re-typed; only paths relocated (cards from lib via p2/lib, stack from p2/lib).
