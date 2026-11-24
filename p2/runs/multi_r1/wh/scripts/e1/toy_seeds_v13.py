#!/usr/bin/env python3
"""F3 toy seed scheme (documented): seed = 8_000_000 + 100_000*ch + 1_000*kind + job ; ch: 0 WH, 1 ZH, 2 VH, 3 VH lambda_WZ = -1 coupling toys ; kind: 0 = q0 (s+b, mu = 1) ; 30 = q0 null (mu = 0) ; 1..5 = q_mu~ under s+b at the mu points 1..5 ; 11..15 = q_mu~ under b-only at the mu points 1..5 ; 20 = lambda=-1 toys ;
job < 1000.  Unique per (channel, mu point, hypothesis, job); asserted unique here and against the E1 production seeds (2.0-2.8 M) and the frozen toy seeds."""
import json
def seed(ch, kind, job): assert 0 <= ch < 10 and 0 <= kind < 100 and 0 <= job < 1000; return 8_000_000 + 100_000*ch + 1_000*kind + job
def check(seeds): assert len(set(seeds)) == len(seeds), "duplicate toy seed"; assert all(8_000_000 <= s < 9_000_000 for s in seeds); return True
