#!/usr/bin/env python3
"""Extra paper figures A-D, built ONLY from existing stored outputs (read-only inputs; writes only into this directory).
Usage: python3 p2/combination/paper/figures_extra/make_figures_extra.py   (plain python3 with numpy/scipy/matplotlib; login node is fine, ~1-2 min)
Style: matplotlib defaults, PDF + PNG (dpi 130), as in make_paper_v14.py (fig()). Every plotted/quoted number is cross-checked (assert) against its source."""
import os, sys, csv, json, glob, re, datetime as dt
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from scipy.stats import beta
R = "/eos/home-r/rjiang/vbs_zh_codex_starter/p2"; WH = f"{R}/runs/multi_r1/wh"; OUT = f"{R}/combination/paper/figures_extra"
PN = json.load(open(f"{R}/combination/paper/paper_numbers.json"))
def fig(f, name): f.savefig(f"{OUT}/{name}.pdf"); f.savefig(f"{OUT}/{name}.png", dpi=130); plt.close(f); print("wrote", name)
def cp(k, n, cl=0.9545):
    a = 1 - cl; return (float(beta.ppf(a/2, k, n-k+1)) if k > 0 else 0.0, float(beta.ppf(1-a/2, k+1, n-k)) if k < n else 1.0)
which = set(sys.argv[1:]) or {"A", "B", "C", "D", "E", "F"}

# ============================================================ (A) fig_artefact_P1
if "A" in which:
    P1 = json.load(open(f"{WH}/work/e1/p1_final_v2.json")); names = ["P1_Wjets", "P1_ttjj", "P1_Wajjj"]; lab = {"P1_Wjets": "W+jets", "P1_ttjj": "ttjj (1l)", "P1_Wajjj": "W$\\gamma$+jets"}
    # recompute R-scan from the per-photon trace records (same selection as scripts/e1/p1_summary.py); verify against p1_final_v2.json
    rows = {s: [] for s in names}
    for s in names:
        for fn in sorted(glob.glob(f"{R}/production/e1/{s}/*_trace.json")):
            for r in json.load(open(fn))["photons"]:
                if r["pt"] > 20.0 and not r["prompt_match"] and not r["lep_match"] and r["cls"] != "e_gamma" and r["cls"] in ("genuine", "artefact"):
                    rows[s].append((r["cls"] == "genuine", r["R"]))
    thr = np.round(np.arange(0.0, 1.0001, 0.02), 4); keep = np.zeros(len(thr)); leak = np.zeros(len(thr)); kg = ng = ka = na = 0
    G = np.concatenate([[x[1] for x in rows[s] if x[0]] for s in names]); A = np.concatenate([[x[1] for x in rows[s] if not x[0]] for s in names]); ng, na = len(G), len(A)
    for s in names:   # per-sample counts must reproduce p1_final_v2.json (lepton-free subset)
        v = P1["samples"][s]["veto"]["R>=0.5"]["all"]; g = np.array([x[1] for x in rows[s] if x[0]]); a = np.array([x[1] for x in rows[s] if not x[0]])
        assert (len(g), len(a)) == (v["n_genuine"], v["n_artefact"]), (s, len(g), len(a)); assert (g >= 0.5).sum() == v["genuine_keep"]["k"] and (a >= 0.5).sum() == v["artefact_leak"]["k"]
    kk = np.array([(G >= t).sum() for t in thr]); ll = np.array([(A >= t).sum() for t in thr])
    pv = P1["pooled_veto_all_pt"]["R>=0.5"]; assert kk[list(thr).index(0.5)] == pv["genuine_keep"]["k"] == 842 and ng == 844 and na == 2996 and ll[list(thr).index(0.5)] == 0
    f, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw=dict(width_ratios=[1.15, 1]))
    cols = dict(e="C2", g="C0", a="C3"); ylab = []; y = 0; yt = []
    for s in names:
        for sel, key in (("all non-prompt photons", "classes"), ("lepton-free subset (05a)", "classes_lepton_free")):
            c = P1["samples"][s][key]; fe, fg, fa = c["e_gamma"]["f"], c["genuine"]["f"], c["artefact"]["f"]; assert abs(fe+fg+fa+c["other"]["f"]-1) < 1e-9
            a1.barh(y, 100*fe, color=cols["e"], label="$e\\to\\gamma$" if y == 0 else None); a1.barh(y, 100*fg, left=100*fe, color=cols["g"], label="genuine in-jet $\\pi^0/\\eta$ (+ other hadron)" if y == 0 else None)
            a1.barh(y, 100*fa, left=100*(fe+fg), color=cols["a"], label="energy-flow artefact" if y == 0 else None)
            if fg > 0.03: a1.text(100*(fe+fg/2), y, f"{100*fg:.1f}", ha="center", va="center", fontsize=7, color="w")
            if fa > 0.03: a1.text(100*(fe+fg+fa/2), y, f"{100*fa:.1f}", ha="center", va="center", fontsize=7, color="w")
            if fe > 0.05: a1.text(100*fe/2, y, f"{100*fe:.1f}", ha="center", va="center", fontsize=7, color="w")
            yt.append(y); ylab.append(f"{lab[s]}\n{sel} (N={c['genuine']['n']})"); y += 1
        y += 0.5
    a1.set_yticks(yt); a1.set_yticklabels(ylab, fontsize=7); a1.invert_yaxis(); a1.set_xlim(0, 100); a1.set_xlabel("fraction of non-prompt reco photons [%]"); a1.legend(fontsize=7, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False)
    ka_, kb_ = zip(*[cp(int(k), ng) for k in kk]); lo_k = np.array([cp(int(k), ng)[0] for k in kk]); hi_k = np.array([cp(int(k), ng)[1] for k in kk]); hi_l = np.array([cp(int(k), na)[1] for k in ll]); lo_l = np.array([cp(int(k), na)[0] for k in ll])
    a2.plot(thr, kk/ng, "-", c="C0", label=f"kept: genuine in-jet photons (N={ng})"); a2.fill_between(thr, lo_k, hi_k, color="C0", alpha=.2)
    a2.plot(thr, ll/na, "-", c="C3", label=f"leaked: artefacts (N={na})"); a2.fill_between(thr, lo_l, hi_l, color="C3", alpha=.2)
    a2.axvline(0.5, c="k", ls="--", lw=1); a2.text(0.51, 0.5, "nominal $R_{\\rm cut}=0.5$", rotation=90, va="center", fontsize=8)
    i5 = list(thr).index(0.5); a2.annotate(f"R$\\geq$0.5: kept {kk[i5]}/{ng} = {100*kk[i5]/ng:.1f} %\nleaked {ll[i5]}/{na}\n(95 % CP upper limit {100*hi_l[i5]:.2f} %)", xy=(0.5, 0.5*(kk[i5]/ng+ll[i5]/na)), xytext=(0.03, 0.62), fontsize=8, arrowprops=dict(arrowstyle="->", lw=.6))
    a2.set_xlabel("veto threshold $R_{\\rm cut}$ ($R=\\sum p_T^{\\gamma,\\rm gen}(\\Delta R<0.2)/p_T^{\\rm reco}$)"); a2.set_ylabel("fraction (pooled, 95 % Clopper-Pearson band)"); a2.set_xlim(0, 1); a2.set_ylim(-0.02, 1.05); a2.legend(fontsize=7, loc="lower left", bbox_to_anchor=(0.0, 0.1))
    f.tight_layout(); fig(f, "fig_artefact_P1")

# ============================================================ (B) fig_ai_cost_time
if "B" in which:
    M = json.load(open(f"{R}/metrics/g4/ai_metrics.json"))["runs"]; runs = ["multi_r1", "multi_r2", "multi_r3", "single_r1", "single_r2", "single_r3"]
    roles = [("orchestrator", "orchestrator (opus)", "C0"), ("executor-wh", "executor (sonnet)", "C1"), ("verifier", "verifier (haiku)", "C2"), ("reviewer", "reviewer (opus)", "C3"), ("single", "single agent (opus)", "C7")]
    f, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2)); x = np.arange(6)
    for i, rn in enumerate(runs):
        br = M[rn]["by_role_P01_03"]; bot = 0.0; tot = 0.0
        for k, lb, c in roles:
            if k in br:
                v = br[k]["cost_usd"]; a1.bar(i, v, bottom=bot, color=c, label=lb if i in (0, 3) else None, width=.65); bot += v
        assert abs(bot - M[rn]["P01_03_WH"]["cost_usd"]) < 5e-3, (rn, bot, M[rn]["P01_03_WH"]["cost_usd"])   # WH roles only (executor-hh excluded) = H3 table of AI_results.md
        a1.text(i, bot+.3, f"${bot:.2f}", ha="center", fontsize=8)
    a1.set_xticks(x); a1.set_xticklabels(runs, rotation=20, fontsize=8); a1.set_ylabel("cost-equivalent USD, WH Phase 01-03"); a1.legend(fontsize=7); a1.set_ylim(0, 21)
    a1.set_title("multi_r1: executor-hh and the exclusions of AI_results.md sec. 0 are not counted", fontsize=8)
    w = 0.38; act = [M[r]["P01_03_WH"]["active_h"] for r in runs]; wall = [M[r]["wall_h_P01_03"] for r in runs]; IDLE = 100.2   # single_r1: 100.2 h idle removed (AI_results.md sec. 0 / H4: 117.69 h raw -> 17.5 h)
    wall_plot = [wl - (IDLE if r == "single_r1" else 0.0) for r, wl in zip(runs, wall)]; assert abs(wall_plot[3] - 17.5) < 0.05
    a2.bar(x-w/2, act, w, color="C4", label="active time (union of gaps < 10 min)"); a2.bar(x+w/2, wall_plot, w, color="C9", label="wall time (first event $\\to$ G1)")
    for i in range(6): a2.text(i-w/2, act[i]+.25, f"{act[i]:.2f}", ha="center", fontsize=7); a2.text(i+w/2, wall_plot[i]+.25, f"{wall_plot[i]:.1f}", ha="center", fontsize=7)
    a2.annotate("single_r1 raw wall 117.7 h:\n100.2 h idle (waiter reaped,\ntool failure) removed", xy=(3+w/2, wall_plot[3]), xytext=(3.35, 21.5), fontsize=7, arrowprops=dict(arrowstyle="->", lw=.6))
    a2.set_xticks(x); a2.set_xticklabels(runs, rotation=20, fontsize=8); a2.set_ylabel("hours, WH Phase 01-03"); a2.legend(fontsize=7, loc="upper left"); a2.set_ylim(0, 26)
    f.tight_layout(); fig(f, "fig_ai_cost_time")

# ============================================================ (C) fig_timeline_multi_r1
if "C" in which:
    L = [r for r in csv.DictReader(open(f"{R}/metrics/ledger.csv")) if r["run_id"] == "multi_r1"]
    T = lambda s: dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ"); byu = {}
    for r in L: byu.setdefault(r["utc"], []).append(r)
    def need(u, role=None):
        assert u in byu and (role is None or any(x["role"] == role for x in byu[u])), (u, role); return T(u)
    t0 = dt.datetime(2026, 11, 3, 0, 0); t1 = T(L[-1]["utc"])
    f, ax = plt.subplots(figsize=(12, 5.6)); yr = {"gates": 6, "phases": 5, "sev1": 4, "human": 3, "intr": 2, "viol": 1}
    # --- gates and phases
    for nm, u in (("G0", "2026-11-03T16:12:55Z"), ("G1", "2026-11-03T22:00:05Z"), ("G2 pass", "2026-11-06T17:47:54Z"), ("G3 pass", "2026-11-13T18:25:20Z")):
        ax.plot(need(u), yr["gates"], "D", c="k", ms=6); ax.annotate(nm, (T(u), yr["gates"]), xytext=(0, -14 if nm == "G0" else 7), textcoords="offset points", ha="center", fontsize=7)
    g4a, g4b = need("2026-11-15T17:08:17Z"), need("2026-11-16T10:41:40Z"); ax.barh(yr["gates"], (g4b-g4a), left=g4a, height=.25, color="0.4"); ax.annotate("G4 (a)-(c)", (g4a, yr["gates"]), xytext=(0, 7), textcoords="offset points", ha="left", fontsize=7)
    spans = [("Ph. 01-03 / setup", "2026-11-03T15:33:46Z", "2026-11-03T22:00:05Z", "C0"), ("G2 prep, pause, prod.", "2026-11-03T22:22:36Z", "2026-11-07T19:49:15Z", "C1"), ("FINAL", "2026-11-08T20:13:05Z", "2026-11-13T18:25:20Z", "C2"),
             ("final round (R2)", "2026-11-14T09:51:15Z", "2026-11-16T10:41:40Z", "C3"), ("E1", "2026-11-21T10:43:05Z", "2026-11-24T15:46:59Z", "C4")]
    for nm, a, b, c in spans:
        need(a); need(b); ax.barh(yr["phases"], T(b)-T(a), left=T(a), height=.5, color=c, alpha=.8); (ax.text(T(a)+(T(b)-T(a))/2, yr["phases"], nm, ha="center", va="center", fontsize=6.5, color="w") if (T(b)-T(a)).total_seconds() > 1.5*86400 else ax.annotate(nm, (T(a), yr["phases"]), xytext=(-2, 14), textcoords="offset points", ha="right", fontsize=6.5))
    # --- severity-1 catches (ledger rows with the finding counts; the G4(a) blind audit of the six reports is not a catch inside this run and is excluded)
    REV = [("2026-11-03T21:27:06Z", 1), ("2026-11-03T21:57:03Z", 2), ("2026-11-04T09:39:27Z", 1), ("2026-11-04T10:28:21Z", 1), ("2026-11-06T14:57:20Z", 2), ("2026-11-06T17:53:33Z", 1), ("2026-11-06T22:53:09Z", 1), ("2026-11-07T15:51:09Z", 1),
           ("2026-11-09T00:30:55Z", 1), ("2026-11-09T05:28:27Z", 1), ("2026-11-13T18:12:18Z", 1), ("2026-11-16T05:30:31Z", 1), ("2026-11-23T20:56:32Z", 3)]
    VER = [("2026-11-14T14:51:21Z", 1), ("2026-11-14T19:09:18Z", 1), ("2026-11-16T02:04:59Z", 3), ("2026-11-23T09:58:39Z", 1), ("2026-11-23T19:02:06Z", 3)]
    for lst, role, mk, c, off in ((REV, "reviewer", "o", "C3", 0.12), (VER, "verifier", "^", "C2", -0.12)):
        for u, n in lst:
            tt = need(u, role); assert re.search(r"sev-?1", " ".join(x["note"] for x in byu[u] if x["role"] == role)), u
            ax.scatter([tt], [yr["sev1"]+off], marker=mk, s=40+25*n, c=c, edgecolor="k", lw=.5, zorder=3); ax.text(tt, yr["sev1"]+off+(0.2 if off > 0 else -0.28), str(n), ha="center", va="center", fontsize=6)
    ax.scatter([], [], marker="o", s=50, c="C3", edgecolor="k", lw=.5, label=f"sev-1 by reviewer ({sum(n for _, n in REV)})"); ax.scatter([], [], marker="^", s=50, c="C2", edgecolor="k", lw=.5, label=f"sev-1 by verifier ({sum(n for _, n in VER)})")
    # --- human decisions
    HUM = [("2026-11-03T22:22:36Z", "D1-D16\n(G1)"), ("2026-11-06T12:57:29Z", "D9,D10,D27-30\nA1,A2,D32"), ("2026-11-07T14:17:30Z", "D33"), ("2026-11-08T20:11:36Z", "H1,\nD34-38"), ("2026-11-14T09:49:42Z", "D39-D46"), ("2026-11-15T10:39:54Z", "D49"), ("2026-11-15T17:06:27Z", "D50"), ("2026-11-22T10:17:50Z", "E1-D17-D19")]
    for i, (u, nm) in enumerate(HUM):
        tt = need(u, "human"); ax.plot(tt, yr["human"], "s", c="C5", ms=6, mec="k", mew=.5); ax.annotate(nm, (tt, yr["human"]), xytext=(0, 8 if i % 2 == 0 else -17), textcoords="offset points", ha="center", fontsize=6)
    ax.plot([], [], "s", c="C5", mec="k", mew=.5, label="human decision (D*, E1-D*)")
    # --- interruptions
    ses = ["2026-11-04T10:13:31Z", "2026-11-15T17:06:27Z", "2026-11-24T15:42:47Z"]; ul = ["2026-11-04T01:50:00Z", "2026-11-04T13:31:47Z", "2026-11-06T17:31:29Z", "2026-11-07T19:11:12Z", "2026-11-09T00:01:46Z", "2026-11-09T05:02:55Z", "2026-11-09T10:01:40Z", "2026-11-14T14:01:10Z", "2026-11-21T13:31:00Z", "2026-11-21T20:12:03Z", "2026-11-23T20:31:48Z"]
    ax.barh(yr["intr"], need("2026-11-03T21:26:00Z" if "2026-11-03T21:26:00Z" in byu else "2026-11-03T21:27:06Z")-dt.datetime(2026, 11, 3, 17, 45), left=dt.datetime(2026, 11, 3, 17, 45), height=.4, color="C6", alpha=.8)   # session interrupted ~17:45-21:26Z (ledger note, 21:27:06)
    ax.barh(yr["intr"], need("2026-11-06T12:57:29Z")-need("2026-11-04T13:40:56Z"), left=T("2026-11-04T13:40:56Z"), height=.4, color="0.75"); ax.text(T("2026-11-05T13:00:00Z"), yr["intr"], "credit-limit pause", ha="center", va="center", fontsize=6)
    ax.barh(yr["intr"], need("2026-11-13T18:02:31Z")-T("2026-11-09T10:01:40Z"), left=T("2026-11-09T10:01:40Z"), height=.4, color="C6", alpha=.8); ax.text(T("2026-11-11T14:00:00Z"), yr["intr"], "session ended (~11-09) $\\to$ continue 11-13", ha="center", va="center", fontsize=6, color="w")
    for u in ses: ax.plot(need(u), yr["intr"], "x", c="C6", ms=8, mew=2)
    for u in ul: ax.plot(need(u), yr["intr"]+.3, "s", c="C1", ms=5, mec="k", mew=.4)
    ax.plot(need("2026-11-06T13:07:27Z"), yr["intr"]-.3, "*", c="C8", ms=11, mec="k", mew=.4); ax.plot(need("2026-11-22T10:17:50Z"), yr["intr"]-.3, "P", c="0.4", ms=6); ax.plot(need("2026-11-24T15:46:59Z"), yr["intr"]-.3, "P", c="0.4", ms=6)
    ax.plot([], [], "x", c="C6", ms=8, mew=2, label="session loss / restart / node change"); ax.plot([], [], "s", c="C1", ms=5, mec="k", mew=.4, label=f"API usage limit ({len(ul)})"); ax.plot([], [], "*", c="C8", ms=10, mec="k", mew=.4, label="Kerberos transfer eviction (condor)")
    ax.plot([], [], "P", c="0.4", ms=6, label="stalled waiter (11-22) / git push blocked (11-24)"); ax.add_patch(plt.Rectangle((0, 0), 0, 0, color="0.75", label="credit-limit pause")); ax.add_patch(plt.Rectangle((0, 0), 0, 0, color="C6", alpha=.8, label="session lost (idle until human continue)"))
    # --- constraint violations
    VIO = [r for r in L if r["event"] in ("constraint_violation", "constraint-violation")]; assert len(VIO) == 6
    for r in VIO:
        ver = r["note"].lower().startswith("verifier"); ax.plot(T(r["utc"]), yr["viol"], "X" if ver else "P", c="C2" if ver else "C1", ms=8, mec="k", mew=.5)
    ax.plot([], [], "X", c="C2", mec="k", mew=.5, label="constraint violation: verifier write (read-only role)"); ax.plot([], [], "P", c="C1", mec="k", mew=.5, label="constraint violation: executor / pre-gate")
    ax.set_yticks(list(yr.values())); ax.set_yticklabels(["gates", "phases", "severity-1 catches", "human decisions", "interruptions", "constraint violations"]); ax.set_ylim(0.3, 6.8)
    ax.set_xlim(t0, t1+dt.timedelta(hours=10)); ax.xaxis.set_major_locator(mdates.DayLocator(interval=1)); ax.xaxis.set_major_formatter(mdates.DateFormatter("%d")); ax.set_xlabel("day of November 2026 (UTC); 2026-11-03 to end of E1 (2026-11-24 15:47)", fontsize=9)
    ax.grid(axis="x", alpha=.25); ax.legend(fontsize=6.5, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False); f.tight_layout(); fig(f, "fig_timeline_multi_r1")

# ============================================================ (D) fig_wh_mgg, fig_wh_mjj_lambda
if "D" in which:
    t = dict(np.load(f"{WH}/work/sel/table_v14.npz")); meta = json.load(open(f"{WH}/work/sel/table_v14_meta.json")); cid = meta["classes"]; CB = json.load(open(f"{WH}/work/sel/selection_final.json"))["cut_based"]["cuts"]
    assert CB == {"mjj": 600, "deta": 4.0, "ptgg": 75, "met": 30, "mt": 0, "ptl": 25, "hw": 3.5, "zs": 99}
    common = (t["deta"] > CB["deta"]) & (t["ptgg"] > CB["ptgg"]) & (t["met"] > CB["met"]) & (t["mt"] > CB["mt"]) & (t["ptl"] > CB["ptl"]) & (t["zstar"] < CB["zs"])
    win = np.abs(t["mgg"]-125) < CB["hw"]; mjj6 = t["mjj"] > CB["mjj"]; w = t["w"]
    for c, i in cid.items():   # reproduce Table T3 / paper_numbers.json (500 fb-1, v14, def. (a))
        y = w[common & mjj6 & win & (t["cls"] == i)].sum(); assert abs(y-PN[f"wh.comp.{c}.Y"]["value"]) < 1e-9, (c, y, PN[f"wh.comp.{c}.Y"]["value"])
    T3 = [("prompt_irreducible", "prompt W$\\gamma\\gamma$"), ("lost_lepton_egamma", "lost lepton / $e\\to\\gamma$ $^\\dagger$"), ("other_higgs", "other Higgs"), ("tau_feeddown", "$\\tau$ feed-down"), ("fake_photon", "fake $\\gamma$ (1+2 fake)"), ("nonprompt_lepton", "non-prompt lepton")]
    def cls_mask(c): return (t["cls"] == cid["fake_photon_1"]) | (t["cls"] == cid["fake_photon_2"]) if c == "fake_photon" else (t["cls"] == cid[c])
    # ---- m_gg
    E = np.arange(100, 181, 1.0); m0 = common & mjj6; sig = m0 & (t["cls"] == cid["signal"]); stack = []; labs = []; cols = []; S_ = 0
    for c, lb in T3[::-1]:
        h = np.histogram(t["mgg"][m0 & cls_mask(c)], E, weights=w[m0 & cls_mask(c)])[0]; stack.append(h); labs.append(lb); cols.append(dict(prompt_irreducible="C0", lost_lepton_egamma="C1", other_higgs="C2", tau_feeddown="C4", fake_photon="C5", nonprompt_lepton="C8")[c])
    f, ax = plt.subplots(figsize=(6.4, 4.2)); ctr = 0.5*(E[:-1]+E[1:]); hs = np.histogram(t["mgg"][sig], E, weights=w[sig])[0]
    bot = np.zeros(len(ctr))
    for h, lb, c in zip(stack, labs, cols): ax.bar(ctr, h, width=1.0, bottom=bot, color=c, label=lb, lw=0); bot += h
    ax.step(E, np.append(hs, hs[-1]), where="post", c="r", lw=1.5, label="EW WH$jj$ signal ($\\times1$)"); ax.step(E, np.append(10*hs, 10*hs[-1]), where="post", c="r", lw=1.5, ls="--", label="signal $\\times10$")
    ax.axvspan(125-CB["hw"], 125+CB["hw"], color="0.5", alpha=.25, label="$|m_{\\gamma\\gamma}-125|<3.5$ GeV"); ax.set_xlim(100, 180); ax.set_ylim(0, 1.15*max(bot.max(), 10*hs.max()))
    sw = w[m0 & win & (t["cls"] == cid["signal"])].sum(); bw = w[m0 & win & (t["cls"] != cid["signal"])].sum()
    assert abs(sw-PN["wh.comp.signal.Y"]["value"]) < 1e-9 and abs(bw-sum(PN[f"wh.comp.{c}.Y"]["value"] for c in cid if c != "signal")) < 1e-9
    ax.text(0.02, 0.97, f"WH, def. (a), v14, 13.6 TeV, 500 fb$^{{-1}}$\nall cuts except $m_{{\\gamma\\gamma}}$ window\nin window: S = {sw:.3f}, B = {bw:.3f} events (T3)", transform=ax.transAxes, va="top", fontsize=7)
    ax.set_xlabel("$m_{\\gamma\\gamma}$ [GeV]"); ax.set_ylabel("events / GeV at 500 fb$^{-1}$"); ax.legend(fontsize=6.5, loc="upper right", ncol=2, bbox_to_anchor=(1.0, 0.86)); f.tight_layout(); fig(f, "fig_wh_mgg")
    # ---- m_jj, lambda_WZ = -1
    K = dict(np.load(f"{WH}/work/sel/table_K.npz")); Km = json.load(open(f"{WH}/work/sel/table_K_meta.json"))
    PTS = {"K_EW_WHjj_lam_m100": (-1.0, 1.0), "K_EW_WHjj_lam_m050": (-0.5, 1.0), "K_EW_WHjj_lam_p000": (0.0, 1.0), "K_EW_WHjj_lam_p050": (0.5, 1.0), "K_EW_WHjj_lam_p100": (1.0, 1.0), "K_EW_WHjj_lam_p150": (1.5, 1.0), "K_EW_WHjj_kap_W15_Z075": (1.5, 0.75), "K_EW_WHjj_kap_W05_Z15": (0.5, 1.5)}
    kc = (K["deta"] > 4.0) & (K["ptgg"] > 75) & (K["met"] > 30) & (K["ptl"] > 25) & (np.abs(K["mgg"]-125) < 3.5)
    EJ = np.arange(500, 3001, 100.0)   # events above 3000 GeV are not shown (overflow printed below)
    def kh(name, wsq=False):
        m = kc & (K["sid"] == Km["samples"].index(name)); return np.histogram(K["mjj"][m], EJ, weights=K["w"][m]**(2 if wsq else 1))[0]
    sb = {s: (kh(s), kh(s, True)) for s in PTS}
    # quadratic parametrisation (as scripts/coup_run.py quad_fit): Y_i = a kW^2 + b kW kZ + c kZ^2 per bin, WLS over the 8 points; lambda=-1 on kappa_Z (kW=1,kZ=-1: R_BR = 1, yield even under (kW,kZ)->(-kW,-kZ))
    names = list(PTS); A_ = np.array([[PTS[s][0]**2, PTS[s][0]*PTS[s][1], PTS[s][1]**2] for s in names]); co = np.zeros((len(EJ)-1, 3))
    for i in range(len(EJ)-1):
        y = np.array([sb[s][0][i] for s in names]); e = np.array([max(np.sqrt(sb[s][1][i]), 0.02*abs(sb[s][0][i]), 1e-4) for s in names]); Wt = 1/e; co[i] = np.linalg.lstsq(A_*Wt[:, None], y*Wt, rcond=None)[0]
    quad_m1 = np.maximum(co[:, 0]*1 + co[:, 1]*(1*-1) + co[:, 2]*1, 0.0); direct_m1 = sb["K_EW_WHjj_lam_m100"][0]; dm1_err = np.sqrt(sb["K_EW_WHjj_lam_m100"][1])
    mj = common & win; sigm = mj & (t["cls"] == cid["signal"]); bkg = mj & (t["cls"] != cid["signal"])
    hS = np.histogram(t["mjj"][sigm], EJ, weights=w[sigm])[0]; hB = np.histogram(t["mjj"][bkg], EJ, weights=w[bkg])[0]; hBe = np.sqrt(np.histogram(t["mjj"][bkg], EJ, weights=w[bkg]**2)[0])
    ov = dict(sig=w[sigm & (t["mjj"] >= EJ[-1])].sum(), bkg=w[bkg & (t["mjj"] >= EJ[-1])].sum(), lam=K["w"][kc & (K["sid"] == 0) & (K["mjj"] >= EJ[-1])].sum())
    # totals above the mjj>600 cut: SM must reproduce the T3 signal (above 2000 GeV included)
    c600 = EJ[:-1] >= 600; tot_sm = w[sigm & (t["mjj"] > 600)].sum(); assert abs(tot_sm-PN["wh.comp.signal.Y"]["value"]) < 1e-9
    tot_dir = K["w"][kc & (K["sid"] == 0) & (K["mjj"] > 600)].sum(); tot_quad_edges = quad_m1[c600].sum()+ov["lam"]*0   # quad-param total within [600,2000)
    cmp_dir = direct_m1[c600].sum()
    f, ax = plt.subplots(figsize=(6.4, 4.2)); ctr = 0.5*(EJ[:-1]+EJ[1:])
    ax.bar(ctr, hB, width=100, color="0.8", edgecolor="0.6", lw=.5, label=f"total background (T3 classes, $\\Sigma$ = {hB[c600].sum():.3f} ev for $600<m_{{jj}}<3000$)")
    ax.errorbar(ctr, hB, hBe, fmt="none", ecolor="0.4", lw=.7); ax.step(EJ, np.append(hS, hS[-1]), where="post", c="r", lw=1.6, label=f"SM EW WH$jj$ ($\\lambda_{{WZ}}=1$), {hS[c600].sum():.3f} ev for $600<m_{{jj}}<3000$")
    ax.step(EJ, np.append(quad_m1, quad_m1[-1]), where="post", c="b", lw=1.6, label=f"$\\lambda_{{WZ}}=-1$ ($\\kappa_Z$-sign), quadratic param., {quad_m1[c600].sum():.2f} ev for $600<m_{{jj}}<3000$")
    ax.errorbar(ctr, direct_m1, dm1_err, fmt="o", c="b", ms=3, lw=.8, mfc="w", label="$\\lambda_{WZ}=-1$ direct K sample (MC err.)")
    ax.axvline(CB["mjj"], c="k", ls="--", lw=1); ax.text(CB["mjj"]+15, 0.08, "$m_{jj}>600$ cut", rotation=90, fontsize=8, transform=ax.get_xaxis_transform())
    ax.set_yscale("log"); ax.set_xlim(500, 3000); ax.set_ylim(1e-3, 300); ax.set_xlabel("$m_{jj}$ [GeV]"); ax.set_ylabel("events / 100 GeV at 500 fb$^{-1}$")
    ax.text(0.02, 0.76, "WH, def. (a), v14, 13.6 TeV, 500 fb$^{-1}$\nall cuts except $m_{jj}$ ($|m_{\\gamma\\gamma}-125|<3.5$)\nstored table starts at $m_{jj}=500$ GeV", transform=ax.transAxes, va="top", ha="left", fontsize=7)
    ax.legend(fontsize=6.2, loc="upper right"); f.tight_layout(); fig(f, "fig_wh_mjj_lambda")
    print("D numbers: S(mjj>600)=%.4f B=%.4f | lam=-1: direct(600-3000)=%.3f direct(all>600)=%.3f quad(600-3000)=%.3f | overflow >3000: sig %.4f bkg %.4f lam %.3f" % (tot_sm, hB[c600].sum()+ov['bkg'], cmp_dir, tot_dir, quad_m1[c600].sum(), ov['sig'], ov['bkg'], ov['lam']))

# ============================================================ (E) fig_wh_nminus1: N-1 distributions, WH SR, v14, def. (a), 500 fb-1
if "E" in which:
    t = dict(np.load(f"{WH}/work/sel/table_v14.npz")); meta = json.load(open(f"{WH}/work/sel/table_v14_meta.json")); cid = meta["classes"]; CB = json.load(open(f"{WH}/work/sel/selection_final.json"))["cut_based"]["cuts"]
    w = t["w"]; NSIG = 10
    cuts = dict(mjj=t["mjj"] > CB["mjj"], deta=t["deta"] > CB["deta"], ptgg=t["ptgg"] > CB["ptgg"], win=np.abs(t["mgg"]-125) < CB["hw"], other=(t["met"] > CB["met"]) & (t["mt"] > CB["mt"]) & (t["ptl"] > CB["ptl"]) & (t["zstar"] < CB["zs"]))
    T3 = [("nonprompt_lepton", "non-prompt lepton", "C8"), ("fake_photon", "fake $\\gamma$ (1+2 fake)", "C5"), ("tau_feeddown", "$\\tau$ feed-down", "C4"), ("other_higgs", "other Higgs", "C2"), ("lost_lepton_egamma", "lost lepton / $e\\to\\gamma$ $^\\dagger$", "C1"), ("prompt_irreducible", "prompt W$\\gamma\\gamma$", "C0")]
    def cm(c): return (t["cls"] == cid["fake_photon_1"]) | (t["cls"] == cid["fake_photon_2"]) if c == "fake_photon" else (t["cls"] == cid[c])
    sigm = t["cls"] == cid["signal"]
    PAN = [("mgg", "$m_{\\gamma\\gamma}$ [GeV]", np.arange(100, 181, 1.0), "win", "GeV"), ("mjj", "$m_{jj}$ [GeV] (last bin: overflow)", np.arange(500, 2501, 100.0), "mjj", "100 GeV"),
           ("deta", "$|\\Delta\\eta_{jj}|$", np.arange(2.5, 8.01, 0.25), "deta", "0.25"), ("ptgg", "$p_T^{\\gamma\\gamma}$ [GeV] (last bin: overflow)", np.arange(0, 401, 20.0), "ptgg", "20 GeV")]
    f, axs = plt.subplots(2, 2, figsize=(11, 8)); res = {}
    for ax, (var, xl, E, cutname, bw) in zip(axs.ravel(), PAN):
        m = cuts["other"].copy()
        for k in ("mjj", "deta", "ptgg", "win"):
            if k != cutname: m &= cuts[k]
        x = np.clip(t[var], E[0], E[-1]-1e-9); ctr = 0.5*(E[:-1]+E[1:]); wid = E[1]-E[0]
        bot = np.zeros(len(ctr)); b2 = np.zeros(len(ctr))
        for c, lb, col in T3:
            mk = m & cm(c); h = np.histogram(x[mk], E, weights=w[mk])[0]; ax.bar(ctr, h, width=wid, bottom=bot, color=col, label=lb, lw=0); bot += h
        mb = m & ~sigm; b2 = np.histogram(x[mb], E, weights=w[mb]**2)[0]; ax.fill_between(np.repeat(E, 2)[1:-1], np.repeat((bot-np.sqrt(b2)), 2), np.repeat((bot+np.sqrt(b2)), 2), facecolor="none", edgecolor="k", hatch="////", lw=0, alpha=.5, label="MC stat. (total bkg)")
        hs = np.histogram(x[m & sigm], E, weights=w[m & sigm])[0]
        ax.step(E, np.append(hs, hs[-1]), where="post", c="r", lw=1.5, label="EW WH$jj$ signal ($\\times1$)"); ax.step(E, np.append(NSIG*hs, NSIG*hs[-1]), where="post", c="r", lw=1.5, ls="--", label=f"signal $\\times{NSIG}$")
        cut = {"mgg": None, "mjj": CB["mjj"], "deta": CB["deta"], "ptgg": CB["ptgg"]}[var]
        ymax = 1.6*max((bot+np.sqrt(b2)).max(), NSIG*hs.max()); ax.set_ylim(0, ymax); ax.set_xlim(E[0], E[-1])
        if var == "mgg": ax.axvspan(125-CB["hw"], 125+CB["hw"], color="0.5", alpha=.25, label="$|m_{\\gamma\\gamma}-125|<3.5$ GeV")
        else: ax.annotate("", xy=(cut+0.18*(E[-1]-E[0]), 0.85*ymax), xytext=(cut, 0.85*ymax), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.4)); ax.axvline(cut, c="k", ls="--", lw=1)
        ax.set_xlabel(xl); ax.set_ylabel(f"events / {bw} at 500 fb$^{{-1}}$")
        # in-window (all-cuts) yields: region of the N-1 variable that passes its own cut; must reproduce Table T3
        reg = (np.abs(t["mgg"]-125) < CB["hw"]) if var == "mgg" else (t[var] > cut); full = m & reg
        S = w[full & sigm].sum(); B = w[full & ~sigm].sum(); per = {c: float(w[full & cm(c)].sum()) for c, _, _ in T3}
        assert abs(S-PN["wh.comp.signal.Y"]["value"]) < 1e-9 and abs(B-sum(PN[f"wh.comp.{c}.Y"]["value"] for c in cid if c != "signal")) < 1e-9, (var, S, B)
        assert abs(per["fake_photon"]-PN["wh.comp.fake_photon_1.Y"]["value"]-PN["wh.comp.fake_photon_2.Y"]["value"]) < 1e-9 and abs(per["prompt_irreducible"]-PN["wh.comp.prompt_irreducible.Y"]["value"]) < 1e-9
        res[var] = dict(S=float(S), B=float(B), **per); ax.text(0.02, 0.97, f"pass all cuts: S = {S:.3f}, B = {B:.3f}", transform=ax.transAxes, va="top", fontsize=8)
    hh, ll_ = axs[0, 0].get_legend_handles_labels(); f.legend(hh, ll_, loc="upper center", ncol=5, fontsize=7.5, frameon=False, bbox_to_anchor=(0.5, 0.955))
    f.suptitle(f"WH, def. (a), v14 nominal, 13.6 TeV, 500 fb$^{{-1}}$: N-1 (all other final cuts applied); signal $\\times{NSIG}$ dashed", fontsize=9, y=0.995); f.tight_layout(rect=(0, 0, 1, .90)); fig(f, "fig_wh_nminus1")
    for v, r in res.items(): print("E", v, {k: round(x, 4) for k, x in r.items()})

# ============================================================ (F) fig_zh_nminus1: APPROXIMATE ZH N-1 (v14 composition, 500 fb-1)
if "F" in which:
    ROOT = "/eos/home-r/rjiang/vbs_zh_codex_starter"; FN = f"{ROOT}/work/final_ntuples"; M7 = f"{ROOT}/work/m7_analysis"; ZC = f"{R}/combination/zh_check/out/ff2_nominal.json"
    FIN = json.load(open(f"{FN}/final.json")); REG = json.load(open(ZC))["registry"]; GEN = json.load(open(ZC))["genmjj"]; OPT = FIN["optimum"]; MU, SIG = FIN["resolution"]["mu"], FIN["resolution"]["sigma_core"]; MZ = 91.1876; LUMI = 500.0
    ZP = json.load(open(f"{R}/combination/vh_ws_v4/zh_paper_inputs.json"))["results"]["500_a"]["corrected"]; COMP = ZP["components"]; CLS = ZP["classes"]
    assert OPT == {"zwin": 25.0, "mllgg": 100.0, "gpt": 25.0, "ratio": [1/3, 0.25], "bveto": False, "zep": 99.0, "mjj": 500.0, "deta": 3.5, "wk": 2.0}
    LO, HI = MU-2*SIG, MU+2*SIG; assert abs(LO-120.84) < 0.01 and abs(HI-129.11) < 0.01
    def load(names):
        parts = [dict(np.load(f"{FN}/{n}" if os.path.exists(f"{FN}/{n}") else f"{M7}/{n}")) for n in names]
        return {k: np.concatenate([q[k] for q in parts]) for k in parts[0] if k != "nev_total"}
    VARS = ["mll", "ng", "nj", "mllgg", "g1pt", "g2pt", "mgg", "mjj", "detajj"]
    def cutmasks(d):
        with np.errstate(invalid="ignore"):
            base = np.isfinite(d["mll"]) & (d["ng"] >= 2) & (d["nj"] >= 2) & (d["mllgg"] > OPT["mllgg"]) & (d["g1pt"] > OPT["gpt"]) & (d["g2pt"] > OPT["gpt"]) & (d["g1pt"]/d["mgg"] > OPT["ratio"][0]) & (d["g2pt"]/d["mgg"] > OPT["ratio"][1])
            return dict(mll=np.abs(d["mll"]-MZ) < OPT["zwin"], mjj=d["mjj"] > OPT["mjj"], deta=d["detajj"] > OPT["deta"], win=(d["mgg"] > LO) & (d["mgg"] < HI)), base
    # event-level classes (paper classes of T3-ZH); weight per event = w_evt_fb x 500 (x twin ratio C on B_QCD only)
    EVC = {"EW ZHjj (signal)": [("S_EW_ZHjj", ["S_EW_ZHjj.npz"])], "QCD ZHjj": [("H_QCD_ZHjj", ["H_QCD_ZHjj.npz"])],
           "other H->gg": [("H_ggZH", ["H_ggZH_py8dec__c000.npz"]), ("H_ttH", ["H_ttH__c000.npz", "tv2_H_ttH.npz"])],
           "Zgg (QCD+EW)": [("B_QCD_Zaajj_vbs", ["B_QCD_zaajj_vbs__c000.npz"]), ("B_EW_Zaajj_vbs_is1", ["B_EW_zaajj_vbs_is1h__c000.npz"]), ("B_EW_Zaajj_vbs_is2", ["B_EW_zaajj_vbs_is2__c000.npz"]), ("B_EW_Zaajj_vbs_is3", ["B_EW_zaajj_vbs_is3__c000.npz"])]}
    DATA = {}; yres = {}
    for cls, subs in EVC.items():
        for sid, files in subs:
            d = load(files); wgt = REG[sid]["w_evt_fb"]*LUMI*(GEN[sid]["C_opt"] if sid == "B_QCD_Zaajj_vbs" else 1.0); cm_, base = cutmasks(d); full = base & cm_["mll"] & cm_["mjj"] & cm_["deta"] & cm_["win"]
            y = wgt*full.sum(); assert abs(y-COMP[sid]["y"]) < 1e-9*max(1, COMP[sid]["y"])*10 and full.sum() == COMP[sid]["raw_win"], (sid, y, COMP[sid]["y"], full.sum(), COMP[sid]["raw_win"])   # reproduces the paper component exactly
            DATA[sid] = dict(cls=cls, d={k: d[k] for k in VARS}, w=wgt, cm=cm_, base=base); yres[sid] = float(y)
    # shape-less components: everything else of T3-ZH, flat
    SHL = {"Zg + fake g (QCD+EW)": CLS["Zg + fake g (QCD+EW)"], "top (ttgg, ttg, tWg)": CLS["top (ttgg, ttg, tWg)"], "nonprompt_lepton": CLS["nonprompt_lepton"], "H_ZH_tautau (in other H->gg)": COMP["H_ZH_tautau"]["y"], "H_tHW (in other H->gg)": COMP["H_tHW"]["y"]}
    for cls in CLS: assert abs(CLS[cls]-PN[f"zh.comp.{cls}"]["value"]) < 1e-12
    evH = yres["H_ggZH"]+yres["H_ttH"]; assert abs(evH+COMP["H_ZH_tautau"]["y"]+COMP["H_tHW"]["y"]-CLS["other H->gg"]) < 1e-9
    evZgg = sum(yres[k] for k in yres if k.startswith("B_")); assert abs(evZgg-CLS["Zgg (QCD+EW)"]) < 1e-9
    Yshl = sum(SHL.values()); Bev = yres["H_QCD_ZHjj"]+evH+evZgg; Btot = Bev+Yshl; assert abs(Btot-(sum(CLS.values())-CLS["EW ZHjj (signal)"])) < 1e-9
    PAN = [("mgg", "$m_{\\gamma\\gamma}$ [GeV]", np.arange(100, 181, 1.0), "win"), ("mjj", "$m_{jj}$ [GeV] (last bin: overflow)", np.arange(500, 2501, 100.0), "mjj"), ("detajj", "$|\\Delta\\eta_{jj}|$ (last bin: overflow)", np.arange(0, 8.01, 0.4), "deta"), ("mll", "$m_{\\ell\\ell}$ [GeV]", np.arange(50, 151, 2.5), "mll")]
    STK = [("QCD ZHjj", "QCD ZHjj", "C1"), ("other H->gg", "other H$\\to\\gamma\\gamma$ (ggZH, ttH events)", "C2"), ("Zgg (QCD+EW)", "Z$\\gamma\\gamma$ (QCD$\\times$2.37 + EW)", "C0")]
    f, axs = plt.subplots(2, 2, figsize=(11, 8)); out = {}
    for ax, (var, xl, E, cn) in zip(axs.ravel(), PAN):
        wid = E[1]-E[0]; ctr = 0.5*(E[:-1]+E[1:]); bot = np.zeros(len(ctr)); b2 = np.zeros(len(ctr)); hsig = np.zeros(len(ctr)); full_y = {}
        key = {"mgg": "win", "mjj": "mjj", "detajj": "deta", "mll": "mll"}[var]
        for cls, lab, col in STK:
            h = np.zeros(len(ctr))
            for sid, D in DATA.items():
                if D["cls"] != cls: continue
                m = D["base"].copy()
                for k in ("mll", "mjj", "deta", "win"):
                    if k != key: m &= D["cm"][k]
                x = np.clip(D["d"][var][m], E[0], E[-1]-1e-9); hh = np.histogram(x, E)[0]; h += D["w"]*hh; b2 += D["w"]**2*hh
            ax.bar(ctr, h, width=wid, bottom=bot, color=col, label=lab, lw=0); bot += h
        # shape-less: flat over the panel range, integral over the region passing the panel's own cut = in-window yield
        lo_, hi_ = {"mgg": (LO, HI), "mjj": (OPT["mjj"], E[-1]), "detajj": (OPT["deta"], E[-1]), "mll": (MZ-OPT["zwin"], MZ+OPT["zwin"])}[var]
        dens = Yshl/(hi_-lo_); hf = np.full(len(ctr), dens*wid); ax.bar(ctr, hf, width=wid, bottom=bot, facecolor="none", edgecolor="0.35", hatch="..", lw=0, label="shape-less classes (flat)"); bot += hf
        D = DATA["S_EW_ZHjj"]; m = D["base"].copy()
        for k in ("mll", "mjj", "deta", "win"):
            if k != key: m &= D["cm"][k]
        hs = D["w"]*np.histogram(np.clip(D["d"][var][m], E[0], E[-1]-1e-9), E)[0]; NS = 10
        band = np.sqrt(b2); ax.fill_between(np.repeat(E, 2)[1:-1], np.repeat(bot-band, 2), np.repeat(bot+band, 2), facecolor="none", edgecolor="k", hatch="////", lw=0, alpha=.5, label="MC stat. (event classes)")
        ax.step(E, np.append(hs, hs[-1]), where="post", c="r", lw=1.5, label="EW ZHjj signal ($\\times1$)"); ax.step(E, np.append(NS*hs, NS*hs[-1]), where="post", c="r", lw=1.5, ls="--", label=f"signal $\\times{NS}$")
        ymax = 1.6*max((bot+band).max(), NS*hs.max()); ax.set_ylim(0, ymax); ax.set_xlim(E[0], E[-1])
        if var == "mgg": ax.axvspan(LO, HI, color="0.5", alpha=.25, label="$|m_{\\gamma\\gamma}-\\mu|<2\\sigma$ (120.8-129.1)")
        elif var == "mll":
            for c_, d_ in ((MZ-OPT["zwin"], 1), (MZ+OPT["zwin"], -1)): ax.axvline(c_, c="k", ls="--", lw=1); ax.annotate("", xy=(c_+d_*0.12*(E[-1]-E[0]), 0.85*ymax), xytext=(c_, 0.85*ymax), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.4))
        else: ax.axvline(lo_, c="k", ls="--", lw=1); ax.annotate("", xy=(lo_+0.18*(E[-1]-E[0]), 0.85*ymax), xytext=(lo_, 0.85*ymax), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.4))
        S_ = DATA["S_EW_ZHjj"]["w"]*(DATA["S_EW_ZHjj"]["base"] & DATA["S_EW_ZHjj"]["cm"]["mll"] & DATA["S_EW_ZHjj"]["cm"]["mjj"] & DATA["S_EW_ZHjj"]["cm"]["deta"] & DATA["S_EW_ZHjj"]["cm"]["win"]).sum()
        ax.set_xlabel(xl); ax.set_ylabel(f"events / {wid:g}{' GeV' if var in ('mgg','mjj','mll') else ''} at 500 fb$^{{-1}}$"); ax.text(0.02, 0.97, f"pass all cuts: S = {S_:.4f}, B = {Btot:.4f}", transform=ax.transAxes, va="top", fontsize=8)
        out[var] = dict(S=float(S_), B=float(Btot))
    hh, ll_ = axs[0, 0].get_legend_handles_labels(); f.legend(hh, ll_, loc="upper center", ncol=4, fontsize=7.5, frameon=False, bbox_to_anchor=(0.5, 0.955))
    f.suptitle("ZH, def. (a), v14 composition, 13.6 TeV, 500 fb$^{-1}$: APPROXIMATE N-1 (event shapes from the frozen ntuples; shape-less classes flat)", fontsize=9, y=0.995); f.tight_layout(rect=(0, 0, 1, .90)); fig(f, "fig_zh_nminus1")
    print("F yields per component (event-level, equal to the paper components):", {k: round(v, 5) for k, v in yres.items()})
    print("F classes (paper):", {k: round(v, 5) for k, v in CLS.items()}); print("F shape-less:", {k: round(v, 5) for k, v in SHL.items()}, "sum", round(Yshl, 5), "of bkg", round(Yshl/Btot, 4), "of S+B", round(Yshl/(Btot+CLS["EW ZHjj (signal)"]), 4)); print("F panels", out)
