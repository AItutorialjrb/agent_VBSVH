# VERIFY_REQUEST_E1_model
Date UTC 2026-11-24 04:20. Model v14 (E1-D18/19). Please reproduce: table_v14 class sums (work/sel/table_v14.npz), the WH stand-alone PL and workspace Z0/mu95 at 500 fb^-1, the D45 shares, one x0.3-x3 scan point, vh_ws_v4 zh_channel_inputs (fake rows x1/0.956, npl sample).

Old -> new: see E1_report.md sec. 2 (source keys: work/stat/vh_z0mu_*_v12.json -> *_v14.json, pl_*_v12.json -> *_v14.json, counting).

Verifier fixes folded in: E1-D21 (ZH NPL nominal/low from L3 v3: 4.477e-5 / 3.96e-6, workspaces vh_ws_v4 rebuilt, pre-D21 copies in vh_ws_v4/preD21 and work/stat/preD21, z0mu rerun), yields_v14 f_muon label, table_v14_meta / ZH_selection label cleanup (kappa 0.956 and fakecal text), scan method statement, 8e-5 b path difference.
