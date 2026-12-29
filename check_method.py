"""Step 3. Is the program trustworthy?  Three tests with a known answer.

  A. fake supernovae in a universe WITH time dilation     -> the program must find b = 1
  B. fake supernovae in a universe WITHOUT time dilation  -> the program must find b = 0
  C. real supernovae slowed down on purpose toward one side of the sky -> the program must notice

The fakes keep the real dates, filters and measurement errors.
Output: results/checks.json
"""
import json, os
from multiprocessing import Pool
import numpy as np
import pandas as pd
import measure_durations as M
import time_map as T

SPREAD = 0.08            # natural spread of the durations used in the fakes (8%)


def fake(args):
    job, b, seed = args
    r = M.fit(job)
    if r is None:
        return None
    rng = np.random.default_rng(seed)
    t0, old, new = r["t0"], np.exp(r["lnT"]), (1 + job["z"]) ** b * np.exp(rng.normal(0, SPREAD))
    f = np.full(len(job["f"]), np.nan)
    for x in r["bands"]:
        fl = M.FIL[job["folder"]][x]
        c = M.TEM.seen_through(fl[0], fl[1], job["z"])
        s = (job["b"] == x) & (job["e"] > 0) & (job["e"] < 1e5)
        m = np.interp((job["t"][s] - t0) / old, M.TEM.grid, c)
        w = 1 / job["e"][s] ** 2
        a = max((w * m * job["f"][s]).sum() / max((w * m * m).sum(), 1e-30), 0)
        f[s] = a * np.interp((job["t"][s] - t0) / new, M.TEM.grid, c) + rng.normal(0, job["e"][s])
    g = np.isfinite(f)
    j = {**job, "t": job["t"][g], "f": f[g], "e": job["e"][g], "b": job["b"][g]}
    return M.work((j, {}))


def measure(jobs, func, args):
    with Pool(initializer=M.setup) as pool:
        out = pd.DataFrame([r for r in pool.imap(func, args, chunksize=8) if r])
    path = os.path.join(T.RES, "_tmp.csv")
    out.to_csv(path, index=False)
    d = T.prepare(T.load(path)[0])
    os.remove(path)
    return d


if __name__ == "__main__":
    M.get_data()
    jobs = M.collect()
    res = {}
    for name, b, universes in (("A", 1.0, 8), ("B", 0.0, 2)):
        got = []
        for k in range(universes):
            d = measure(jobs, fake, [(j, b, 100000 * k + i) for i, j in enumerate(jobs)])
            e, q = T.exponent(d), T.dipole(d)
            got.append((e["b"], e["err"], q["amp"], q["p"], q["sun"]))
            print(name, k + 1, np.round(got[-1], 4), flush=True)
        g = np.array(got)
        res[name] = dict(true=b, universes=universes, b=g[:, 0].mean(), err=g[:, 1].mean(), spread=g[:, 0].std(ddof=1),
                         runs=g.tolist())
    axis = T.apex()
    base = T.dipole(T.prepare(T.load()[0]))
    res["C"] = [dict(put=0.0, found=base["sun"], err=base["sun_err"], p=base["p"])]
    for amp in (0.02, 0.04, 0.06, 0.08):
        s = [float(np.exp(amp * (T.unit(j["ra"], j["dec"]) @ axis))) for j in jobs]
        d = measure(jobs, M.work, [(j, dict(stretch=k)) for j, k in zip(jobs, s)])
        q = T.dipole(d)
        res["C"].append(dict(put=amp, found=q["sun"], err=q["sun_err"], p=q["p"], amp=q["amp"]))
        print("C", {k: round(float(v), 4) for k, v in res["C"][-1].items()}, flush=True)
    json.dump(T.clean(res), open(os.path.join(T.RES, "checks.json"), "w"), indent=1)
