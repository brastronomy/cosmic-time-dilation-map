"""Second study, step 1. Measure how long each ZTF supernova lasted.

Uses exactly the same method as measure_durations.py (first study): the stretch
of time is free, and the program is not told that distant explosions look slower.

Data: ZTF SN Ia DR2 (Rigault et al. 2025, https://ztfcosmo.in2p3.fr), one telescope,
whole northern sky.  Output: results/ztf_durations.csv
"""
import glob, os, subprocess, urllib.request
from multiprocessing import Pool
import numpy as np
import pandas as pd
import measure_durations as M

HERE = M.HERE
ZTF = os.path.join(HERE, "data", "ZTF")
FILTERS = {"ztfg": "P48_g.dat", "ztfr": "P48_R.dat", "ztfi": "P48_I.dat"}
BAD = 1 | 2 | 4 | 8 | 16          # quality marks that the ZTF team itself removes


def get_data():
    M.get_data()                  # the typical supernova (SALT2) comes from the first study
    if not os.path.exists(ZTF):   # public copy of the official files, kept with arXiv:2610.36051
        repo = os.path.join(HERE, "data", "ech0ez")
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse",
                        "https://github.com/snai-analysis/ech0ez.git", repo], check=True)
        subprocess.run(["git", "-C", repo, "sparse-checkout", "set", "--no-cone", "/data/ztfdr2/tables/", "/data/ztfdr2/lightcurves/"], check=True)
        os.rename(os.path.join(repo, "data", "ztfdr2"), ZTF)
    folder = os.path.join(HERE, "data", "filters")
    os.makedirs(folder, exist_ok=True)
    for f in FILTERS.values():
        if not os.path.exists(os.path.join(folder, f)):
            urllib.request.urlretrieve("https://raw.githubusercontent.com/sncosmo/sncosmo.github.io/main/data/bandpasses/ztf/" + f,
                                       os.path.join(folder, f))


def table():
    t = pd.read_csv(os.path.join(ZTF, "tables", "snia_data.csv"))
    h = pd.read_csv(os.path.join(ZTF, "tables", "globalhost_data.csv"))[["ztfname", "mass"]]
    return t.merge(h, on="ztfname", how="left")


def accepted(t):
    """Supernovae that the ZTF team marks as well observed and well fitted, without the peculiar types."""
    return t[(t.lccoverage_flag == 1) & (t.fitquality_flag == 1) & (t.sn_type != "snia-pec")]


def setup():
    M.TEM = M.Template()
    M.FIL["ZTF"] = {}
    for b, f in FILTERS.items():
        a = np.loadtxt(os.path.join(HERE, "data", "filters", f), comments="#")
        a = a[np.argsort(a[:, 0])]
        M.FIL["ZTF"][b[-1]] = (a[:, 0], a[:, 1], (a[:, 0] * a[:, 1]).sum() / a[:, 1].sum())


def read(r):
    path = os.path.join(ZTF, "lightcurves", r["ztfname"] + "_lc.csv")
    if not os.path.exists(path):
        return None
    d = pd.read_csv(path, sep=r"\s+", comment="#")
    d = d[((d.flag.astype(int) & BAD) == 0) & (d.flux_err > 0) & (abs(d.mjd - r["t0"]) < 200)]
    k = 10 ** (-0.4 * (d.ZP.values - 27.5))
    return dict(name=r["ztfname"], folder="ZTF", ra=r["ra"], dec=r["dec"], z=r["redshift"], zcmb=np.nan, x1=r["x1"], c=r["c"], mass=r["mass"],
                p_other=0.0, peak=r["t0"], t=d.mjd.values, f=d.flux.values * k, e=d.flux_err.values * k, b=d["filter"].str[-1].values.astype(str))


def work(args):
    r, kw = args
    j = read(r)
    if j is None or len(j["t"]) < 6:
        return None
    o = M.work((j, kw))
    return None if o is None else {**o, "x1_err": r["x1_err"], "mwebv": r["mwebv"], "sub_type": r["sub_type"], "iau": r["iau_name"]}


def run(rows, func=work, **kw):
    with Pool(initializer=setup) as pool:
        return pd.DataFrame([o for o in pool.imap(func, [(r, kw) for r in rows], chunksize=8) if o])


if __name__ == "__main__":
    get_data()
    t = accepted(table())
    print(len(t), "supernovae accepted")
    out = run(t.to_dict("records"))
    out.to_csv(os.path.join(HERE, "results", "ztf_durations.csv"), index=False, float_format="%.6g")
    print(len(out), "durations measured -> results/ztf_durations.csv")
