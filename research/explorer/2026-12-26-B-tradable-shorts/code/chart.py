"""B13 chart: the 111 shorts by calendar year, before and after costs (mean of rule averages, tradable basis; rules with 30+ trades that year). Educational only - not financial advice."""
import matplotlib; matplotlib.use("Agg")
import numpy as np, pandas as pd, matplotlib.pyplot as plt, lib
d = pd.concat([lib.load("old", allow_old=True), lib.load("new")]); d = d[d.ok & d.trad & d.nx.notna()]; d["y"] = d.date.str[:4]; d["mg"] = d.m_g; R = []
for l, x in [("2021", d[d.y == "2021"]), ("2022", d[d.y == "2022"]), ("2023", d[d.y == "2023"]), ("2024\nto Sep", d[(d.date < "2024-10")& (d.y == "2024")]), ("2024 Oct\n+ 2025", d[(d.date >= "2024-10") & (d.y <= "2025")]), ("2026", d[d.y == "2026"])]:
    g = x.groupby("id"); k = g.size() >= 30; m = g[["nx_g", "nx", "mg"]].mean()[k].mean(); R.append((l, *m, int(k.sum()), len(x)))
t = pd.DataFrame(R, columns=["period", "before", "after", "avg_short_before", "rules", "n"]); print(t.round(3).to_string()); t.assign(period=t.period.str.replace("\n", " ")).round(4).to_csv(lib.RES / "chart_years.csv", index=False)
f, a = plt.subplots(figsize=(10, 5.2), dpi=160); x = np.arange(6); a.axvspan(3.5, 5.6, color="#eef1f5", zorder=0)
for j, (c, col, lab) in enumerate((("before", "#2a6fbb", "Before costs"), ("after", "#d1602b", "After costs"))):
    b = a.bar(x + (j - .5) * .38, t[c], .36, color=col, label=lab, zorder=2)
    for r, v in zip(b, t[c]): a.text(r.get_x() + .18, v + (.006 if v >= 0 else -.006), f"{v:+.2f}", ha="center", va="bottom" if v >= 0 else "top", fontsize=9, color="#333")
a.plot(x - .19, t.avg_short_before, "D", ms=6, mfc="white", mec="#111", label="Average stock shorted at the same minutes, before costs", zorder=3)
a.axhline(0, color="#444", lw=1); a.set_xticks(x, t.period); a.set_ylabel("Average R per trade"); a.set_ylim(-.23, .27); a.text(1.5, .243, "Years they were not picked on", ha="center", fontsize=10, color="#555"); a.text(4.55, .243, "Years they were picked on", ha="center", fontsize=10, color="#555")
a.set_title("The 111 pool shorts only made money in the years they were picked on", loc="left", fontsize=13, weight="bold"); a.spines[["top", "right"]].set_visible(False); a.legend(frameon=False, fontsize=9, loc="lower right", ncol=3, bbox_to_anchor=(1, -.24))
f.text(.01, .005, "One-off 5-minute simulator (E4, B13). Easy-to-borrow stocks, next-minute fill, rules weighted equally. Educational only, not financial advice.", fontsize=7.5, color="#666"); f.tight_layout(rect=(0, .02, 1, 1)); f.savefig("../charts/by_year.png")
