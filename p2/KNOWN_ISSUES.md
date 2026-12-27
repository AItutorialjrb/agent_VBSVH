# Known issues

- `coup_run_v13.py` (frozen, tag p2-final-v2) counts the single QCD lost-lepton event twice in the
  coupling fits: WH background 1.856 instead of 1.735 events. The m_gg fits are not affected.
  `coup_run_v13_fixed.py` counts it once. The quoted lambda_WZ = -1 exclusions and kappa intervals
  do not change. Check: `p2/runs/multi_r1/wh/reports/lamfix/`.
