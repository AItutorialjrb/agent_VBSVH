# Patches relative to p2/lib (read-only ZH export)
| # | file | rationale |
|---|---|---|
| 001 | scripts/mg5_smoke.sh (from lib/scripts/mg5_smoke.sh) | paths re-pointed to this run dir (cards/smoke, work/m5), setup sourced from p2/lib, diagram-count capture, scratch cleanup |
| 002 | scripts/run_py8_delphes.sh | common cmnd + slim card read from p2/lib instead of ZH root paths; no physics change |
| 003 | scripts/ledger.py (from lib final_analysis.py BRF/BRDEF/nmc_check) | W factors WF/WF_TAU/WF3/WF_HAD; nmc_check with 50k floor per handoff §1 (lib lacked floor); double-count guard extended |
