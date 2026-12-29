"""Step 4. Does the answer survive other reasonable choices?

Repeats the whole measurement with other cuts, colours and samples.
Output: results/variations.csv
"""
import os
import numpy as np
import pandas as pd
import measure_durations as M
import time_map as T

rows = []


def add(name, d):
    b, q = T.exponent(d), T.dipole(d)
    _, chi, dof, _ = T.field_table(d)
    rows.append(dict(choice=name, n=len(d), b=b["b"], b_err=b["err"], chi2_patches=chi, dof=dof, dipole=q["amp"], p=q["p"], limit95=q["limit95"]))
    print(f"{name:32s} n={len(d):5d}  b={b['b']:.3f}+-{b['err']:.3f}  patches {chi:.1f}/{dof}  dipole {100 * q['amp']:.2f}% p={q['p']:.2f} <{100 * q['limit95']:.2f}%", flush=True)


if __name__ == "__main__":
    M.get_data()
    good, _ = T.load()
    add("main analysis", T.prepare(good))
    add("no outlier removed", T.prepare(good, None))
    add("more outliers removed", T.prepare(good, 2.5))
    add("only precise durations (6%)", T.prepare(T.load(max_sig=0.06)[0]))
    add("only sure type Ia (95%)", T.prepare(good[good.p_other < 0.05]))
    main = T.prepare(good)
    add("only the deep surveys", main[main.survey.isin(list(T.FAR.values()))])
    add("massive galaxies", T.prepare(good[good.mass >= 10]))
    add("light galaxies", T.prepare(good[(good.mass > 5) & (good.mass < 10)]))
    jobs = M.collect()

    def again(name, **kw):
        path = os.path.join(T.RES, "_tmp_v.csv")
        M.run(jobs, **kw).to_csv(path, index=False)
        add(name, T.prepare(T.load(path)[0]))
        os.remove(path)
    again("blue light only", rest=(3500.0, 4800.0))
    again("green and red light only", rest=(4800.0, 7000.0))
    again("first 25 days only", window=(-15.0, 25.0))
    pd.DataFrame(rows).to_csv(os.path.join(T.RES, "variations.csv"), index=False, float_format="%.6g")
    # the official stretch (x1) published by the two teams: does it drift with distance in the same way?
    num = den = 0.0
    for s in T.FAR.values():
        g = main[main.survey == s]
        k = np.polyfit(main.x1, main.r, 1)[0]                     # turns x1 into a duration
        p, C = T.solve(np.stack([np.ones(len(g)), np.log1p(g.z.values)], 1), k * g.x1.values, g.w.values)
        num, den = num + p[1] / C[1, 1], den + 1 / C[1, 1]
        print(f"official stretch, {s}: b = {1 + p[1]:.3f} +- {C[1, 1] ** 0.5:.3f}")
    print(f"official stretch, together: b = {1 + num / den:.3f} +- {den ** -0.5:.3f}")
