"""Figures of the second study.  Same options as make_figures.py (--lang en|pt)."""
import argparse, json, os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import make_figures as F
import time_map as tm
import ztf_map as S

MORE = {
    "en": dict(old="first study", new="ZTF", both="both together", own="effect of our own motion", limit="Largest difference still possible (%)",
               found="difference found", skies="skies scrambled by chance", amp="Strength of the difference (size compared with precision)", many2="Number of scrambled skies",
               close="nearby", dist="Stretch of light (1 + z)", last="Duration compared with the average (%)", ours="our measurement", official="official ZTF measurement",
               mapx="Unevenness of the ZTF map", nodata="ZTF does not\nsee this area"),
    "pt": dict(old="primeiro estudo", new="ZTF", both="os dois juntos", own="efeito do nosso próprio movimento", limit="Maior diferença ainda possível (%)",
               found="diferença encontrada", skies="céus embaralhados ao acaso", amp="Força da diferença (tamanho comparado com a precisão)", many2="Número de céus embaralhados",
               close="perto", dist="Esticamento da luz (1 + z)", last="Duração em relação à média (%)", ours="nossa medida", official="medida oficial do ZTF",
               mapx="Desnível do mapa do ZTF", nodata="o ZTF não\nenxerga esta área"),
}
MID = 120.0


class Second(F.Artist):
    def __init__(self, lang):
        super().__init__(lang)
        self.t = {**self.t, **MORE[lang]}
        read = lambda n: json.load(open(os.path.join(tm.RES, n), encoding="utf-8"))
        self.z, self.zc = read("ztf_summary.json"), read("ztf_checks.json")
        self.ztf = S.weigh(S.load())
        self.cells = pd.read_csv(os.path.join(tm.RES, "ztf_cells.csv"))

    @staticmethod
    def x(ra):
        return -np.radians((np.asarray(ra, float) - MID + 180) % 360 - 180)

    def globe(self, h=6.2, bottom=0.17):
        fig = self.base(10, h, True)
        ax = fig.add_axes([0.045, bottom, 0.91, 0.93 - bottom], projection="mollweide")
        ax.patch.set_facecolor("#131b30")
        ax.grid(color="#27314d", lw=0.6)
        ax.set_xticklabels([]), ax.set_yticklabels([])
        for s in ax.spines.values():
            s.set_color("#33405f")
        return fig, ax

    def milky_way(self, ax):
        l = np.radians(np.linspace(0, 360, 1500))
        for width, alpha in ((14, 0.05), (9, 0.06), (5, 0.07)):
            for b in np.radians(np.linspace(-width, width, 60)):
                v = np.stack([np.cos(b) * np.cos(l), np.cos(b) * np.sin(l), np.full_like(l, np.sin(b))], -1) @ tm.GAL
                ax.scatter(self.x(np.degrees(np.arctan2(v[:, 1], v[:, 0]))), np.arcsin(v[:, 2]), s=1.3, color=F.MIST, alpha=alpha / 3, lw=0, rasterized=True)

    def twice(self):
        """Where the supernovae of the two studies are."""
        fig, ax = self.globe()
        self.milky_way(ax)
        ax.scatter(self.x(self.ztf.ra), np.radians(self.ztf.dec), s=5, color=F.SKY, alpha=0.75, lw=0, zorder=3)
        ax.scatter(self.x(self.d.ra), np.radians(self.d.dec), s=5, color=F.SUN, alpha=0.75, lw=0, zorder=4)
        n = self.z
        for u, color, name, k in ((0.29, F.SUN, "old", n["n_first"]), (0.60, F.SKY, "new", n["n_ztf"])):
            fig.add_artist(plt.Line2D([u], [0.105], marker="o", ms=8, color=color, lw=0))
            fig.text(u + 0.016, 0.105, f"{self.t[name]}: {self.big(k)}", va="center", fontsize=12, color=F.LIGHT)
        self.save(fig, "twice")

    def ztf_map(self):
        """Seventeen pieces of sky of equal area."""
        fig, ax = self.globe(6.3)
        edges = [np.radians(-30), 0.0, np.radians(30), np.radians(89.9)]
        norm = Normalize(-3.2, 3.2)
        for r in self.cells.itertuples():
            lo, hi = edges[r.cell // 6], edges[r.cell // 6 + 1]
            left = (r.cell % 6) * 60.0
            q = np.linspace(0.25, 59.75, 60)
            xa = -np.radians((left + q - MID + 180) % 360 - 180)
            a, b = lo + 0.006, hi - 0.006
            ax.fill(np.r_[xa, np.full(60, xa[-1]), xa[::-1], np.full(60, xa[0])], np.r_[np.full(60, a), np.linspace(a, b, 60), np.full(60, b), np.linspace(b, a, 60)],
                    color=F.TURN(norm(100 * r.dev)), lw=0, zorder=3)
            y = (lo + hi) / 2 if r.cell < 12 else np.radians(48)
            ax.text(self.x(left + 30), y, self.num(100 * r.dev, 1, True), ha="center", va="center", fontsize=12, fontweight="bold", color=F.NIGHT, zorder=5)
        ax.text(self.x(MID), np.radians(-55), self.t["nodata"], ha="center", va="center", fontsize=11, color=F.MIST, linespacing=1.2)
        cb = fig.add_axes([0.36, 0.115, 0.28, 0.022])
        cb.imshow(np.linspace(-3.2, 3.2, 256)[None], aspect="auto", cmap=F.TURN, extent=(-3.2, 3.2, 0, 1))
        cb.set_yticks([]), cb.set_xticks([-3, -2, -1, 0, 1, 2, 3]), cb.tick_params(length=0, pad=5, labelsize=10)
        self.ticks(cb.xaxis, lambda v: self.num(v, 0, True) if v else "0")
        for s in cb.spines.values():
            s.set_visible(False)
        fig.text(0.345, 0.125, self.t["fast"], ha="right", va="center", fontsize=11, color=F.SKY)
        fig.text(0.655, 0.125, self.t["slow"], ha="left", va="center", fontsize=11, color=F.EMBER)
        self.save(fig, "ztf_map")

    def limits(self):
        """Largest possible difference, before and after."""
        q = self.z["dipoles"]
        v = [100 * q[k]["limit95"] for k in ("first", "ztf", "main")]
        fig = self.base(8.6, 3.6, False)
        ax = self.axes(fig, [0.20, 0.21, 0.75, 0.75])
        ax.grid(False), ax.spines["bottom"].set_visible(False)
        ax.barh([2, 1, 0], v, height=0.56, color=["#a9c9f3", "#a9c9f3", F.BLUE], zorder=3)
        for y, k, name in ((2, v[0], "old"), (1, v[1], "new"), (0, v[2], "both")):
            ax.text(k + 0.04, y, self.num(k, 1) + "%", va="center", fontsize=13, fontweight="bold")
        own = -100 * self.s["expected_motion"]
        ax.axvline(own, color=F.ORANGE, lw=2.2, zorder=4)
        ax.text(own + 0.03, 2.55, self.t["own"] + ": " + self.num(own, 2) + "%", color=F.ORANGE, fontsize=11.5, va="center")
        ax.set_yticks([2, 1, 0]), ax.set_yticklabels([self.t["old"], self.t["new"], self.t["both"]], fontsize=12)
        ax.set_xlim(0, 2.6), ax.set_ylim(-0.5, 2.85), ax.set_xticks([])
        ax.set_xlabel(self.t["limit"], labelpad=8)
        self.save(fig, "limits")

    def histogram(self, name, values, real, bins, xlabel, ylabel, label, share, at):
        fig = self.base(8.6, 4.4, False)
        ax = self.axes(fig, [0.105, 0.165, 0.86, 0.79])
        h, _ = np.histogram(values, bins)
        w = bins[1] - bins[0]
        mid = (bins[:-1] + bins[1:]) / 2
        ax.bar(mid, h, width=0.9 * w, color=np.where(mid < real, "#a9c9f3", F.BLUE), zorder=3)
        ax.axvline(real, color=F.ORANGE, lw=2.4, zorder=4)
        top = h.max()
        ax.text(real + 0.25 * w, top * 1.05, label, color=F.ORANGE, fontsize=12.5, va="center")
        ax.text(at, top * 0.45, share, color=F.BLUE, fontsize=20, va="center")
        ax.set_xlim(bins[0], bins[-1]), ax.set_ylim(0, top * 1.13)
        self.ticks(ax.yaxis, lambda q: self.big(q))
        ax.set_xlabel(xlabel, labelpad=8), ax.set_ylabel(ylabel, labelpad=8)
        return fig, ax, top

    def chance(self):
        """The difference found, among 1,000 skies scrambled before the result was opened."""
        q = json.load(open(os.path.join(tm.RES, "ztf_after.json"), encoding="utf-8"))
        v, real = np.array(q["chi2"]), q["strength"]
        fig, ax, top = self.histogram("chance", v, real, np.arange(0, 18.1, 1), self.t["amp"], self.t["many2"], self.t["found"],
                                      f"{100 * (v >= real).mean():.0f}%", 8.4)
        self.save(fig, "chance")

    def map_luck(self):
        v, real = np.load(os.path.join(tm.RES, "ztf_shuffles.npz"))["chi"], self.z["chi2"]
        fig, ax, top = self.histogram("map_luck", v, real, np.arange(0, 44.1, 2), self.t["mapx"], self.t["many"], self.t["real"],
                                      self.num(100 * self.z["p_map"], 1) + "%", 31)
        self.save(fig, "map_luck")

    def brightness(self):
        """Far away only the bright and slow explosions are seen."""
        d, o = self.ztf, S.weigh(S.load(official=True))
        fig = self.base(8.6, 4.4, False)
        ax = self.axes(fig, [0.105, 0.165, 0.86, 0.79])
        edges = np.quantile(d.z, np.linspace(0, 1, 9))
        for q, color, name, dx in ((o, "#9aa3b2", "official", 0.0006), (d, F.BLUE, "ours", -0.0006)):
            base = np.average(q.r, weights=q.w)
            c = [q[(q.z >= a) & (q.z <= b)] for a, b in zip(edges[:-1], edges[1:])]
            xx = np.array([1 + g.z.mean() for g in c])
            yy = 100 * np.array([np.average(g.r, weights=g.w) - base for g in c])
            ee = 100 * np.array([g.w.sum() ** -0.5 for g in c])
            ax.errorbar(xx + dx, yy, ee, fmt="o-", color=color, ms=8, mec="white", mew=1.3, lw=2, elinewidth=1.8, zorder=4 if name == "ours" else 3)
        ax.axhline(0, color=F.GREY, lw=1.2)
        ax.text(1.028, 3.9, self.t["ours"], color=F.BLUE, fontsize=12.5), ax.text(1.028, 3.1, self.t["official"], color="#6d7687", fontsize=12.5)
        self.ticks(ax.xaxis, lambda v: self.num(v, 2)), self.ticks(ax.yaxis, lambda v: self.num(v, 0, True) if v else "0")
        ax.set_xlabel(self.t["dist"], labelpad=8), ax.set_ylabel(self.t["last"], labelpad=8)
        self.save(fig, "brightness")

    def draw(self):
        for f in (self.twice, self.ztf_map, self.limits, self.chance, self.map_luck, self.brightness):
            f()
        print("Figures saved in", self.dir)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lang", choices=list(F.TEXT), default="en")
    Second(ap.parse_args().lang).draw()
