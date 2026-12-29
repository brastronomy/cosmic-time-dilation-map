"""Second study, step 4, written AFTER the result was opened.  It does not change the result.

  1. PLAN.md says "chance produces this difference or more" without saying how to compare two differences.
     The published program compares their strength (size divided by precision, chi2).  This file also compares
     the size alone, so that the reader can see both numbers.
  2. The two most different pieces of the map: do the official ZTF durations show the same?
  3. The table of the study compares the difference along our own motion, with that motion included, in ZTF alone.
Output: results/ztf_after.json
"""
import json, os
import numpy as np
import time_map as T
import ztf_map as S

if __name__ == "__main__":
    first, ztf, off = T.prepare(T.load()[0]), S.weigh(S.load()), S.weigh(S.load(official=True))
    main = S.dipole(S.join(first, ztf)[0])
    chi, amp = [], []
    for s in range(1000):                                  # the same 1,000 scrambled skies as in check_ztf.py
        q = S.dipole(S.join(S.scramble(first, s), S.scramble(ztf, s + 10 ** 6))[0])
        chi.append(q["chi2"]), amp.append(q["amp"])
    chi, amp = np.array(chi), np.array(amp)
    a, b = S.sky_map(ztf, times=10)[0], S.sky_map(off, times=10000)
    out = dict(strength=main["chi2"], share_strength=float((chi >= main["chi2"]).mean()), share_size=float((amp >= main["amp"]).mean()), chi2=chi.tolist(),
               ours=a.dev.tolist(), official=b[0].dev.tolist(), official_err=b[0].err.tolist(), cells=a.cell.tolist(), p_map_official=b[3])
    along = S.dipole(ztf, motion=True)
    out.update(ztf_along_motion=along["sun"], ztf_along_motion_err=along["sun_err"])
    json.dump(T.clean(out), open(os.path.join(T.RES, "ztf_after.json"), "w"), indent=1)
    print(f"strength: chance does the same or more in {100 * out['share_strength']:.1f}% of 1,000 skies; size alone: {100 * out['share_size']:.1f}%")
    print(f"ZTF alone, along our motion: {100 * along['sun']:+.2f} +- {100 * along['sun_err']:.2f}%")
    print("piece  ours  official"); [print(f"{c:4d}  {100 * x:+.1f}  {100 * y:+.1f} +- {100 * e:.1f}") for c, x, y, e in zip(a.cell, a.dev, b[0].dev, b[0].err)]
    print(f"map with official durations: chance does the same or worse in {100 * b[3]:.1f}%")
    g = ztf.assign(cell=S.cells(ztf))
    print(g.groupby("cell")[["z", "mwebv", "dec", "n"]].median().round(3).T.to_string())
