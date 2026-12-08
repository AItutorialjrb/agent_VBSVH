#!/usr/bin/env python3
"""WF = B_PDG(W->e nu + mu nu) / B_MG5-LO(W->e nu + mu nu): analogue of ZF (=0.9783) of the frozen ZH study.
Inputs = sm-no_b_mass restriction (aEWM1, Gf, MZ, DECAY 24 = WW card width). B_MG5 in a ME decay chain = Gamma_partial(tree)/WW_card.
Optional argv[1..4]: sigma(decayed), err, sigma(undecayed), err (MG5 W+H 0j closure) -> printed pull vs analytic."""
import math, sys, json
aEWM1, Gf, MZ, WW = 132.507, 1.16639e-5, 91.188, 2.0476
alpha = 1/aEWM1
MW = math.sqrt(MZ**2/2 + math.sqrt(MZ**4/4 - math.pi*alpha*MZ**2/(math.sqrt(2)*Gf)))
sw2 = 1 - MW**2/MZ**2
G_lnu_a = alpha*MW/(12*sw2)                                  # alpha MW/(12 sin^2 thetaW)
G_lnu_b = Gf*MW**3/(6*math.sqrt(2)*math.pi)                   # Gf MW^3/(6 sqrt2 pi)  (agree at tree level only if MW,sw2 consistent)
B_MG_one = G_lnu_a/WW; B_MG = 2*B_MG_one
B_PDG = 0.1071 + 0.1063                                       # PDG 2024: B(e nu)=10.71%, B(mu nu)=10.63% (inputs, not measured here)
out = dict(MW=MW, sw2=sw2, Gamma_lnu_alphaform=G_lnu_a, Gamma_lnu_Gfform=G_lnu_b, WW_card=WW, B_MG5_per_flavour=B_MG_one,
           B_MG5_e_plus_mu=B_MG, B_PDG_e_plus_mu=B_PDG, WF=B_PDG/B_MG)
if len(sys.argv) == 5:
    sd, ed, su, eu = map(float, sys.argv[1:])
    r = sd/su; er = r*math.hypot(ed/sd, eu/su)
    out.update(ratio_MG5=r, ratio_err=er, pull_vs_analytic=(r-B_MG)/er)
print(json.dumps(out, indent=1))
