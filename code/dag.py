import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
INK, INK2, BLUE, ORANGE, GRAY = "#191919", "#666666", "#257de0", "#f47230", "#999999"
N = {"SES": (1.6, 5.4, "Income, race/ethnicity,\nsex, survey cycle", INK2), "AGE": (5.0, 5.4, "Child age", INK2), "INS": (8.4, 5.4, "Health insurance", INK2),
     "FI": (1.6, 3.2, "Household\nfood insecurity", BLUE), "ID": (8.4, 3.2, "Iron deficiency", BLUE),
     "WIC": (5.0, 2.0, "Household WIC receipt", ORANGE), "DIET": (5.0, 0.6, "Diet (milk, iron,\ncereal, meat)", ORANGE),
     "U": (8.4, 0.6, "Unmeasured: infant feeding,\nbirth iron stores, infection", GRAY)}
fig, ax = plt.subplots(figsize=(9, 5.6), dpi=220); ax.set_xlim(0, 10); ax.set_ylim(-0.95, 6.1); ax.axis("off")
P = {}
for k, (x, y, t, c) in N.items():
    p = FancyBboxPatch((x - 1.2, y - 0.42), 2.4, 0.84, boxstyle="round,pad=0.03", fc="white", ec=c, lw=1.4, ls="--" if k == "U" else "-", zorder=2)
    ax.add_patch(p); P[k] = p; ax.text(x, y, t, ha="center", va="center", fontsize=8.3, color=INK, zorder=3)
def arr(a, b, col=INK2, ls="-", rad=0.0):
    ax.annotate("", xy=N[b][:2], xytext=N[a][:2], zorder=1,
                arrowprops=dict(arrowstyle="-|>", color=col, lw=1.2, ls=ls, patchA=P[a], patchB=P[b], shrinkA=2, shrinkB=2, connectionstyle=f"arc3,rad={rad}"))
arr("SES", "FI"); arr("SES", "ID"); arr("SES", "WIC"); arr("AGE", "ID"); arr("AGE", "WIC"); arr("INS", "ID")
arr("FI", "ID", BLUE); arr("FI", "WIC", ORANGE); arr("WIC", "ID", ORANGE); arr("FI", "DIET", ORANGE); arr("WIC", "DIET", ORANGE); arr("DIET", "ID", ORANGE)
arr("U", "ID", GRAY, "--")
ax.text(0.0, -0.85, "Gray: confounders. Income, race/ethnicity, sex, cycle and age were adjusted in all models; insurance only in Model C\nand the insurance adjustment set. Orange: possible mediators (WIC adjusted in Model C only; diet in explanatory models).\nDashed: unmeasured factors, addressed with E-values.", fontsize=7.2, color=INK2, va="bottom")
fig.savefig("results/figS1_dag.png", facecolor="white", bbox_inches="tight", pad_inches=0.1)
