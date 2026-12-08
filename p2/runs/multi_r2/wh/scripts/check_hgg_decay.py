#!/usr/bin/env python3
"""Count last-copy H->gamma gamma in a DelphesPythia8 output (Particle branch) and print Pythia-vs-LHE sigma if given."""
import sys, uproot, numpy as np
t = uproot.open(sys.argv[1])["Delphes"]
pid = t["Particle.PID"].array(); d1 = t["Particle.D1"].array(); d2 = t["Particle.D2"].array()
tot = good = 0
for i in range(len(pid)):
    a = np.array(pid[i]); hs = np.where(a == 25)[0]
    last = [h for h in hs if a[d1[i][h]] != 25 and a[d2[i][h]] != 25]
    assert len(last) == 1, (i, len(last))
    h = last[0]; ds = sorted(int(a[j]) for j in range(d1[i][h], d2[i][h] + 1)); tot += 1; good += ds == [22, 22]
print("events", len(pid), "H last-copy", tot, "-> gamma gamma", good)
