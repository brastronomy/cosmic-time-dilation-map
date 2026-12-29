"""Second study, step 3 (before the result): is the method trustworthy?

  1. scrambled skies    -> false alarms must appear as often as chance predicts
  2. fake universes     -> with the real dates and errors of ZTF and equal time everywhere, no direction may stand out
  3. slowed-down skies  -> a false delay added to the real curves must be recovered (only the DIFFERENCE is printed)
Output: results/ztf_checks.json
"""
import json, os
import numpy as np
import pandas as pd
import check_method as K
import measure_durations as M
import measure_ztf as Z
import time_map as T
import ztf_map as S


def fake(args):
    r, kw = args
    j = Z.read(r)
    if j is None or len(j["t"]) < 6:
        return None
    o = K.fake((j, 1.0, kw["seed"] + r["number"]))
    return None if o is None else {**o, "x1_err": r["x1_err"], "mwebv": r["mwebv"], "sub_type": r["sub_type"], "iau": r["iau_name"]}


def slowed(args):
    r, kw = args
    k = float(np.exp(kw["size"] * (T.unit(r["ra"], r["dec"]) @ np.asarray(kw["axis"]))))
    return Z.work((r, dict(stretch=k)))


def through_file(d):
    path = os.path.join(T.RES, "_tmp_z.csv")
    d.to_csv(path, index=False)
    o = S.weigh(S.load(path))
    os.remove(path)
    return o


if __name__ == "__main__":
    res = {}
    first, ztf = T.prepare(T.load()[0]), S.weigh(S.load())
    p, amp, sun = [], [], []
    for s in range(1000):
        q = S.dipole(S.join(S.scramble(first, s), S.scramble(ztf, s + 10 ** 6))[0])
        p.append(q["p"]), amp.append(q["amp"]), sun.append(q["sun"] / q["sun_err"])
    p = np.array(p)
    res["scrambled"] = dict(times=len(p), below_5pct=float((p < 0.05).mean()), below_1pct=float((p < 0.01).mean()), typical_limit=float(np.median(amp)),
                            sun_pull=float(np.std(sun)), amps=[float(x) for x in amp])
    print("1. scrambled skies: p<5%% in %.1f%%, p<1%% in %.1f%%; pull along our motion %.2f" % (100 * (p < 0.05).mean(), 100 * (p < 0.01).mean(), np.std(sun)), flush=True)
    rows = Z.accepted(Z.table()).to_dict("records")
    for i, r in enumerate(rows):
        r["number"] = i
    g = []
    for u in range(6):
        d = through_file(Z.run(rows, fake, seed=10 ** 7 * (u + 1)))
        q = S.dipole(d)
        g.append([*(T.GAL @ q["D"]), q["p"], q["amp"]])
        print("2. fake universe", u + 1, "components %", np.round(100 * np.array(g[-1][:3]), 2), "p = %.2f" % q["p"], flush=True)
    g = np.array(g)
    res["fakes"] = dict(runs=g.tolist(), mean=(g[:, :3].mean(0)).tolist(), mean_err=(g[:, :3].std(0, ddof=1) / len(g) ** 0.5).tolist())
    print("   average of the universes, %:", np.round(100 * g[:, :3].mean(0), 2), "+-", np.round(100 * g[:, :3].std(0, ddof=1) / len(g) ** 0.5, 2))
    base, res["slowed"] = S.dipole(ztf)["D"], []
    other = np.cross(T.apex(), [0.0, 0.0, 1.0]); other /= np.linalg.norm(other)
    for name, axis in (("along our motion", T.apex()), ("across", other)):
        for size in (0.01, 0.02):
            q = S.dipole(through_file(Z.run(rows, slowed, size=size, axis=[float(v) for v in axis])))
            res["slowed"].append(dict(axis=name, put=size, found=float((q["D"] - base) @ axis)))
            print("3. slowed down %.0f%% %s: difference found %.2f%%" % (100 * size, name, 100 * res["slowed"][-1]["found"]), flush=True)
    json.dump(T.clean(res), open(os.path.join(T.RES, "ztf_checks.json"), "w"), indent=1)
