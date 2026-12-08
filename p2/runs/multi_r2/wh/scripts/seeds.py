#!/usr/bin/env python3
"""seed = 1e6*P + 1e5*R + 1000*sample_index + J (SPEC_G0 3.4); asserts uniqueness. Usage: seeds.py <sample> [J]"""
import json, sys, os
reg = json.load(open(os.path.join(os.path.dirname(__file__), "..", "config", "sample_registry.json")))
def seed(sample, J=0):
    assert 0 <= J < 1000
    idx = reg["samples"][sample]; assert 0 <= idx < 100
    return 1_000_000*reg["P"] + 100_000*reg["R"] + 1000*idx + J
def check_unique(Jmax=1000):
    s = [seed(k, J) for k in reg["samples"] for J in (0, Jmax-1)]
    assert len(set(s)) == len(s), "duplicate seeds"; assert len(set(reg["samples"].values())) == len(reg["samples"]), "duplicate sample index"
check_unique()
if __name__ == "__main__":
    print(seed(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0))
