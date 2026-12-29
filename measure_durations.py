"""Step 1. Measure how long each supernova lasted, as seen from Earth.

For every supernova the program slides and stretches a typical type Ia light
curve until it matches the measured brightness.  The stretch T is free: the
program is NOT told that distant explosions should look slower.

    T = 1    the supernova fades at the same pace as a nearby one
    T = 1.5  everything takes 50% longer

Input : public light curves of Pantheon+ and of the Dark Energy Survey (GitHub)
Output: results/durations.csv, one line per supernova
"""
import argparse, glob, gzip, os, subprocess, warnings
from multiprocessing import Pool
import numpy as np
import pandas as pd
from scipy.optimize import minimize
warnings.filterwarnings("ignore")
from astropy.io import fits

HERE = os.path.dirname(os.path.abspath(__file__))
PAN = os.path.join(HERE, "data", "PantheonPlus")
DES = os.path.join(HERE, "data", "DES-SN5YR")
PHO = os.path.join(PAN, "Pantheon+_Data", "1_DATA", "photometry")
KCOR = os.path.join(PAN, "Pantheon+_Data", "2_CALIBRATION", "SNANA_kcor")
REST = (3500.0, 7000.0)      # colours used, in angstroms, as emitted by the supernova
WINDOW = (-15.0, 40.0)       # part of the light curve used, in days of the typical supernova
FLOOR = 0.03                 # the typical curve is trusted to 3% of the peak

# folder of light curves -> file with the filters of that telescope
FILTERS = {"ASASSN": "kcor_ASASSN_v6_1", "CSPDR3_anthony": "kcor_CSPDR3_v6_1", "CSP_data2": "kcor_CSPDR3_v6_1",
           "CfA3_DJ20": "kcor_PS1_CFA_COMBINED_v6_1", "PS1_LOWZ_COMBINED_TEXT_DS17": "kcor_PS1_CFA_COMBINED_v6_1",
           "PS1s_LOWZ_JRK07_NOCFA_DS15": "kcor_Land2", "KAIT_DS15": "kcor_KAIT_Mo_v6_1", "LOSS": "kcor_KAIT_Stahl_v6_1",
           "SWIFT": "kcor_SWIFT_v6_1", "Foundation_DJ17": "kcor_Foundation_v6_1", "Pantheon_PS1MD": "kcor_PS1_v6_1",
           "JLA2014_SNLS_DS17": "kcor_SNLS_v6_1", "JLA2014_SDSS_DS17": "kcor_SDSS_v6_1",
           "PS1_HST_COMBINED_TEXT_DS17": "kcor_PS1_HST_COMBINED_ADAMRECAL"}


def get_data():
    """Download only the folders that are needed (about 200 MB) from the official repositories."""
    def clone(url, folder, paths):
        if os.path.exists(folder):
            return
        print("downloading", url)
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", url, folder], check=True)
        subprocess.run(["git", "-C", folder, "sparse-checkout", "set", "--no-cone", *paths], check=True)
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    p = "/Pantheon+_Data/"
    clone("https://github.com/PantheonPlusSH0ES/DataRelease.git", PAN,
          [p + "1_DATA/", p + "2_CALIBRATION/SNANA_kcor/", p + "3_SALT2/SALT2_B21trained_withsys/SALT2.MODEL000/",
           p + "4_DISTANCES_AND_COVAR/Pantheon+SH0ES.dat"])
    clone("https://github.com/des-science/DES-SN5YR.git", DES,
          ["/0_DATA/DES-SN5YR_DES/", "/4_DISTANCES_COVMAT/DES-Dovekie_Metadata.csv"])


class Template:
    """The typical type Ia supernova: brightness for each day and each colour (SALT2, first surface)."""
    def __init__(self):
        path = os.path.join(PAN, "Pantheon+_Data/3_SALT2/SALT2_B21trained_withsys/SALT2.MODEL000/salt2_template_0.dat.gz")
        a = np.loadtxt(gzip.open(path))
        self.day, self.wave = np.unique(a[:, 0]), np.unique(a[:, 1])
        self.flux = a[:, 2].reshape(len(self.day), len(self.wave))
        self.grid = np.arange(-60, 400.01, 0.25)

    def seen_through(self, wave, trans, z):
        """Light curve of the typical supernova in one filter, with the colour shift of redshift z.
        Only the COLOUR is shifted here.  Time is left untouched."""
        w = self.wave * (1 + z)
        weight = np.interp(w, wave, trans, left=0, right=0) * w
        y = np.clip((self.flux * weight).sum(1), 0, None)
        y /= y.max()
        out = np.interp(self.grid, self.day, y, left=0)
        late = self.grid > 50                       # after day 50: smooth exponential decline
        rate = np.log(max(y[-1], 1e-4) / max(y[-16], 1e-4)) / 15
        out[late] = y[-1] * np.exp(min(rate, -0.005) * (self.grid[late] - 50))
        return out


def read_filters(name):
    t = fits.open(os.path.join(KCOR, name + ".fits"))["FilterTrans"]
    cols, wave, out = t.columns.names, np.asarray(t.data.field(0), float), {}
    for i, c in enumerate(cols[1:], 1):
        if not c.startswith("*") and c[-1] not in out:
            tr = np.asarray(t.data.field(i), float)
            if tr.max() > 0:
                out[c[-1]] = (wave, tr, (wave * tr).sum() / tr.sum())
    return out


def read_text(path):
    """One SNANA text file: header and table of measurements."""
    head, names, rows = {}, None, []
    for line in open(path, errors="replace"):
        x = line.split()
        if not x:
            continue
        if x[0] in ("VARLIST:", "VARNAMES:"):
            names = x[1:]
        elif x[0] == "OBS:" and names:
            rows.append(x[1:1 + len(names)])
        elif x[0].endswith(":") and len(x) > 1 and x[0][:-1] not in head:
            head[x[0][:-1]] = x[1]
    if not names or not rows:
        return None
    k = [i for i, n in enumerate(names) if n in ("FLT", "BAND", "FILTER")][0]
    m, f, e = (names.index(n) for n in ("MJD", "FLUXCAL", "FLUXCALERR"))
    good = [r for r in rows if len(r) > max(m, f, e, k)]
    dec = head.get("DECL", head.get("DEC"))
    try:
        num = np.array([[float(r[m]), float(r[f]), float(r[e])] for r in good])
        return dict(id=head["SNID"], ra=float(head["RA"]), dec=float(dec), z=float(head.get("REDSHIFT_HELIO", -9)),
                    peak=float(head.get("SEARCH_PEAKMJD", head.get("PEAKMJD", -9))), t=num[:, 0], f=num[:, 1], e=num[:, 2],
                    b=np.array([r[k] for r in good]))
    except (ValueError, KeyError, TypeError):
        return None


def read_fits(head, phot):
    h, p = fits.open(head)[1].data, fits.open(phot)[1].data
    n = p.names
    band = "BAND" if "BAND" in n else "FLT"
    bands = np.char.strip(np.asarray(p[band]).astype(str))
    t, f, e = (np.asarray(p[c], float) for c in ("MJD", "FLUXCAL", "FLUXCALERR"))
    dec = "DEC" if "DEC" in h.names else "DECL"
    peak = "SEARCH_PEAKMJD" if "SEARCH_PEAKMJD" in h.names else "PEAKMJD"
    for r in h:
        s = slice(int(r["PTROBS_MIN"]) - 1, int(r["PTROBS_MAX"]))
        yield dict(id=str(r["SNID"]).strip(), ra=float(r["RA"]), dec=float(r[dec]), z=float(r["REDSHIFT_HELIO"]),
                   peak=float(r[peak]), t=t[s], f=f[s], e=e[s], b=bands[s])


def collect():
    """Keep only supernovae that the two teams accepted in their published samples."""
    jobs = []
    cat = pd.read_csv(os.path.join(PAN, "Pantheon+_Data/4_DISTANCES_AND_COVAR/Pantheon+SH0ES.dat"), sep=r"\s+")
    cat = cat[cat.IDSURVEY != 10]                    # the Dark Energy Survey comes from its own newer release
    for folder in FILTERS:
        d = os.path.join(PHO, folder)
        if folder == "JLA2014_SDSS_DS17":
            curves = list(read_fits(*(os.path.join(d, folder + s) for s in ("_HEAD.FITS.gz", "_PHOT.FITS.gz"))))
        else:
            files = [f for f in sorted(glob.glob(d + "/*")) if f.lower().endswith((".dat", ".txt"))]
            curves = [c for c in map(read_text, files) if c]
        for c in curves:
            near = cat[(abs(cat.DEC - c["dec"]) < 0.004) & (abs(cat.RA - c["ra"]) * np.cos(np.radians(c["dec"])) < 0.004)
                       & (abs(cat.PKMJD - c["peak"]) < 40)]
            if len(near):
                r = near.iloc[0]
                jobs.append({**c, "folder": folder, "z": r.zHEL, "zcmb": r.zCMB, "peak": r.PKMJD, "x1": r.x1, "c": r.c,
                             "name": str(r.CID), "p_other": 0.0, "mass": r.HOST_LOGMASS})
    meta = os.path.join(DES, "4_DISTANCES_COVMAT", "DES-Dovekie_Metadata.csv")
    m = pd.read_csv(meta, sep=r"\s+", comment="#").drop(columns="VARNAMES:", errors="ignore")
    m = m[(m.IDSURVEY == 10) & (m.PROBCC_BEAMS < 0.5)]
    m = {str(r.CID): r for r in m.itertuples()}
    base = os.path.join(DES, "0_DATA/DES-SN5YR_DES/DES-SN5YR_DES")
    for c in read_fits(base + "_HEAD.FITS.gz", base + "_PHOT.FITS.gz"):
        r = m.get(c["id"])
        if r is not None:
            jobs.append({**c, "folder": "DES", "z": r.zHEL, "zcmb": r.zCMB, "peak": r.PKMJD, "x1": r.x1, "c": r.c,
                         "name": "DES" + c["id"], "p_other": r.PROBCC_BEAMS, "mass": r.HOST_LOGMASS})
    return jobs


FIL, TEM = {}, None


def setup():
    global TEM
    TEM = Template()
    for k, v in FILTERS.items():
        FIL[k] = read_filters(v)
    land = read_filters("kcor_Land2")
    FIL["DES"] = read_filters("kcor_DES_5yr_v6_1")
    FIL["KAIT_DS15"].update({k: land[k] for k in "BVRI" if k not in FIL["KAIT_DS15"]})
    csp = FIL["CSPDR3_anthony"]
    FIL["CSP_data2"] = csp


def fit(job, rest=REST, window=WINDOW, stretch=1.0):
    """Find the peak day t0 and the stretch T.  `stretch` artificially slows the data down (used in tests)."""
    keep, curves = np.zeros(len(job["t"]), bool), {}
    for b in np.unique(job["b"]):
        fl = FIL[job["folder"]].get(b)
        if fl is None or not rest[0] < fl[2] / (1 + job["z"]) < rest[1]:
            continue
        curves[b] = TEM.seen_through(fl[0], fl[1], job["z"])
        keep |= job["b"] == b
    keep &= (job["e"] > 0) & (job["e"] < 1e5) & np.isfinite(job["f"]) & (abs(job["t"] - job["peak"]) < 200)
    if keep.sum() < 6:
        return None
    t, f, e, b = ((job["t"][keep] - job["peak"]) * stretch, job["f"][keep], job["e"][keep], job["b"][keep])
    bands = [x for x in curves if (b == x).sum() > 0]
    sets = [(b == x, curves[x]) for x in bands]

    def model(lnT, t0, err, use):
        chi, best = 0.0, np.zeros(len(t))
        phase = (t - t0) / np.exp(lnT)
        for s, c in sets:
            s = s & use
            if not s.any():
                continue
            m = np.interp(phase[s], TEM.grid, c)
            w = 1 / err[s] ** 2
            mm = (w * m * m).sum()
            a = max((w * m * f[s]).sum() / mm, 0) if mm > 0 else 0
            chi += (w * (f[s] - a * m) ** 2).sum()
            best[s] = a * m
        return chi, best

    err, use, start = e.copy(), np.ones(len(t), bool), None
    for step in range(4):
        fun = lambda p: model(p[0], p[1], err, use)[0]
        if start is None:
            grid = [(fun((u, v)), u, v) for u in np.linspace(-0.6, 1.4, 21) for v in np.arange(-12, 12.1, 2)]
            start = min(grid)[1:]
        r = minimize(fun, start, method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-3, initial_simplex=[
            start, (start[0] + 0.08, start[1]), (start[0], start[1] + 1.0)]))
        start = tuple(r.x)
        if step == 3:
            break
        full = model(start[0], start[1], err, np.ones(len(t), bool))[1]
        err = e.copy()
        for s, c in sets:
            top = full[s].max()
            err[s] = np.hypot(e[s], FLOOR * top + 0.03 * full[s])
        ph = (t - start[1]) / np.exp(start[0])
        use = (ph > window[0]) & (ph < window[1])
        if use.sum() < 6:
            return None
    lnT, t0 = start
    chi = r.fun
    n = int(use.sum())
    dof = max(n - 2 - len(bands), 1)
    # uncertainty from the curvature of chi2, with t0 left free
    h, g = 0.02, 0.4
    c0 = fun((lnT, t0))
    a = (fun((lnT + h, t0)) + fun((lnT - h, t0)) - 2 * c0) / h ** 2
    d = (fun((lnT, t0 + g)) + fun((lnT, t0 - g)) - 2 * c0) / g ** 2
    x = (fun((lnT + h, t0 + g)) + fun((lnT - h, t0 - g)) - fun((lnT + h, t0 - g)) - fun((lnT - h, t0 + g))) / (4 * h * g)
    det = a * d - x * x
    if det <= 0 or a <= 0 or d <= 0:
        return None
    sig = np.sqrt(2 * d / det) * np.sqrt(max(chi / dof, 1))
    ph = (t[use] - t0) / np.exp(lnT)
    return dict(lnT=lnT, sig=sig, t0=job["peak"] + t0, n=n, bands="".join(sorted(bands)), chi2=chi, dof=dof,
                first=ph.min(), last=ph.max())


def work(args):
    job, kw = args
    r = fit(job, **kw)
    return None if r is None else {**{k: job[k] for k in ("name", "folder", "ra", "dec", "z", "zcmb", "x1", "c", "mass", "p_other")}, **r}


GROUPS = {"near": (0.0, 0.05), "middle": (0.33, 0.43), "far": (0.70, 0.95)}      # distances shown in the drawing


def pile(job):
    """Measurements of one supernova in the same emitted colour (blue-green), as a fraction of its own peak."""
    r = fit(job)
    if r is None or r["sig"] > 0.12:
        return None
    out = []
    for x in r["bands"]:
        fl = FIL[job["folder"]][x]
        if not 4000 < fl[2] / (1 + job["z"]) < 5000:
            continue
        s = (job["b"] == x) & (job["e"] > 0) & (abs(job["t"] - r["t0"]) < 200)
        m = np.interp((job["t"][s] - r["t0"]) / np.exp(r["lnT"]), TEM.grid, TEM.seen_through(fl[0], fl[1], job["z"]))
        w = 1 / job["e"][s] ** 2
        a = (w * m * job["f"][s]).sum() / max((w * m * m).sum(), 1e-30)
        if a > 0:
            out += [(d, y / a, max(e / a, 0.03)) for d, y, e in zip(job["t"][s] - r["t0"], job["f"][s], job["e"][s]) if e / a < 0.3]
    return out


def average_curves(jobs):
    rows = []
    with Pool(initializer=setup) as pool:
        for g, (lo, hi) in GROUPS.items():
            pick = [j for j in jobs if lo < j["z"] < hi]
            a = [r for r in pool.imap(pile, pick, chunksize=8) if r]
            z = np.median([j["z"] for j in pick])
            p = np.array([x for r in a for x in r])
            for c in np.arange(-26, 91, 4.0):
                s = abs(p[:, 0] - c) <= 2
                if s.sum() >= 15:
                    rows.append((g, z, len(a), c, np.median(p[s, 1]), 1.25 * p[s, 1].std() / s.sum() ** 0.5, int(s.sum())))
    return pd.DataFrame(rows, columns="group z supernovae day brightness error points".split())


def run(jobs, **kw):
    with Pool(initializer=setup) as pool:
        return pd.DataFrame([r for r in pool.imap(work, [(j, kw) for j in jobs], chunksize=8) if r])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--colour-check", action="store_true", help="also measure with blue light only and red light only")
    a = ap.parse_args()
    get_data()
    jobs = collect()
    print(len(jobs), "light curves accepted by the two teams")
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    out = run(jobs)
    out.to_csv(os.path.join(HERE, "results", "durations.csv"), index=False, float_format="%.6g")
    print(len(out), "durations measured -> results/durations.csv")
    average_curves(jobs).to_csv(os.path.join(HERE, "results", "average_curves.csv"), index=False, float_format="%.5g")
    if a.colour_check:
        for tag, rest in (("blue", (3500., 4800.)), ("red", (4800., 7000.))):
            o = run(jobs, rest=rest)
            o.to_csv(os.path.join(HERE, "results", f"durations_{tag}.csv"), index=False, float_format="%.6g")
            print(tag, len(o))
