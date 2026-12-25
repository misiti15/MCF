"""B11 shared definitions: 5-minute SPY / QQQ bars -> spike events. Nothing in this file reads a price after the trigger bar.
Bar label m = minute of the bar START (570 = 09:30). A bar's close is known at m+5. Educational only - not financial advice."""
import glob, os
import numpy as np, pandas as pd
DATA = os.environ.get("B11_DATA", "data"); HERE = os.path.dirname(os.path.abspath(__file__)); RES = HERE + "/../results"
FLAT = 950                      # last bar used: starts 15:50, closes 15:55
DISCOVERY = ("2025-04-07", "2026-04-02")          # the two mornings that prompted the question
# 13:00 closes. After-hours prints fill most of the 13:00-16:00 bars, so a bar count alone does not drop these days.
HALF = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29",
        "2019-12-24", "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03",
        "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
def bars(sym):
    d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{DATA}/{sym}_*.parquet"))], ignore_index=True)
    assert not ((d.date >= "2024-11-01") & (d.date <= "2025-02-28")).any()
    n = d.groupby("date").m.agg(["size", "max", "min"]); ok = n[(n["max"] >= 955) & (n["min"] == 570) & (n["size"] >= 76)].index
    d = d[d.date.isin(ok) & ~d.date.isin(HALF)]   # full sessions only
    return d.sort_values(["date", "m"]).reset_index(drop=True)
def wide(d, col):
    w = d.pivot(index="date", columns="m", values=col).reindex(columns=range(570, 960, 5))
    if col == "c": return w.ffill(axis=1)
    if col == "v": return w.fillna(0)
    c = d.pivot(index="date", columns="m", values="c").reindex(columns=range(570, 960, 5)).ffill(axis=1)
    return w.fillna(c.shift(1, axis=1))
def split(date): return np.where(date <= "2020-12-31", "FIT", np.where(date <= "2024-10-31", "CHECK", "RECENT"))
def events(sym, W, k, d=None, size=None):
    """First bar per session whose W-minute log move, started at 09:50 or later and finished by 12:00, is >= k x the usual
    move (RMS of the same-clock W-minute move over the prior 20 sessions),
    or, with size=, at least that log move. One event per session. No outcome is read."""
    d = bars(sym) if d is None else d; C = np.log(wide(d, "c")); n = W // 5
    mv = C - C.shift(n, axis=1); sig = np.sqrt((mv ** 2).rolling(20, min_periods=20).mean().shift(1))
    # the 20-session memory restarts after the locked gap
    gap = C.index >= "2025-03-01"; s2 = np.sqrt((mv[gap] ** 2).rolling(20, min_periods=20).mean().shift(1)); sig.loc[gap] = s2
    cols = [m for m in mv.columns if m + 5 >= 590 + W and m + 5 <= 720]     # window starts >= 09:50, bar closes <= 12:00
    z = (mv / sig)[cols]; hit = (z.abs() >= k) if size is None else (mv[cols].abs() >= size); rows = []
    for day in hit.index[hit.any(axis=1)]:
        m = hit.columns[hit.loc[day].values.argmax()]
        rows.append((sym, day, m, m + 5, int(np.sign(mv.at[day, m])), mv.at[day, m], z.at[day, m], sig.at[day, m]))
    e = pd.DataFrame(rows, columns="sym date m close_min dir move z sig".split()); e["W"], e["k"] = W, k; e["split"] = split(e.date.values) if len(e) else []
    return e
def shaky(spy):
    """P4 regime by session, from SPY: 1 = shaky, 0 = calm, NaN = not enough history. Prior sessions only; restarts after the gap.
    20-day average of (high - low) / open through yesterday, against the median of that average's last 250 values."""
    g = spy.groupby("date"); r = (g.h.max() - g.l.min()) / g.o.first(); out = []
    for x in (r[r.index < "2025-03-01"], r[r.index >= "2025-03-01"]):
        a = x.rolling(20).mean().shift(1); m = a.rolling(250).median(); out.append((a > m).astype(float).where(m.notna()))
    return pd.concat(out)
