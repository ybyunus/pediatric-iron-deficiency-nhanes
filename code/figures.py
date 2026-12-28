import re, pandas as pd, numpy as np, matplotlib, matplotlib.ticker
matplotlib.use("Agg"); import matplotlib.pyplot as plt
BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
T = pd.read_csv("results/sensitivity_FI.csv")
rows = []
for _, r in T.iterrows():
    v = next(x for x in [r.get("food_insecure"), r.get("fi_any"), r.get("fi_vlow"), r.get("fi_adult")] if isinstance(x, str))
    m = re.match(r"([\d.]+) \(([\d.]+)-([\d.]+)\)", v); rows.append((r.analysis, int(r.n), *map(float, m.groups())))
F = pd.DataFrame(rows, columns=["label", "n", "or", "lo", "hi"])
lab = {"Main (Model C): WHO ferritin cutoffs, harmonized": "Main analysis (WHO ferritin cutoffs)", "Ferritin <12 ug/L at all ages": "Ferritin <12 µg/L at all ages",
       "Ferritin <15 ug/L at all ages": "Ferritin <15 µg/L at all ages", "Ferritin <=20 ug/L (AAP 2026)": "Ferritin ≤20 µg/L (AAP 2026)",
       "Total body iron <0 mg/kg": "Total body iron <0 mg/kg", "Unharmonized ferritin": "Ferritin not assay-harmonized",
       "BRINDA CRP-adjusted ferritin, all children": "Inflammation-adjusted ferritin (BRINDA)", "Keep children with CRP >5 (unadjusted ferritin)": "Children with CRP >5 mg/L kept",
       "Only children with measured CRP": "Only children with measured CRP",
       "Nonresponse-adjusted weights": "Blood-draw nonresponse weights", "Missing income as a category": "Missing income kept as a category",
       "FI including marginal security": "Food insecurity incl. marginal security", "Very low food security only": "Very low food security only",
       "Adult food security scale, 2005-2020": "Adult food security scale, 2005–2020", "Adult food security scale, all six cycles": "Adult scale, all six cycles (2005–2023)",
       "Excluding supplement users or anemia treatment": "Excluding supplement users or anemia treatment",
       "Ages 12-35 months": "Ages 12–35 months only", "Income below 185% of poverty": "Income <185% of poverty only",
       "Outcome: anemia (WHO 2024)": "Outcome: anemia (WHO 2024 cutoffs)", "Outcome: iron deficiency anemia": "Outcome: iron deficiency anemia"}
F["label"] = F.label.map(lab)
fig, ax = plt.subplots(figsize=(8.2, 7.4), dpi=220)
isout = F.label.str.startswith("Outcome:").values
y = np.arange(len(F), dtype=float)[::-1]; y[isout] -= 1.0                     # gap before alternative outcomes
ax.axvline(1, color=INK2, lw=1)
for yi, (_, r) in zip(y, F.iterrows()):
    main = yi == y.max()
    ax.plot([r.lo, r.hi], [yi, yi], color=BLUE, lw=2, solid_capstyle="round")
    ax.plot(r["or"], yi, "s" if main else "o", ms=9 if main else 7, color=BLUE if not main else "#0e3d7e", mec="white", mew=1.5, zorder=3)
    ax.text(3.25, yi, f"{r['or']:.2f} ({r.lo:.2f}–{r.hi:.2f})", va="center", fontsize=8, color=INK)
ax.set_yticks(y); ax.set_yticklabels([l.replace("Outcome: ", "")[0].upper() + l.replace("Outcome: ", "")[1:] for l in F.label], fontsize=8.5, color=INK)
ax.text(-0.02, y[~isout].min() - 1.0, "Alternative outcomes", fontsize=8.5, color=INK2, style="italic", va="center", ha="right", transform=ax.get_yaxis_transform())
ax.set_xscale("log"); ax.set_xlim(0.15, 3.2); ax.set_xticks([0.2, 0.5, 1, 2]); ax.set_xticklabels(["0.2", "0.5", "1", "2"]); ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
ax.set_xlabel("Adjusted odds ratio for household food insecurity (log scale)", color=INK2, fontsize=9)
ax.text(0.16, y.min() - 1.6, "← lower iron deficiency odds", fontsize=7.5, color=INK2); ax.text(1.08, y.min() - 1.6, "higher odds →", fontsize=7.5, color=INK2)
ax.set_ylim(y.min() - 2, y.max() + 1.0)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", colors=INK2, labelsize=8); ax.grid(axis="x", color=GRID, lw=0.7)
ax.set_title("Household food insecurity and iron deficiency in U.S. children aged 1–5, NHANES", loc="left", fontsize=10, color=INK)
fig.tight_layout(); fig.savefig("results/fig2_forest.png", facecolor="white", bbox_inches="tight", pad_inches=0.15)

# Figure 1: sample flow
fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=220); ax.set_axis_off(); ax.set_xlim(0, 10.3); ax.set_ylim(0, 10)
boxes = [(8.8, "Examined children aged 1–5 years\nNHANES 2005–2010 and 2015–2023 (6 cycles)\nn = 7,150"),
         (6.2, "Ferritin and hemoglobin measured\nn = 4,074"),
         (3.6, "Analytic sample (prevalence estimates)\nn = 3,851"),
         (1.0, "Association analyses, 2005–2020\ncomplete covariates: n = 3,302")]
side = [(7.5, "No blood specimen or missing\nferritin or hemoglobin: n = 3,076"), (4.9, "C-reactive protein >5 mg/L: n = 223\n(CRP not measured: n = 868, retained)"),
        (2.3, "2021–23, household food security\nscale not released: n = 243;\nmissing covariates: n = 306")]
for yb, txt in boxes:
    ax.add_patch(plt.Rectangle((0.6, yb - 0.85), 5.0, 1.7, fc="#e8f1fc", ec=BLUE, lw=1.2)); ax.text(3.1, yb, txt, ha="center", va="center", fontsize=8.5, color=INK)
for (yb, _), (yn, _) in zip(boxes[:-1], boxes[1:]):
    ax.annotate("", xy=(3.1, yn + 0.88), xytext=(3.1, yb - 0.88), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1))
for ys, txt in side:
    ax.annotate("", xy=(6.3, ys), xytext=(3.1, ys), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1))
    ax.add_patch(plt.Rectangle((6.3, ys - 0.75), 3.9, 1.5, fc="white", ec="#bbbbbb", lw=1)); ax.text(8.25, ys, txt, ha="center", va="center", fontsize=7.8, color=INK)
fig.savefig("results/fig1_flow.png", facecolor="white", bbox_inches="tight", pad_inches=0.1)
