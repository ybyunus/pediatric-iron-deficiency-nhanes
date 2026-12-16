"""Figure 2: prevalence by age (A) and by survey cycle, unharmonized vs harmonized ferritin (B)."""
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, "code"); from survey import svy_mean, tq
D = pd.read_csv("data/nhanes_analytic.csv")
BLUE, LIGHT, ORANGE, INK, INK2, GRID = "#257de0", "#9dc8f7", "#f47230", "#191919", "#666666", "#e6e6e6"
def est(df, col):
    p, se, n = svy_mean(df[col], df.w, df.strata, df.psu); return 100 * p, 100 * max(p - tq() * se, 0), 100 * (p + tq() * se)
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.3), dpi=220, gridspec_kw={"width_ratios": [1, 1.6]})
ages = [("1y", "12–23"), ("2y", "24–35"), ("3-5y", "36–71")]
vals = [est(D[D.age_grp == g], "ID") for g, _ in ages]
x = np.arange(3)
a.bar(x, [v[0] for v in vals], width=0.55, color=[BLUE, BLUE, LIGHT], zorder=2)
a.errorbar(x, [v[0] for v in vals], yerr=[[v[0] - v[1] for v in vals], [v[2] - v[0] for v in vals]], fmt="none", ecolor=INK, capsize=4, lw=1.2, zorder=3)
for xi, v in zip(x, vals): a.text(xi, v[2] + 0.4, f"{v[0]:.1f}%", ha="center", fontsize=9, color=INK)
a.set_xticks(x); a.set_xticklabels([l for _, l in ages]); a.set_xlabel("Age (months)", color=INK2, fontsize=9)
a.set_ylabel("Iron deficiency, % (95% CI)", color=INK2, fontsize=9); a.set_ylim(0, 16)
a.set_title("(a) By age", loc="left", fontsize=10.5, color=INK)
cyc = ["2005-06", "2007-08", "2009-10", "2015-16", "2017-20", "2021-23"]
lab = ["2005–06", "2007–08", "2009–10", "2015–16", "2017–20", "2021–23"]
raw = [est(D[D.cycle == c], "ID_raw") for c in cyc]; har = [est(D[D.cycle == c], "ID") for c in cyc]
xc = np.arange(6)
for vals_, col, off, name, mk in [(raw, ORANGE, -0.12, "Ferritin as reported (not harmonized)", "o"), (har, BLUE, 0.12, "Ferritin harmonized across assays", "s")]:
    b.errorbar(xc + off, [v[0] for v in vals_], yerr=[[v[0] - v[1] for v in vals_], [v[2] - v[0] for v in vals_]], fmt=mk, color=col, ecolor=col,
               elinewidth=1, capsize=3, ms=7, mec="white", mew=1.2, label=name, zorder=3)
    for seg in (slice(0, 3), slice(3, 6)):
        b.plot((xc + off)[seg], [v[0] for v in vals_][seg], color=col, lw=1.6, zorder=2)
b.axvspan(-0.5, 1.5, color="#f5f5f5", zorder=0); b.axvspan(1.5, 2.5, color="#fafafa", zorder=0)
for xi, t in [(0.5, "Hitachi 912"), (2, "Elecsys E170"), (4, "E170 / Cobas e601")]: b.text(xi, 15.2, t, ha="center", fontsize=7.5, color=INK2)
b.axvline(2.5, color="#bbbbbb", lw=0.8, ls=":")
b.set_xticks(xc); b.set_xticklabels(lab, fontsize=8.5); b.set_ylim(0, 16); b.set_xlim(-0.5, 5.5)
b.set_xlabel("NHANES cycle (no ferritin released for 2011–2014)", color=INK2, fontsize=9)
b.set_title("(b) By survey cycle, before and after assay harmonization", loc="left", fontsize=10.5, color=INK)
b.legend(frameon=False, fontsize=8.5, loc="upper right", bbox_to_anchor=(1, 0.93))
for ax in (a, b):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color("#cccccc")
    ax.tick_params(colors=INK2, labelsize=8.5); ax.grid(axis="y", color=GRID, lw=0.7, zorder=0)
fig.tight_layout(); fig.savefig("results/fig2_prevalence.png", facecolor="white", bbox_inches="tight", pad_inches=0.12)
print([round(v[0], 1) for v in raw], [round(v[0], 1) for v in har])
