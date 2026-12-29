"""Second study, step 2. Twice as many supernovae: is one side of the sky slower?

Without options the program runs BLIND: the supernovae are moved to random places of
the sky (inside each survey) before anything about direction is computed.  The real
positions are used only with --unblind, after the rules in PLAN.md were published.
"""
import argparse, json, os
import numpy as np
import pandas as pd
from scipy.stats import chi2 as chi2_dist
import time_map as T

RES = T.RES
BETA = T.SUN["v"] / T.C


def load(path=None, official=False):
    """ZTF supernovae with the same quality cuts as the first study."""
    d = pd.read_csv(path or os.path.join(RES, "ztf_durations.csv"))
    d = d[(d.sig < 0.12) & (d["first"] < 3) & (d["last"] > 8)].reset_index(drop=True)
    d["survey"] = "ZTF"
    if official:                                   # second method: the stretch x1 published by the ZTF team
        k = 0.0925                                 # x1 -> logarithm of duration (measured without using positions)
        d["lnT"], d["sig"] = k * d.x1 + np.log1p(d.z), np.hypot(k * d.x1_err, 0.02)
    d["r"] = d.lnT - np.log1p(d.z)
    return d


def weigh(d, dust=True, mass=False, clip=3.5):
    """Remove far outliers and give weights, after taking away the drift with distance and with dust."""
    for _ in range(10):
        N = local(d, dust, mass)
        w = 1 / (d.sig ** 2 + 0.095 ** 2)
        p, _ = T.solve(N, d.r.values, w.values)
        res = d.r.values - N @ p
        q = T.scatter(res, d.sig.values)
        dev = abs(res - np.median(res)) / np.sqrt(q ** 2 + d.sig ** 2)
        if clip is None or (dev < clip).all():
            break
        d = d[(dev < clip).values].reset_index(drop=True)
    return d.assign(w=1 / (d.sig ** 2 + q ** 2), spread=q)


def local(d, dust=True, mass=False):
    """Terms taken away inside ZTF: average, distance and dust of the Milky Way (and, if asked, mass of the galaxy)."""
    x = np.log1p(d.z.values)
    cols = [np.ones(len(d)), x - x.mean()]
    if dust:
        cols.append(d.mwebv.values - d.mwebv.mean())
    if mass:
        big = (d.mass.fillna(10) >= 10).values.astype(float)
        cols.append(big - big.mean())
    return np.stack(cols, 1)


def scramble(d, seed):
    """Blinding: each supernova receives the place of another one of the same survey."""
    rng = np.random.default_rng(seed)
    d = d.copy()
    for _, i in d.groupby("survey").groups.items():
        j = rng.permutation(np.asarray(i))
        for c in ("ra", "dec"):
            d.loc[i, c] = d.loc[j, c].values
    return d


def join(first, ztf):
    """First study + ZTF, counting once the supernovae that are in both."""
    a, b = T.unit(first.ra.values, first.dec.values), T.unit(ztf.ra.values, ztf.dec.values)
    same = ((b @ a.T > np.cos(np.radians(0.003))) & (abs(ztf.t0.values[:, None] - first.t0.values[None]) < 40)).any(1)
    return pd.concat([first, ztf[~same]], ignore_index=True), int(same.sum())


def design(d, dust=True, mass=False):
    """Terms of the first study for its surveys, and the ZTF terms for ZTF."""
    old, new = (d.survey != "ZTF").values, (d.survey == "ZTF").values
    cols = []
    if old.any():
        N = T.nuisance(d[old].reset_index(drop=True))
        A = np.zeros((len(d), N.shape[1])); A[old] = N; cols.append(A)
    if new.any():
        N = local(d[new], dust, mass)
        A = np.zeros((len(d), N.shape[1])); A[new] = N; cols.append(A)
    return np.concatenate(cols, 1)


def dipole(d, motion=False, dust=True, mass=False):
    n, N, a = T.unit(d.ra.values, d.dec.values), design(d, dust, mass), T.apex()
    y = d.r.values - (np.where(np.isfinite(d.zcmb), np.log1p(d.zcmb) - np.log1p(d.z), BETA * (n @ a)) if motion else 0)
    p, M = T.solve(np.concatenate([n, N], 1), y, d.w.values)
    D, V = p[:3], M[:3, :3]
    c = float(D @ np.linalg.inv(V) @ D)
    amp = np.linalg.norm(np.random.default_rng(1).multivariate_normal(D, V, 200000), axis=1)
    q, Q = T.solve(np.concatenate([(n @ a)[:, None], N], 1), y, d.w.values)
    return dict(n=len(d), D=D, V=V, amp=float(np.linalg.norm(D)), lb=T.lb(D), chi2=c, p=float(chi2_dist.sf(c, 3)), limit95=float(np.quantile(amp, 0.95)),
                errs=np.sqrt(np.diag(T.GAL @ V @ T.GAL.T)), sun=float(q[0]), sun_err=float(Q[0, 0] ** 0.5))


def cells(d):
    """18 pieces of sky of equal area north of -30 degrees: 3 bands of declination x 6 of right ascension."""
    band = np.digitize(np.sin(np.radians(d.dec.values)), [0.0, 0.5])
    return band * 6 + (d.ra.values // 60).astype(int)


def sky_map(d, dust=True, times=10000, seed=5):
    """ZTF only: average of each piece against the whole, and how uneven chance alone would make the map."""
    N = local(d, dust)
    p, _ = T.solve(N, d.r.values, d.w.values)
    y, w, c = d.r.values - N @ p, d.w.values, cells(d)
    n = np.bincount(c, minlength=18)
    keep = n >= 20
    W, S = np.bincount(c, w, 18), np.bincount(c, w * y, 18)
    chi = (S[keep] ** 2 / W[keep]).sum()
    rng = np.random.default_rng(seed)
    out = np.empty(times)
    for i in range(times):
        j = rng.permutation(len(y))
        s, v = np.bincount(c, w[j] * y[j], 18), np.bincount(c, w[j], 18)
        out[i] = (s[keep] ** 2 / v[keep]).sum()
    t = pd.DataFrame(dict(cell=np.arange(18), n=n, dev=S / np.maximum(W, 1e-9), err=np.maximum(W, 1e-9) ** -0.5))[keep]
    t["ra"] = (t.cell % 6) * 60 + 30
    t["dec"] = np.degrees(np.arcsin(np.array([-0.25, 0.25, 0.75])))[t.cell // 6]
    return t, float(chi), int(keep.sum() - 1), float((out >= chi).mean()), out


def show(name, q):
    print(f"{name:34s} n={q['n']:5d}  {100 * q['amp']:.2f}% toward l={q['lb'][0]:.0f} b={q['lb'][1]:.0f}  p={q['p']:.3f}  below {100 * q['limit95']:.2f}%"
          f"  along our motion {100 * q['sun']:+.2f} +- {100 * q['sun_err']:.2f}%")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--unblind", action="store_true", help="use the real positions")
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    print("REAL POSITIONS" if a.unblind else "BLIND: positions exchanged at random; the directions below mean nothing")
    first = T.prepare(T.load()[0])
    ztf, off = weigh(load()), weigh(load(official=True))
    if not a.unblind:
        first, ztf, off = scramble(first, a.seed), scramble(ztf, a.seed), scramble(off, a.seed)
    both, repeated = join(first, ztf)
    print(f"first study {len(first)}, ZTF {len(ztf)}, repeated {repeated}, together {len(both)}")
    out = {}
    for key, name, d, kw in (("main", "MAIN: both studies", both, {}), ("motion", "main, own motion included", both, dict(motion=True)),
                             ("ztf", "ZTF alone", ztf, {}), ("first", "first study alone", first, {}),
                             ("official", "ZTF alone, official stretch", off, {}), ("nodust", "ZTF alone, no dust correction", ztf, dict(dust=False)),
                             ("mass", "ZTF alone, galaxy mass added", ztf, dict(mass=True)),
                             ("clean", "ZTF alone, sky with little dust", ztf[ztf.mwebv < 0.1], {}),
                             ("normal", "ZTF alone, normal type only", ztf[ztf.sub_type == "norm"], {})):
        out[key] = dipole(d.reset_index(drop=True), **kw)
        show(name, out[key])
    t, chi, dof, p, sh = sky_map(ztf)
    print(f"map of {len(t)} pieces: chi2 = {chi:.1f} for {dof}; chance does the same or worse in {100 * p:.1f}% of 10,000 shuffles")
    if a.unblind:
        print((t.assign(dev=100 * t.dev, err=100 * t.err)).round(2).to_string(index=False))
        t.to_csv(os.path.join(RES, "ztf_cells.csv"), index=False, float_format="%.6g")
        np.savez_compressed(os.path.join(RES, "ztf_shuffles.npz"), chi=sh)
        json.dump(T.clean(dict(n_first=len(first), n_ztf=len(ztf), repeated=repeated, n=len(both), dipoles=out, chi2=chi, dof=dof, p_map=p)),
                  open(os.path.join(RES, "ztf_summary.json"), "w"), indent=1)
