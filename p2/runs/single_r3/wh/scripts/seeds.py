#!/usr/bin/env python3
"""SPEC_G0 §3.4 seed scheme for WH single_r3; asserts uniqueness. Usage: seeds.py <sample> [J]  -> prints seed"""
import sys, re, pathlib
P, R = 2, 6
reg = {}
for line in (pathlib.Path(__file__).resolve().parents[1] / "config/samples.yaml").read_text().splitlines():
    m = re.match(r"\s+(\w+):\s*\{idx:\s*(\d+)", line)
    if m: reg[m.group(1)] = int(m.group(2))
idx = list(reg.values())
assert len(idx) == len(set(idx)), "duplicate sample index"
assert all(0 < i < 100 for i in idx), "sample index out of range"
def seed(s, J=0):
    assert 0 <= J < 1000
    return 1_000_000 * P + 100_000 * R + 1000 * reg[s] + J
if __name__ == "__main__":
    print(seed(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0))
