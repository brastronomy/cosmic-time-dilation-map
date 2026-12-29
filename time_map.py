"""Step 2. Does time stretch by the same amount in every direction of the sky?

Input : results/durations.csv (made by measure_durations.py)
Output: results/summary.json and results/fields.csv

For each supernova, the theory says   T = (own duration) x (1 + z).
The program looks at the ratio T / (1 + z) and asks three questions:
  1. does it stay the same from near to far?         (the exponent b)
  2. is it the same in each patch of the sky?        (patches of the SAME telescope)
  3. is there a direction where time runs slower?    (the dipole)
"""
import argparse, json, os
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.stats import chi2 as chi2_dist

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
C = 299792.458
SUN = dict(v=369.82, l=264.021, b=48.253)           # our motion, from the cosmic microwave background (Planck 2018)
FAR = {"DES": "DES", "JLA2014_SDSS_DS17": "SDSS", "Pantheon_PS1MD": "PS1", "JLA2014_SNLS_DS17": "SNLS"}
LOW = {"ASASSN": "ASASSN", "CSPDR3_anthony": "CSP", "CSP_data2": "CSP", "CfA3_DJ20": "CfA3", "Foundation_DJ17": "Foundation",
       "KAIT_DS15": "LOSS", "LOSS": "LOSS", "PS1_LOWZ_COMBINED_TEXT_DS17": "CfA", "PS1s_LOWZ_JRK07_NOCFA_DS15": "Other nearby",
       "SWIFT": "SWIFT", "PS1_HST_COMBINED_TEXT_DS17": "HST"}


def unit(ra, dec):
    a, d = np.radians(ra), np.radians(dec)
    return np.stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)], -1)


# rotation from equatorial (J2000) to galactic coordinates
GAL = np.array([[-0.0548755604, -0.8734370902, -0.4838350155],
                [0.4941094279, -0.4448296300, 0.7469822445],
                [-0.8676661490, -0.1980763734, 0.4559837762]])


def lb(v):
    g = GAL @ v
    return np.degrees(np.arctan2(g[1], g[0])) % 360, np.degrees(np.arcsin(g[2] / np.linalg.norm(g)))


def apex():
    l, b = np.radians([SUN["l"], SUN["b"]])
    return GAL.T @ np.array([np.cos(b) * np.cos(l), np.cos(b) * np.sin(l), np.sin(b)])


def load(path=None, max_sig=0.12):
    d = pd.read_csv(path or os.path.join(RES, "durations.csv"), dtype={"name": str})
    d["survey"] = d.folder.map({**FAR, **LOW})
    n0 = len(d)
    d = d[(d.sig < max_sig) & (d["first"] < 3) & (d["last"] > 8)]
    # the same supernova seen by several telescopes counts once: keep the best measurement
    d = d.sort_values("sig").reset_index(drop=True)
    v = unit(d.ra.values, d.dec.values)
    drop = np.zeros(len(d), bool)
    for i in range(len(d)):
        if not drop[i]:
            same = (v[i + 1:] @ v[i] > np.cos(np.radians(0.003))) & (abs(d.t0.values[i + 1:] - d.t0.values[i]) < 40)
            drop[i + 1:] |= same
    d = d[~drop].reset_index(drop=True)
    d["r"] = d.lnT - np.log1p(d.z)
    return d, n0


def scatter(r, s):
    """Natural spread of the durations, beyond the measurement error (maximum likelihood)."""
    def nll(q):
        w = 1 / (s ** 2 + q ** 2)
        m = (w * r).sum() / w.sum()
        return (w * (r - m) ** 2).sum() - np.log(w).sum()
    return minimize_scalar(nll, bounds=(0.01, 0.4), method="bounded").x


def prepare(d, clip=3.5):
    """Remove far outliers inside each survey, then give each supernova its weight."""
    out = []
    for _, g in d.groupby("survey"):
        for _ in range(10):
            q = scatter(g.r.values, g.sig.values)
            dev = abs(g.r - np.median(g.r)) / np.sqrt(q ** 2 + g.sig ** 2)
            if clip is None or (dev < clip).all():
                break
            g = g[dev < clip]
        out.append(g.assign(w=1 / (g.sig ** 2 + q ** 2), spread=q))
    return pd.concat(out).reset_index(drop=True)


def solve(A, y, w):
    M = np.linalg.inv((A * w[:, None]).T @ A)
    p = M @ ((A * w[:, None]).T @ y)
    return p, M


def nuisance(d, slope=True):
    """One average duration per survey and, for the deep surveys, one slow drift with distance (selection effects)."""
    cols = []
    for s, g in d.groupby("survey"):
        on = (d.survey == s).values.astype(float)
        cols.append(on)
        if slope and s in FAR.values():
            x = np.log1p(d.z.values)
            cols.append(on * (x - (x * on * d.w).sum() / (on * d.w).sum()))
    return np.stack(cols, 1)


def exponent(d):
    """b in T ~ (1+z)^b, from the deep surveys, each one compared only with itself."""
    res, num, den = {}, 0, 0
    for s in FAR.values():
        g = d[d.survey == s]
        x = np.log1p(g.z.values)
        p, M = solve(np.stack([np.ones(len(g)), x], 1), g.lnT.values, g.w.values)
        res[s] = (p[1], M[1, 1] ** 0.5, len(g), float(g.z.min()), float(g.z.max()))
        num, den = num + p[1] / M[1, 1], den + 1 / M[1, 1]
    chi = sum((v[0] - num / den) ** 2 / v[1] ** 2 for v in res.values())
    return dict(b=num / den, err=den ** -0.5, chi2=chi, surveys=res)


def dipole(d, col="r", grow=False, slope=True):
    n = unit(d.ra.values, d.dec.values)
    if grow:
        n = n * np.log1p(d.z.values)[:, None]
    A = np.concatenate([n, nuisance(d, slope)], 1)
    p, M = solve(A, d[col].values, d.w.values)
    D, V = p[:3], M[:3, :3]
    chi = D @ np.linalg.inv(V) @ D
    rng = np.random.default_rng(1)
    amp = np.linalg.norm(rng.multivariate_normal(D, V, 200000), axis=1)
    a = apex()
    # best amplitude if the direction is fixed to that of our own motion
    q, Q = solve(np.concatenate([(n @ a)[:, None], nuisance(d, slope)], 1), d[col].values, d.w.values)
    return dict(D=D, V=V, amp=float(np.linalg.norm(D)), lb=lb(D), chi2=float(chi), p=float(chi2_dist.sf(chi, 3)),
                limit95=float(np.quantile(amp, 0.95)), errs=np.sqrt(np.diag(GAL @ V @ GAL.T)), sun=float(q[0]), sun_err=float(Q[0, 0] ** 0.5))


def patches(d):
    """Name of the patch of sky for the deep surveys."""
    f = np.full(len(d), "", object)
    ra, dec = d.ra.values, d.dec.values
    on = (d.survey == "SDSS").values
    r = (ra + 180) % 360 - 180
    for lo, hi, k in ((-65, -25, "a"), (-25, 0, "b"), (0, 25, "c"), (25, 65, "d")):
        f[on & (r >= lo) & (r < hi)] = "SDSS " + k
    for s, radius in (("PS1", 3.0), ("SNLS", 3.0), ("DES", 6.0)):
        idx = list(np.where(d.survey == s)[0])
        k = 0
        groups = []
        while idx:
            v = unit(ra[idx[0]], dec[idx[0]])
            near = [i for i in idx if unit(ra[i], dec[i]) @ v > np.cos(np.radians(radius))]
            c = unit(ra[near], dec[near]).mean(0)
            near = [i for i in idx if unit(ra[i], dec[i]) @ c / np.linalg.norm(c) > np.cos(np.radians(radius))]
            groups.append(near)
            idx = [i for i in idx if i not in set(near)]
        groups.sort(key=lambda g: np.median(ra[g]))
        for k, g in enumerate(groups):
            f[g] = f"{s} {k + 1}"
    return f


def field_table(d):
    """Average of T/(1+z) in each patch, compared with the other patches of the same telescope."""
    d = d[d.survey.isin(list(FAR.values()))].copy()
    d["field"] = patches(d)
    N = nuisance(d)
    p, _ = solve(N, d.r.values, d.w.values)
    d["res"] = d.r.values - N @ p
    rows, chi, dof = [], 0.0, 0
    for s, g in d.groupby("survey"):
        k = 0
        for f, h in g.groupby("field"):
            if len(h) < 8:
                continue
            m, e = (h.w * h.res).sum() / h.w.sum(), h.w.sum() ** -0.5
            c = unit(h.ra.values, h.dec.values).mean(0)
            l, b = lb(c)
            rows.append(dict(field=f, survey=s, n=len(h), ra=np.degrees(np.arctan2(c[1], c[0])) % 360,
                             dec=np.degrees(np.arcsin(c[2] / np.linalg.norm(c))), l=l, b=b, z=h.z.median(), dev=m, err=e))
            chi, k = chi + (m / e) ** 2, k + 1
        dof += k - 1
    return pd.DataFrame(rows), chi, dof, d


def directions(t):
    """Join patches of different telescopes that look at the same place."""
    left, rows = list(range(len(t))), []
    v = unit(t.ra.values, t.dec.values)
    while left:
        i = left[0]
        g = [j for j in left if v[j] @ v[i] > np.cos(np.radians(7))]
        left = [j for j in left if j not in g]
        h = t.iloc[g]
        w = 1 / h.err ** 2
        c = (v[g] * w.values[:, None]).sum(0)
        l, b = lb(c)
        rows.append(dict(telescopes=" + ".join(sorted(set(h.survey))), n=int(h.n.sum()), ra=np.degrees(np.arctan2(c[1], c[0])) % 360,
                         dec=np.degrees(np.arcsin(c[2] / np.linalg.norm(c))), l=l, b=b, dev=(w * h.dev).sum() / w.sum(), err=w.sum() ** -0.5))
    return pd.DataFrame(rows).sort_values("ra").reset_index(drop=True)


def shuffle_test(d, times=2000, seed=3):
    """Move the supernovae at random between the patches of the same telescope: how uneven would the map look by luck?"""
    t, chi, _, e = field_table(d)
    ok = e.field.isin(t.field).values
    e = e[ok]
    rng = np.random.default_rng(seed)
    codes = e.field.astype("category").cat.codes.values.copy()
    group = [np.where(e.survey == s)[0] for s in e.survey.unique()]
    w, y = e.w.values, e.res.values
    out = np.empty(times)
    for i in range(times):
        c = codes.copy()
        for g in group:
            c[g] = rng.permutation(c[g])
        W, S = np.bincount(c, w), np.bincount(c, w * y)
        out[i] = (S ** 2 / W).sum()
    return chi, float((out >= chi).mean()), out


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, np.ndarray)):
        return [clean(v) for v in o]
    return float(o) if isinstance(o, (np.floating, float)) else int(o) if isinstance(o, (np.integer, int)) else o


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    d0, n0 = load()
    d = prepare(d0)
    d["rc"] = d.lnT - np.log1p(d.zcmb)
    far = d[d.survey.isin(list(FAR.values()))]
    print(f"{n0} light curves -> {len(d0)} good supernovae -> {len(d)} used ({len(far)} in the deep surveys)")
    b = exponent(d)
    print(f"1) b = {b['b']:.3f} +- {b['err']:.3f}   agreement between surveys: chi2 = {b['chi2']:.1f} for 3")
    for s, v in b["surveys"].items():
        print(f"   {s:5s} {v[0]:.3f} +- {v[1]:.3f}  n={v[2]}  z {v[3]:.2f}-{v[4]:.2f}")
    t, chi, dof, _ = field_table(d)
    chi, p, sh = shuffle_test(d)
    print(f"2) {len(t)} patches: chi2 = {chi:.1f} for {dof}; by luck in {100 * p:.0f}% of the shuffles")
    print((t.assign(dev=100 * t.dev, err=100 * t.err)).round(2).to_string(index=False))
    dd = directions(t)
    print(f"   {len(dd)} separate directions:")
    print((dd.assign(dev=100 * dd.dev, err=100 * dd.err)).round(2).to_string(index=False))
    D, G, K = dipole(d), dipole(d, grow=True), dipole(d, "rc")
    for name, q in (("3) dipole", D), ("   growing with distance", G), ("   our own motion included", K)):
        print(f"{name}: {100 * q['amp']:.2f}% toward l={q['lb'][0]:.0f} b={q['lb'][1]:.0f}, p={q['p']:.2f}, below {100 * q['limit95']:.2f}% (95%)"
              f"; along our motion {100 * q['sun']:+.2f} +- {100 * q['sun_err']:.2f}%; errors {np.round(100 * q['errs'], 2)}")
    need = len(d) * (3 * K["sun_err"] / (SUN["v"] / C)) ** 2
    print(f"   expected from our motion: {-100 * SUN['v'] / C:.3f}%; supernovae needed for 3 sigma: {need:,.0f}")
    t.to_csv(os.path.join(RES, "fields.csv"), index=False, float_format="%.6g")
    dd.to_csv(os.path.join(RES, "directions.csv"), index=False, float_format="%.6g")
    json.dump(clean(dict(n_curves=n0, n_good=len(d0), n_used=len(d), n_far=len(far), exponent=b, chi2_fields=chi, dof_fields=dof,
                         p_fields=p, dipole=D, growing=G, motion=K, expected_motion=-SUN["v"] / C, needed=need)),
              open(os.path.join(RES, "summary.json"), "w"), indent=1)
    np.savez_compressed(os.path.join(RES, "shuffles.npz"), chi=sh)
