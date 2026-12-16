"""Revision 9 figures: capacity curves (Fig 4), MNAR sensitivity (Fig 5), MNAR heatmaps (Fig S2),
capacity contrasts with pointwise and simultaneous bands (Fig S3). Palette validated with the dataviz validator
(light surface, all pairs): #257de0, #e8682a, #159a8a, #9b4f96; line style is used as secondary encoding."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.ticker
from matplotlib.colors import TwoSlopeNorm, LinearSegmentedColormap
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
COL = {"Age 12-35 months": "#257de0", "Household food insecurity": "#e8682a", "Age 12-35 months, then food insecurity": "#159a8a",
       "Income below poverty": "#9b4f96", "Random selection": "#8a8a8a"}
LS = {"Age 12-35 months": "-", "Household food insecurity": "-", "Age 12-35 months, then food insecurity": (0, (4, 2)),
      "Income below poverty": (0, (1, 1.5)), "Random selection": (0, (6, 3))}
LAB = {"Age 12-35 months": "Age 12–35 months", "Household food insecurity": "Household food insecurity",
       "Age 12-35 months, then food insecurity": "Age 12–35 months, then food insecurity",
       "Income below poverty": "Income below poverty", "Random selection": "Random selection"}
def style(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color("#cccccc")
    ax.tick_params(colors=INK2, labelsize=8); ax.grid(color=GRID, lw=0.6, zorder=0)
C = json.load(open("results/capacity.json")); cp = np.array(C["caps_point"]) * 100; cb = np.array(C["caps_boot"]) * 100
# ---------------- Fig 4
fig, axs = plt.subplots(1, 3, figsize=(11, 3.9), sharey=True)
TT = {"WHO": "(a) WHO ferritin cutoffs", "AAP": "(b) Ferritin ≤20 µg/L (AAP 2026)", "TBI": "(c) Total body iron <0 mg/kg"}
for ax, t in zip(axs, ["WHO", "AAP", "TBI"]):
    for r in ["Random selection", "Income below poverty", "Household food insecurity", "Age 12-35 months, then food insecurity", "Age 12-35 months"]:
        y = C["curves_point_1pct"][f"exam|{t}|{r}"]
        ax.plot(np.r_[0, cp], np.r_[0, y], color=COL[r], ls=LS[r], lw=2 if r in ("Age 12-35 months", "Household food insecurity") else 1.6, label=LAB[r], zorder=3)
        if r in ("Age 12-35 months", "Household food insecurity"):
            b = C["curves_boot_5pct"][f"exam|{t}|{r}"]; ax.fill_between(np.r_[0, cb], np.r_[0, b["lo"]], np.r_[0, b["hi"]], color=COL[r], alpha=0.15, lw=0, zorder=2)
    for share, r in [(C["flagged_share_pct"]["exam"]["age 12-35 months"], "Age 12-35 months"), (C["flagged_share_pct"]["exam"]["food insecurity"], "Household food insecurity")]:
        ax.axvline(share, color=COL[r], lw=0.8, ls=":", zorder=1)
    ax.axvline(25, color="#bbbbbb", lw=0.8, zorder=1); ax.text(25.8, 3, "25%", fontsize=7, color=INK2)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.set_title(TT[t], loc="left", fontsize=9.5, color=INK); style(ax)
    ax.set_xlabel("Screening capacity (% of children tested)", color=INK2)
axs[0].set_ylabel("Iron-deficient children identified (%)", color=INK2)
axs[0].text(C["flagged_share_pct"]["exam"]["age 12-35 months"] + 1, 8, "all 12–35-month-olds\ntested", fontsize=6.8, color=COL["Age 12-35 months"])
axs[0].text(C["flagged_share_pct"]["exam"]["food insecurity"] - 1, 70, "all food-insecure\nchildren tested", fontsize=6.8, color=COL["Household food insecurity"], ha="right")
h, l = axs[0].get_legend_handles_labels(); order = [4, 3, 2, 1, 0]
fig.legend([h[i] for i in order], [l[i] for i in order], loc="upper center", ncol=5, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.03))
fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig("results/fig4_capacity.png", dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.1); plt.close(fig)
# ---------------- Fig 5
O = json.load(open("results/mnar.json")); BIG = O["benchmark_strongest_measured_predictor"]["abs_logOR"]
SC = [("S1 all nonrespondents", "All nonrespondents", "#8a8a8a", (0, (6, 3))), ("S2 food-insecure nonrespondents only", "Food-insecure nonrespondents only", "#e8682a", "-"),
      ("S3 food-secure nonrespondents only", "Food-secure nonrespondents only", "#257de0", "-")]
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.9))
for ax in (a, b):
    ax.axvspan(-BIG, BIG, color="#f2f2f2", zorder=0); ax.axvspan(-np.log(1.5), np.log(1.5), color="#e4e4e4", zorder=0)
for key, lab, col, ls in SC:
    rows = O["bootstrap_lines"][key]; d = np.array([r["delta"] for r in rows])
    for ax, k, sc in [(a, "OR", 1), (b, "age_minus_fi", 100)]:
        v = np.array([r[k] for r in rows]) * sc
        ax.fill_between(d, v[:, 1], v[:, 2], color=col, alpha=0.13, lw=0, zorder=1); ax.plot(d, v[:, 0], color=col, ls=ls, lw=1.8, label=lab, zorder=3)
a.set_yscale("log"); a.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); a.set_yticks([0.25, 0.5, 1, 2, 3]); a.set_yticklabels(["0.25", "0.5", "1", "2", "3"]); a.set_ylim(0.15, 3.2); a.axhline(1, color=INK2, lw=0.9)
a.set_ylabel("Adjusted OR, food insecurity (Model C)", color=INK2); a.set_title("(a) Food insecurity–iron deficiency odds ratio", loc="left", fontsize=9.5, color=INK)
b.axhline(0, color=INK2, lw=0.9); b.axhline(2, color=INK2, lw=0.8, ls=(0, (3, 2))); b.text(-1.95, 2.6, "2-point threshold", fontsize=7, color=INK2)
b.set_ylabel("Age 12–35 months minus food insecurity,\ncases found at 25% capacity (points)", color=INK2)
b.set_title("(b) Advantage of age-based over food-insecurity targeting", loc="left", fontsize=9.5, color=INK)
for ax in (a, b):
    style(ax); ax.set_xlim(-2, 2); ax.set_xlabel("δ: log-odds of iron deficiency, nonrespondents vs comparable respondents", color=INK2)
    ax.text(0, 0.02, "|δ| ≤ 0.41", transform=ax.get_xaxis_transform(), ha="center", fontsize=6.8, color=INK2)
    ax.text((np.log(1.5) + BIG) / 2, 0.02, "≤ 0.83", transform=ax.get_xaxis_transform(), ha="center", fontsize=6.8, color=INK2)
    ax.text(1.45, 0.02, "> 0.83", transform=ax.get_xaxis_transform(), ha="center", fontsize=6.8, color=INK2)
h, l = a.get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.03))
fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig("results/fig5_mnar.png", dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.1); plt.close(fig)
# ---------------- Fig S2 heatmaps (S4)
H = np.array(O["heatmaps"]["S4 (delta_FS, delta_FI)"]); g = np.unique(H[:, 0]); n = len(g)
ORg = H[:, 2].reshape(n, n); AFg = 100 * H[:, 4].reshape(n, n)       # rows = delta_FS, cols = delta_FI
div = LinearSegmentedColormap.from_list("d", ["#257de0", "#f5f5f5", "#e8682a"])
fig, axs = plt.subplots(1, 2, figsize=(10, 4.2))
for ax, Z, ttl, norm, lev, cl in [(axs[0], np.log(ORg), "(a) Adjusted OR, food insecurity", TwoSlopeNorm(0, -2, 2), [0], "OR = 1"),
                                  (axs[1], AFg, "(b) Age minus food insecurity at 25% capacity (points)", TwoSlopeNorm(0, -25, 35), [0, 2], "0 and 2 points")]:
    im = ax.pcolormesh(g, g, Z, cmap=div, norm=norm, shading="nearest")
    cs = ax.contour(g, g, Z, levels=lev, colors=INK, linewidths=1.1); ax.clabel(cs, fmt={lv: (("OR=1" if ax is axs[0] else f"{lv:g} pts")) for lv in lev}, fontsize=7)
    ax.plot([-BIG, BIG, BIG, -BIG, -BIG], [-BIG, -BIG, BIG, BIG, -BIG], color=INK, lw=0.8, ls=(0, (3, 2)))
    ax.set_xlabel("δ for food-insecure nonrespondents", color=INK2); ax.set_ylabel("δ for food-secure nonrespondents", color=INK2)
    ax.set_title(ttl, loc="left", fontsize=9.5, color=INK); ax.tick_params(colors=INK2, labelsize=8)
    cb_ = fig.colorbar(im, ax=ax, fraction=0.045)
    if ax is axs[0]: cb_.set_ticks(np.log([0.25, 0.5, 1, 2, 4])); cb_.set_ticklabels(["0.25", "0.5", "1", "2", "4"])
    cb_.ax.tick_params(labelsize=7.5, colors=INK2)
fig.text(0.01, -0.02, "Dashed box: every δ no larger than the strongest measured predictor (|δ| ≤ 0.83). Point estimates; intervals in Table S20.", fontsize=7.5, color=INK2)
fig.tight_layout(); fig.savefig("results/figS2_mnar_heatmap.png", dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.12); plt.close(fig)
# ---------------- Fig S3 contrasts with pointwise and simultaneous bands
fig, axs = plt.subplots(1, 2, figsize=(10, 3.6), sharey=False)
for ax, key, ttl, col in [(axs[0], "Age 12-35 months minus Household food insecurity", "(a) Age 12–35 months minus food insecurity", "#257de0"),
                          (axs[1], "Household food insecurity minus Random selection", "(b) Food insecurity minus random selection", "#e8682a")]:
    for wl, ls in [("exam", "-"), ("ipw", (0, (4, 2)))]:
        c = C["contrasts"][f"{wl}|WHO|{key}"]; m = (cb > 0) & (cb < 100)
        ax.fill_between(cb[m], np.array(c["sim_lo"])[m], np.array(c["sim_hi"])[m], color=col, alpha=0.10 if wl == "exam" else 0, lw=0)
        ax.fill_between(cb[m], np.array(c["lo"])[m], np.array(c["hi"])[m], color=col, alpha=0.22 if wl == "exam" else 0, lw=0)
        if wl == "ipw":
            ax.plot(cb[m], np.array(c["sim_lo"])[m], color=col, lw=0.6, ls=":"); ax.plot(cb[m], np.array(c["sim_hi"])[m], color=col, lw=0.6, ls=":")
        ax.plot(cb[m], np.array(c["est"])[m], color=col if wl == "exam" else INK, ls=ls, lw=1.8, label="Exam weights (pointwise and simultaneous 95% bands shaded)" if wl == "exam" else "Nonresponse weights (simultaneous band dotted)")
    ax.axhline(0, color=INK2, lw=0.9); ax.set_xlim(5, 95); style(ax); ax.set_title(ttl, loc="left", fontsize=9.5, color=INK)
    ax.set_xlabel("Screening capacity (% of children tested)", color=INK2); ax.set_ylabel("Difference in cases found (points)", color=INK2)
h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=2, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.04))
fig.tight_layout(rect=(0, 0, 1, 0.92)); fig.savefig("results/figS3_capacity_contrasts.png", dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.1); plt.close(fig)
print("figures written")
