"""Shared helper: expected case capture at a fixed screening capacity."""
import pandas as pd

def capture(score, w, y, cap):
    """Expected weighted share of cases found when screening exactly `cap` of the weighted population in rule order;
    the boundary group is screened in proportion to the remaining capacity (equivalent to random filling of ties)."""
    s = pd.DataFrame({"s": score, "w": w, "wy": w * y}).groupby("s").sum().sort_index(ascending=False)
    left, found = cap * w.sum(), 0.0
    for _, g in s.iterrows():
        take = min(1.0, left / g.w) if g.w > 0 else 0.0; found += take * g.wy; left -= take * g.w
        if left <= 1e-9: break
    return found / (w * y).sum()
