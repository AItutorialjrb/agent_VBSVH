# Verifier recheck E1 paper round 3 (haiku, read-only), 2026-11-23/24 — transcribed by orchestrator
Overall FAIL (sev2 only). All round-2 items CLOSED (2, 5, T4 caption, 12, 14, 16 derivation, registration); 17 partly. Traceability: non-structural untraced tokens NONE (strict format match, 866 pairs). Greps clean except "to be pinned".
F1 sev2 analysis commit unpinned (by design: orchestrator pins after commit).
F2 sev2 ZH toy Z0 +0.068 depends on tie convention (1e-6 width -> -0.44); headline should be labelled convention-dependent / indeterminate.
F3 sev2 porcelain of frozen run dirs shows only untracked entries; no tracked M/D; no deleted tracked files (integrity OK as to tracked content).
F4 sev3 coupling json time window 14:14-16:01, not 14:16-15:26. F5 sev3 SPEC E1-D16 UL text (fixed by orchestrator -> 0.1328). F6 sev3 T4 caption should say ZH Z0/mu95 columns are v14.
