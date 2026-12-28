"""Expected 68/95 % CL regions (q < 2.30 / 5.99) in (mu_ZH, mu_WH), SM Asimov data at 500 fb-1, frozen workspace VH_workspace_2d.json."""
import sys, json, time, numpy as np, pyhf
from multiprocessing import Pool
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.interpolate import RectBivariateSpline
WSF, OUT = sys.argv[1], sys.argv[2]; pyhf.set_backend("numpy", pyhf.optimize.minuit_optimizer(tolerance=0.01))
ws = pyhf.Workspace(json.load(open(WSF))); model = ws.model(measurement_name=ws.measurement_names[0]); names = model.config.par_names
iw, iz = names.index("mu_WH"), names.index("mu_ZH")
init, bounds, fixed = model.config.suggested_init(), model.config.suggested_bounds(), model.config.suggested_fixed()
bounds[iw] = bounds[iz] = (0.0, 200.0); p0 = list(init); p0[iw] = p0[iz] = 1.0
data = model.expected_data(p0)
def nll(p):
    a = list(init); a[iw], a[iz] = p; f = list(fixed); f[iw] = f[iz] = True
    return float(np.ravel(pyhf.infer.mle.fit(data, model, a, bounds, f, return_fitted_val=True)[1])[0])
if __name__ == "__main__":
    t = time.time(); W = [0, .5, 1, 2, 3, 4.5, 6, 8, 10, 12, 15]; Z = [0, 1, 4, 8, 13, 19, 26, 34, 43, 55, 70]
    with Pool(4) as pool: v = np.array(pool.map(nll, [(w, z) for w in W for z in Z], chunksize=1)).reshape(len(W), len(Z))
    q = v - v[W.index(1), Z.index(1)]; print("fits %.0f s, min q %.4f" % (time.time()-t, q.min()))
    s = RectBivariateSpline(W, Z, q, kx=3, ky=3); w, z = np.linspace(0, W[-1], 400), np.linspace(0, Z[-1], 400); Q = s(w, z)
    end = {}
    for cl, c in (("68", 2.30), ("95", 5.99)):
        a = Q < c; assert not a[-1].any() and not a[:, -1].any(), "contour not closed: enlarge W, Z"
        end[cl] = dict(mu_WH_max=float(w[a.any(1)].max()), mu_ZH_max=float(z[a.any(0)].max()))
    print(json.dumps(end)); assert q.min() > -0.02, "SM point is not the minimum"
    json.dump(dict(workspace=WSF, mu_WH=W, mu_ZH=Z, q=q.tolist(), region_extent=end), open(OUT+"/fig10.json", "w"), indent=1)
    fig, ax = plt.subplots(figsize=(5, 4)); C = ax.contour(z, w, Q, levels=[2.30, 5.99], colors=["C0", "C1"], linestyles=["-", "--"])
    ax.plot([], [], "C0-", label="68% CL"); ax.plot([], [], "C1--", label="95% CL"); ax.plot(1, 1, "k*", ms=9, label="SM")
    ax.set_xlim(0, 1.12*end["95"]["mu_ZH_max"]); ax.set_ylim(0, 1.15*end["95"]["mu_WH_max"]); ax.set_xlabel(r"$\mu_{ZH}$"); ax.set_ylabel(r"$\mu_{WH}$")
    ax.set_title(r"expected, 500 fb$^{-1}$", fontsize=9); ax.legend(frameon=False); fig.tight_layout(); fig.savefig(OUT+"/fig_mu_WH_vs_mu_ZH.pdf"); print("DONE", OUT)
