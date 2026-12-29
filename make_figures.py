"""Draws every figure of the study, from the files in results/.

  python make_figures.py              English labels, saved in figures/
  python make_figures.py --lang pt    Portuguese labels, saved in figures/pt/
"""
import argparse, json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter
from scipy.interpolate import PchipInterpolator
import time_map as tm

NIGHT, LIGHT, MIST, SUN, SKY, EMBER = "#0e1424", "#f3f5fa", "#a3adc2", "#ffc65c", "#8fb7ff", "#ff7f50"
BLUE, ORANGE, INK, GREY, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
TEXT = {
    "en": dict(where="where it happened", here2="what reaches us", ticks="ticks of the same clock", crest="crests of the light wave", times="1.78 times longer",
               days="day", luck="Unevenness of the map", many="Number of shuffles", real="our map", chance="maps made\nby chance alone",
               slow="time looks slower", fast="time looks faster", motion="we are\nmoving this way", way="Milky Way", bar="Difference from the average (%)",
               day="Days before and after the peak", bright="Brightness (100% = peak)", near="nearby", mid="light from\n4 billion years ago", far="light from\n7 billion years ago",
               ratio="Light stretch (1 + z)", dur="Duration (1 = nearby explosion)", theory="theory: time stretches with the light", flat="if time did not stretch",
               one="each dot is a supernova", dev="Time stretch compared with the average (%)", tele="Supernovae", put="Slow-down put in on purpose (%)", found="Slow-down found by the program (%)",
               exact="perfect answer", number="Number of supernovae measured", reach="Smallest difference the method can see (%)", here="this study", our="effect of our own motion", rubin="100 times more:\nRubin telescope"),
    "pt": dict(where="onde aconteceu", here2="o que chega até nós", ticks="batidas do mesmo relógio", crest="cristas da onda de luz", times="1,78 vez mais longo",
               days="dia", luck="Desnível do mapa", many="Número de sorteios", real="nosso mapa", chance="mapas feitos\nsó pelo acaso",
               slow="o tempo parece mais lento", fast="o tempo parece mais rápido", motion="estamos indo\npara cá", way="Via Láctea", bar="Diferença em relação à média (%)",
               day="Dias antes e depois do pico", bright="Brilho (100% = pico)", near="perto", mid="luz de 4 bilhões\nde anos atrás", far="luz de 7 bilhões\nde anos atrás",
               ratio="Esticamento da luz (1 + z)", dur="Duração (1 = explosão próxima)", theory="teoria: o tempo estica junto com a luz", flat="se o tempo não esticasse",
               one="cada ponto é uma supernova", dev="Esticamento do tempo comparado com a média (%)", tele="Supernovas", put="Atraso colocado de propósito (%)", found="Atraso achado pelo programa (%)",
               exact="resposta perfeita", number="Número de supernovas medidas", reach="Menor diferença que o método enxerga (%)", here="este estudo", our="efeito do nosso próprio movimento", rubin="100 vezes mais:\ntelescópio Rubin"),
}
TURN = LinearSegmentedColormap.from_list("turn", [SKY, "#5b8fe6", "#d5d9e2", "#f09a5d", EMBER])


class Artist:
    def __init__(self, lang):
        self.t, self.comma = TEXT[lang], lang == "pt"
        self.dir = os.path.join(tm.HERE, "figures", "" if lang == "en" else lang)
        os.makedirs(self.dir, exist_ok=True)
        read = lambda n: json.load(open(os.path.join(tm.RES, n), encoding="utf-8"))
        self.s, self.checks = read("summary.json"), read("checks.json")
        self.d = tm.prepare(tm.load()[0])
        self.dirs = pd.read_csv(os.path.join(tm.RES, "directions.csv"))
        self.curves = pd.read_csv(os.path.join(tm.RES, "average_curves.csv"))

    def num(self, x, places=1, sign=False):
        x = round(float(x), places) + 0.0                     # no "minus zero"
        s = f"{x:+.{places}f}" if sign and x else f"{x:.{places}f}"
        return (s.replace(".", ",") if self.comma else s).replace("-", "−")

    def big(self, n):
        return f"{n:,.0f}".replace(",", "." if self.comma else ",")

    def base(self, w, h, dark):
        a = LIGHT if dark else INK
        b = MIST if dark else GREY
        plt.rcParams.update({"font.family": ["Inter Display", "Inter", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 12.5, "text.color": a,
                             "axes.labelcolor": b, "xtick.color": b, "ytick.color": b, "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False})
        fig = plt.figure(figsize=(w, h), dpi=200)
        if dark:
            fig.patch.set_alpha(0)
            r = 0.018 * w
            fig.add_artist(FancyBboxPatch((r / w, r / h), 1 - 2 * r / w, 1 - 2 * r / h, boxstyle=f"round,pad={r / w},rounding_size={r / w * 1.3}",
                                          mutation_aspect=w / h, fc=NIGHT, ec="none", transform=fig.transFigure, zorder=-10))
        else:
            fig.patch.set_facecolor("white")
        return fig

    def axes(self, fig, box, dark=False):
        ax = fig.add_axes(box)
        ax.patch.set_alpha(0)
        ax.tick_params(length=0, pad=6)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color("#2a3350" if dark else "#cccccc")
        ax.grid(axis="y", color="#232c45" if dark else GRID, lw=0.8)
        ax.set_axisbelow(True)
        return ax

    def ticks(self, axis, f):
        axis.set_major_formatter(FuncFormatter(lambda v, _: f(v)))

    def save(self, fig, name):
        fig.savefig(os.path.join(self.dir, name + ".png"))
        plt.close(fig)

    def sky_map(self):
        """All supernovae and the stretch of time in each direction."""
        fig = self.base(10, 6.3, True)
        ax = fig.add_axes([0.045, 0.17, 0.91, 0.76], projection="mollweide")
        ax.patch.set_facecolor("#131b30")
        ax.grid(color="#27314d", lw=0.6)
        ax.set_xticklabels([]), ax.set_yticklabels([])
        for s in ax.spines.values():
            s.set_color("#33405f")
        mid = 100.0
        x = lambda ra: -np.radians((np.asarray(ra) - mid + 180) % 360 - 180)
        l = np.radians(np.linspace(0, 360, 1500))
        for width, alpha in ((14, 0.05), (9, 0.06), (5, 0.07)):
            for b in np.radians(np.linspace(-width, width, 60)):
                v = np.stack([np.cos(b) * np.cos(l), np.cos(b) * np.sin(l), np.full_like(l, np.sin(b))], -1) @ tm.GAL
                ax.scatter(x(np.degrees(np.arctan2(v[:, 1], v[:, 0]))), np.arcsin(v[:, 2]), s=1.3, color=MIST, alpha=alpha / 3, lw=0, rasterized=True)
        ax.scatter(x(self.d.ra), np.radians(self.d.dec), s=4, color=SUN, alpha=0.55, lw=0)
        q = self.dirs.copy()
        q.loc[(q.ra > 35) & (q.ra < 38), "dec"] -= 5            # drawn slightly apart, so that two circles do not overlap
        q.loc[(q.ra > 333.95) & (q.dec > 0), "dec"] += 6
        ax.scatter(x(q.ra), np.radians(q.dec), s=560, color=NIGHT, zorder=4, lw=0)
        ax.scatter(x(q.ra), np.radians(q.dec), s=470, c=100 * q.dev, cmap=TURN, norm=Normalize(-2.5, 2.5), zorder=5, lw=0)
        for r in q.itertuples():
            ax.text(x(r.ra), np.radians(r.dec), self.num(100 * r.dev, 1, True), ha="center", va="center", fontsize=8.6, color=NIGHT, zorder=6, fontweight="bold")
        a = tm.apex()
        ra, dec = np.degrees(np.arctan2(a[1], a[0])) % 360, np.arcsin(a[2])
        ax.plot(x(ra), dec, marker="+", ms=13, mew=2, color=LIGHT, zorder=7)
        ax.text(x(ra), dec - 0.13, self.t["motion"], ha="center", va="top", fontsize=10.5, color=LIGHT, linespacing=1.15)
        v = np.array([np.cos(np.radians(235)), np.sin(np.radians(235)), 0]) @ tm.GAL
        ax.text(x(np.degrees(np.arctan2(v[1], v[0]))), np.arcsin(v[2]), self.t["way"], ha="center", va="center", fontsize=10, color=MIST, rotation=0)
        cb = fig.add_axes([0.36, 0.115, 0.28, 0.022])
        cb.imshow(np.linspace(-2.5, 2.5, 256)[None], aspect="auto", cmap=TURN, extent=(-2.5, 2.5, 0, 1))
        cb.set_yticks([]), cb.set_xticks([-2, -1, 0, 1, 2]), cb.tick_params(length=0, pad=5, labelsize=10)
        self.ticks(cb.xaxis, lambda v: self.num(v, 0, True) if v else "0")
        for s in cb.spines.values():
            s.set_visible(False)
        fig.text(0.345, 0.125, self.t["fast"], ha="right", va="center", fontsize=11, color=SKY)
        fig.text(0.655, 0.125, self.t["slow"], ha="left", va="center", fontsize=11, color=EMBER)
        self.save(fig, "sky_map")

    def same_explosion(self):
        """Average real light curves, near and far, in the days counted on Earth."""
        fig = self.base(10, 5.2, True)
        ax = self.axes(fig, [0.105, 0.16, 0.85, 0.755], True)
        for g, color, label, at in (("far", EMBER, "far", (47, 52)), ("middle", SUN, "mid", (33.5, 38)), ("near", SKY, "near", (14, 34))):
            c = self.curves[(self.curves.group == g) & (self.curves.day <= 74)]
            xx = np.linspace(c.day.min(), c.day.max(), 400)
            ax.plot(xx, 100 * PchipInterpolator(c.day, c.brightness)(xx), color=color, lw=2.4, alpha=0.95, zorder=3)
            ax.errorbar(c.day, 100 * c.brightness, 100 * c.error, fmt="o", ms=5.5, color=color, mec=NIGHT, mew=1, elinewidth=1.2, zorder=4)
            ax.text(*at, self.t[label], color=color, fontsize=12, ha="right" if g == "near" else "left", va="center", linespacing=1.15)
        ax.set_xlim(-30, 76), ax.set_ylim(-4, 108), ax.set_yticks([0, 25, 50, 75, 100])
        self.ticks(ax.yaxis, lambda v: f"{v:.0f}%"), self.ticks(ax.xaxis, lambda v: self.num(v, 0))
        ax.set_xlabel(self.t["day"], labelpad=8), ax.set_ylabel(self.t["bright"], labelpad=8)
        self.save(fig, "same_explosion")

    def stretch(self):
        """Duration against the stretch of light."""
        d = self.d
        fig = self.base(8.6, 5.4, False)
        ax = self.axes(fig, [0.105, 0.14, 0.86, 0.82])
        own = np.exp(np.average(d.r, weights=d.w))
        T, X = np.exp(d.lnT) / own, 1 + d.z
        ax.scatter(X, T, s=7, color=BLUE, alpha=0.18, lw=0)
        xx = np.array([1, 2.5])
        ax.plot(xx, xx, color=ORANGE, lw=2.2, zorder=3)
        ax.plot(xx, [1, 1], color=GREY, lw=1.6, ls=(0, (5, 4)), zorder=3)
        edges = np.quantile(X[X > 1.08], np.linspace(0, 1, 13))
        for lo, hi in [(1, 1.08), *zip(edges[:-1], edges[1:])]:
            s = (X >= lo) & (X <= hi)
            m = np.average(np.log(T[s]), weights=d.w[s])
            ax.plot(X[s].mean(), np.exp(m), "o", ms=8, color=INK, mec="white", mew=1.4, zorder=5)
        ax.text(1.72, 2.12, self.t["theory"], color=ORANGE, ha="right", fontsize=12)
        ax.text(2.42, 1.035, self.t["flat"], color=GREY, ha="right", fontsize=12)
        ax.text(1.80, 1.40, self.t["one"], color=BLUE, ha="left", fontsize=12)
        ax.set_xlim(0.98, 2.45), ax.set_ylim(0.5, 2.6), ax.set_yticks([0.5, 1, 1.5, 2, 2.5])
        self.ticks(ax.xaxis, lambda v: self.num(v, 1)), self.ticks(ax.yaxis, lambda v: self.num(v, 1))
        ax.set_xlabel(self.t["ratio"], labelpad=8), ax.set_ylabel(self.t["dur"], labelpad=8)
        self.save(fig, "stretch")

    def by_direction(self):
        """One line per direction of the sky."""
        q = self.dirs.sort_values("dev").reset_index(drop=True)
        fig = self.base(8.6, 6.0, False)
        ax = self.axes(fig, [0.245, 0.125, 0.70, 0.835])
        ax.grid(False), ax.grid(axis="x", color=GRID, lw=0.8)
        ax.axvline(0, color=GREY, lw=1.4, zorder=2)
        y = np.arange(len(q))
        ax.errorbar(100 * q.dev, y, xerr=100 * q.err, fmt="none", ecolor=BLUE, elinewidth=2, alpha=0.45, zorder=3)
        ax.scatter(100 * q.dev, y, s=62, color=BLUE, ec="white", lw=1.4, zorder=4)
        side = lambda r: f"{self.num(r.ra, 0)}°, {self.num(r.dec, 0, True)}°"
        ax.set_yticks(y), ax.set_yticklabels([f"{side(r)}   n = {r.n}" for r in q.itertuples()], fontsize=11)
        ax.set_ylim(-0.7, len(q) - 0.3), ax.set_xlim(-4.2, 4.2)
        self.ticks(ax.xaxis, lambda v: self.num(v, 0, True) if v else "0")
        ax.set_xlabel(self.t["dev"], labelpad=8)
        self.save(fig, "by_direction")

    def trap(self):
        """Artificial slow-down: what was put in and what came out."""
        c = self.checks["C"]
        x, y, e = (100 * np.array([r[k] for r in c]) for k in ("put", "found", "err"))
        fig = self.base(8.6, 4.8, False)
        ax = self.axes(fig, [0.105, 0.155, 0.86, 0.80])
        ax.plot([-1, 9.5], [-1, 9.5], color=ORANGE, lw=2.2, zorder=2)
        ax.errorbar(x, y, e, fmt="o", ms=9, color=INK, mec="white", mew=1.4, elinewidth=1.8, zorder=4)
        ax.text(6.9, 7.75, self.t["exact"], color=ORANGE, ha="right", fontsize=12)
        ax.set_xlim(-0.6, 9), ax.set_ylim(-1, 9.5), ax.set_xticks([0, 2, 4, 6, 8]), ax.set_yticks([0, 2, 4, 6, 8])
        ax.set_xlabel(self.t["put"], labelpad=8), ax.set_ylabel(self.t["found"], labelpad=8)
        self.save(fig, "trap")

    def future(self):
        """How many supernovae are needed to see the effect of our own motion."""
        n0, e0, goal = self.s["n_used"], 300 * self.s["motion"]["sun_err"], -100 * self.s["expected_motion"]
        fig = self.base(8.6, 4.8, False)
        ax = self.axes(fig, [0.125, 0.155, 0.84, 0.80])
        n = np.geomspace(1500, 1.2e6, 50)
        ax.loglog(n, e0 * np.sqrt(n0 / n), color=BLUE, lw=2.4, zorder=3)
        ax.axhline(goal, color=ORANGE, lw=2, ls=(0, (5, 4)), zorder=2)
        for k, name, dx, dy, ha in ((n0, "here", 1.18, 1.10, "left"), (100 * n0, "rubin", 1.15, 1.22, "left")):
            ax.plot(k, e0 * np.sqrt(n0 / k), "o", ms=10, color=INK, mec="white", mew=1.4, zorder=5)
            ax.text(k * dx, e0 * np.sqrt(n0 / k) * dy, self.t[name], ha=ha, va="bottom", fontsize=12, color=INK, linespacing=1.15)
        ax.text(1600, goal * 0.93, self.t["our"], color=ORANGE, ha="left", va="top", fontsize=12)
        ax.set_xlim(1500, 1.2e6), ax.set_ylim(0.05, 2.2)
        ax.set_xticks([3e3, 1e4, 3e4, 1e5, 3e5, 1e6]), ax.set_yticks([0.05, 0.1, 0.2, 0.5, 1, 2]), ax.minorticks_off()
        self.ticks(ax.xaxis, self.big), self.ticks(ax.yaxis, lambda v: ("%g" % v).replace(".", "," if self.comma else "."))
        ax.set_xlabel(self.t["number"], labelpad=8), ax.set_ylabel(self.t["reach"], labelpad=8)
        self.save(fig, "future")

    def film(self):
        """The same kind of explosion, frame by frame, with the brightness of the real average curves."""
        fig = self.base(10, 4.7, True)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 10), ax.set_ylim(0, 4.7), ax.axis("off")
        days, x0, dx = np.arange(-20, 51, 10), 2.55, 0.985
        rng = np.random.default_rng(5)
        ax.scatter(rng.uniform(1.9, 9.8, 90), rng.uniform(0.75, 4.45, 90), s=rng.uniform(0.3, 3, 90), color=MIST, alpha=0.35, lw=0)
        glow = LinearSegmentedColormap.from_list("glow", [(1, 0.55, 0.25, 0), (1, 0.62, 0.30, 0.35), (1, 0.80, 0.45, 0.9), (1, 0.97, 0.88, 1)])
        g = np.linspace(-1, 1, 260)
        r = np.hypot(*np.meshgrid(g, g))
        for row, (k, label, color) in enumerate((("near", "near", SKY), ("middle", "mid", SUN), ("far", "far", EMBER))):
            y = 3.88 - 1.22 * row
            c = self.curves[self.curves.group == k]
            f = PchipInterpolator(c.day, c.brightness / c.brightness.max())
            ax.text(0.45, y, self.t[label], color=color, fontsize=11.5, va="center", linespacing=1.2)
            for i, day in enumerate(days):
                b = float(np.clip(f(day), 0, 1)) if day >= c.day.min() else 0.0
                x = x0 + i * dx
                if b > 0.02:
                    half = 0.60 * b ** 0.5
                    ax.imshow(np.exp(-(r / 0.36) ** 2) * (r < 1), extent=(x - half, x + half, y - half, y + half), cmap=glow, vmin=0, vmax=1, zorder=3)
                ax.text(x, y - 0.53, f"{100 * b:.0f}%" if day >= c.day.min() else "–", color=LIGHT if b >= 0.5 else MIST, fontsize=9.5, ha="center", va="center", zorder=5)
        for i, day in enumerate(days):
            ax.text(x0 + i * dx, 0.42, f"{self.t['days']} {self.num(day, 0, True)}", color=MIST, fontsize=10.5, ha="center", va="center")
        ax.set_xlim(0, 10), ax.set_ylim(0, 4.7), ax.set_aspect("auto")
        self.save(fig, "film")

    def waves(self):
        """Light and time stretched by the same amount (drawn for light that left 7 billion years ago)."""
        k = 1 + float(self.curves[self.curves.group == "far"].z.iloc[0])
        fig = self.base(10, 4.3, True)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 10), ax.set_ylim(0, 4.3), ax.axis("off")
        a, n, step = 2.35, 7, 0.60
        for y, w, color, label in ((3.10, step, SKY, "where"), (1.45, step * k, EMBER, "here2")):
            end = a + (n - 1) * w
            xx = np.linspace(a, end, 1500)
            ax.plot(xx, y + 0.30 * np.cos(2 * np.pi * (xx - a) / w), color=color, lw=2.6, solid_capstyle="round")
            for i in range(n):
                ax.plot([a + i * w] * 2, [y - 0.62, y - 0.45], color=LIGHT, lw=2)
            ax.plot([a, end], [y - 0.535] * 2, color=MIST, lw=0.8)
            ax.text(0.45, y, self.t[label], color=color, fontsize=12.5, va="center")
        for i in (0, n - 1):
            ax.plot([a + i * step, a + i * step * k], [2.42, 1.85], color="#3a4766", lw=1.2, ls=(0, (4, 3)))
        ax.text(a + (n - 1) * step + 0.25, 3.10, self.t["crest"], color=MIST, fontsize=11, va="center")
        ax.text(a + (n - 1) * step + 0.25, 2.565, self.t["ticks"], color=MIST, fontsize=11, va="center")
        end = a + (n - 1) * step * k
        ax.annotate("", (end, 0.60), (a, 0.60), arrowprops=dict(arrowstyle="<->", color=LIGHT, lw=1.4, shrinkA=0, shrinkB=0))
        ax.text((a + end) / 2, 0.44, self.t["times"], color=LIGHT, fontsize=12.5, ha="center", va="top")
        self.save(fig, "waves")

    def luck(self):
        """The real map among 2,000 maps made by chance."""
        v, real = np.load(os.path.join(tm.RES, "shuffles.npz"))["chi"], self.s["chi2_fields"]
        fig = self.base(8.6, 4.4, False)
        ax = self.axes(fig, [0.105, 0.165, 0.86, 0.79])
        bins = np.arange(0, 48.1, 2)
        h, _ = np.histogram(v, bins)
        mid = (bins[:-1] + bins[1:]) / 2
        ax.bar(mid, h, width=1.8, color=np.where(mid < real, "#a9c9f3", BLUE), zorder=3)
        ax.axvline(real, color=ORANGE, lw=2.4, zorder=4)
        top = h.max()
        ax.text(real + 0.7, top * 1.05, self.t["real"], color=ORANGE, fontsize=12.5, va="center")
        ax.text(29.5, top * 0.52, f"{100 * self.s['p_fields']:.0f}%", color=BLUE, fontsize=20, va="center")
        ax.text(0.8, top * 0.90, self.t["chance"], color="#4b7fc4", fontsize=12, ha="left", va="center", linespacing=1.2)
        ax.set_xlim(0, 48), ax.set_ylim(0, top * 1.12)
        self.ticks(ax.yaxis, lambda q: f"{q:.0f}")
        ax.set_xlabel(self.t["luck"], labelpad=8), ax.set_ylabel(self.t["many"], labelpad=8)
        self.save(fig, "luck")

    def draw(self):
        for f in (self.film, self.waves, self.luck, self.sky_map, self.same_explosion, self.stretch, self.by_direction, self.trap, self.future):
            f()
        print("Figures saved in", self.dir)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", choices=list(TEXT), default="en")
    Artist(ap.parse_args().lang).draw()
