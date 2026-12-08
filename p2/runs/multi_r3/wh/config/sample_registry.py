"""WH sample registry (SPEC 3.4): seed = 1e6*P + 1e5*R + idx, idx = 1000*sample_index + J.
P=2 (WH), R=3 (multi_r3). J: 0 = gridpack, 1.. = event-generation jobs, 900+ = interactive smoke/pilot."""
P, R = 2, 3
SAMPLES = {  # sample_index (<100) -> name
 1: "S_EW_WHjj", 2: "H_QCD_WHjj", 3: "I_WHjj", 4: "S_EW_WpHjj_nodecay", 5: "S_EW_WmHjj_nodecay",
 6: "H_QCD_WpHjj_nodecay", 7: "H_QCD_WmHjj_nodecay", 8: "S_EW_WHjj_offshell", 9: "B_Waajj_EW_pilot",
 10: "B_QCD_Waa_0j", 11: "H_ttH_1l", 12: "T_tta_1l", 13: "T_ttaa_1l", 14: "T_tWa_1l", 15: "H_tHq_1l",
 16: "F_Wjj_pilot", 17: "F_Waj_pilot", 18: "X_aajj_pilot", 19: "F_Zajj_ee_pilot", 20: "S_EW_WHjj_wdecay_check",
 21: "B_QCD_Waajj_pilot", 22: "H_tHW_1l", 23: "V_WZa_pilot",
}
def seed(sample_index, J, p=P, r=R):
    assert sample_index in SAMPLES and 0 <= J < 1000
    return 1_000_000*p + 100_000*r + 1000*sample_index + J
def all_seeds(jobs):
    """jobs: list of (sample_index, J). Asserts uniqueness before any submission."""
    s = [seed(i, j) for i, j in jobs]
    assert len(set(s)) == len(s), "duplicate seeds"
    assert all(2_300_000 <= x < 2_400_000 for x in s)
    return s
if __name__ == "__main__":
    assert len(SAMPLES) == len(set(SAMPLES.values()))
    print(seed(1, 0), seed(1, 1), seed(11, 900))
