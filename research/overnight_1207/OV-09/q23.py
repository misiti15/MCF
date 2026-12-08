"""OV-09 Q2 (live shorts in recently flipping names), Q3 (ETB block stability, what-if run) and Q1b (blocked vs taken,
same setup-day). Educational only - not financial advice. Inputs in $OV_SCRATCH (extract.py, universe_hist, names)."""
import json
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(os.environ["OV_SCRATCH"])
REPO = Path(__file__).resolve().parents[3]
live = pd.read_parquet(OUT / "live.parquet")
wi = pd.read_parquet(OUT / "whatif.parquet")
u = pd.read_parquet(OUT / "universe_hist.parquet")
u["snap"] = u["built_at"].str[:10]
names = pd.read_parquet(OUT / "names.parquet").set_index("symbol")["name"]
ETF_RX = re.compile(r"ETF|ETN|Trust|Fund|ProShares|Direxion|Leveraged|2X|3X|Ultra|Bull|Bear|Daily|Shares|iShares|SPDR",
                    re.I)
for df in (live, wi):
    assert not ((df.date >= "2024-11-01") & (df.date <= "2025-02-28")).any()


def is_etf(s):
    n = names.get(s)
    return None if n is None or pd.isna(n) else bool(ETF_RX.search(str(n)))


def dstats(per: pd.Series, sign=1.0) -> dict:
    """per-day series -> totals, day t, share, best-day share (of the signed total), w/o best / top-2 days."""
    s = per * sign
    tot = s.sum()
    t = s.mean() / (s.std(ddof=1) / np.sqrt(len(s))) if len(s) > 2 and s.std(ddof=1) > 0 else None
    best = s.max()
    return {"days": int(len(s)), "total": round(float(per.sum()), 1), "day_t": round(float(t * sign), 2) if t else None,
            "best_day_share": round(float(best / tot), 3) if tot > 0 else None,
            "total_wo_best_day": round(float((s.sum() - best) * sign), 1),
            "total_wo_top2_days": round(float((s.sum() - s.nlargest(2).sum()) * sign), 1)}


def net(w):
    R = (w.entry - w.stop).abs()
    cps = (0.01 + w.entry * 1e-4) + np.where(w.exit_reason == "target", 0.0, 0.01 + w.exit * 1e-4) \
        + np.where(w.exit_reason == "stop", 0.02, 0.0)
    return w.r_multiple - np.where(R > 0, cps / R, 0.0)


res = {}
# ------------------------------------------------------------------ Q3: ETB block, what-if run, per session
e = wi[wi.why == "not shortable/ETB"].copy()
e["net"] = net(e)
e = e[np.isfinite(e.net)]
raw_n = len(e)
e = e.sort_values("signal_time").drop_duplicates(["strategy", "symbol", "date"])      # first signal per setup/symbol/day
e["etf"] = e.symbol.map(is_etf)
per = e.groupby("date")["net"].sum()
q3 = {"raw_rows": raw_n, "first_per_setup_symbol_day": int(len(e)), "symbols": int(e.symbol.nunique()),
      "gross_r": round(float(e.r_multiple.sum()), 1), "net_r": round(float(e.net.sum()), 1),
      "avg_net_r": round(float(e.net.mean()), 4), "win_rate": round(float((e.net > 0).mean()), 3),
      "sessions_saved_share": round(float((per < 0).mean()), 3), "sessions": int(len(per)),
      "saved": dstats(per, sign=-1.0)}
q3["by_side_type"] = {k: {"n": int(len(g)), "net_r": round(float(g.net.sum()), 1), "avg": round(float(g.net.mean()), 4)}
                      for k, g in e.groupby(e.etf.map({True: "etf_like", False: "stock", None: "unknown"}))}
q3["by_account"] = {a: {"n": int(len(g)), "net_r": round(float(g.net.sum()), 1), "avg": round(float(g.net.mean()), 4),
                        "sessions_saved_share": round(float((g.groupby("date").net.sum() < 0).mean()), 2)}
                    for a, g in e.groupby("account")}
q3["by_exit"] = {k: int(v) for k, v in e.exit_reason.value_counts().items()}
q3["top_symbols"] = {s: round(float(v), 1) for s, v in e.groupby("symbol").net.sum().nsmallest(8).items()}
q3["top_setups"] = {s: round(float(v), 1) for s, v in e.groupby("strategy").net.sum().nsmallest(6).items()}
q3["worst_for_block_setups"] = {s: round(float(v), 1) for s, v in e.groupby("strategy").net.sum().nlargest(4).items()}
q3["pre_u9_vs_post"] = {k: {"n": int(len(g)), "net_r": round(float(g.net.sum()), 1), "avg": round(float(g.net.mean()), 4)}
                        for k, g in e.groupby(np.where(e.date < "2026-11-19", "before_11-19", "from_11-19"))}
weeks = e.assign(wk=pd.to_datetime(e.date).dt.to_period("W").astype(str)).groupby("wk").net.sum()
q3["by_week_net_r"] = {k: round(float(v), 1) for k, v in weeks.items()}
q3["per_session_net_r"] = {k: round(float(v), 1) for k, v in per.items()}
# audit windows as audited
aud = {}
for f in sorted((REPO / "research/ops").glob("blocked1*_results.json")):
    d = json.loads(f.read_text())
    n = g = nt = 0
    for acct, cl in (d.get("skips") or {}).items():
        v = (cl or {}).get("not shortable/ETB")
        if v:
            n += v.get("n", 0); g += v.get("gross") or 0; nt += v.get("net") or 0
    aud[f.stem.replace("_results", "")] = {"days": d.get("days"), "n": n, "gross": round(g, 1), "net": round(nt, 1),
                                           "priced": n > 0}
q3["audit_windows"] = aud
pw = [v["net"] for v in aud.values() if v["priced"]]
q3["audit_windows_summary"] = {"priced_windows": len(pw), "windows_saved": int(sum(x < 0 for x in pw)),
                               "net_total": round(sum(pw), 1),
                               "largest_window_share_of_saved": round(min(pw) / sum(x for x in pw if x < 0), 3)}
res["Q3"] = q3

# ------------------------------------------------------------------ Q1b: blocked vs taken, same setup-day
lv = live.copy()
lv["key"] = lv.strategy + "|" + lv.date
e["key"] = e.strategy + "|" + e.date
both = sorted(set(lv[lv.side == -1].key) & set(e.key))
b1 = e[e.key.isin(both)]
l1 = lv[(lv.side == -1) & lv.key.isin(both)]
dd = (b1.groupby("date").r_multiple.mean() - l1.groupby("date").r_multiple.mean()).dropna()
res["Q1b"] = {"setup_days": len(both), "blocked_n": int(len(b1)), "taken_n": int(len(l1)),
              "blocked_gross_avg": round(float(b1.r_multiple.mean()), 4),
              "taken_gross_avg_live_fills": round(float(l1.r_multiple.mean()), 4),
              "taken_lr8_avg": round(float(l1.r_lr8.mean()), 4),
              "daily_diff_mean": round(float(dd.mean()), 4),
              "day_t": round(float(dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd)))), 2), "days": int(len(dd)),
              "blocked_etf_like_share": round(float(b1.etf.fillna(False).mean()), 3),
              "engines": "blocked = what-if engine (bar-based fills), taken = live paper fills - different engines"}

# ------------------------------------------------------------------ Q2: live shorts in recently flipping names
flag = u.pivot_table(index="symbol", columns="snap", values="easy_to_borrow", aggfunc="first")
snaps = list(flag.columns)
lv = live[live.side == -1].copy()
lv["setup_mean"] = lv.groupby("strategy").r_lr8.transform("mean")
lv["dm"] = lv.r_lr8 - lv.setup_mean
q2 = []
for N in (5, 10):
    chg = {}
    for i, sd in enumerate(snaps):
        win = flag[snaps[max(0, i - N + 1): i + 1]]
        chg[sd] = (win.nunique(axis=1, dropna=True) > 1)
    def flagged(sym, day):
        prior = [s for s in snaps if s <= day]
        if not prior:
            return np.nan
        c = chg[prior[-1]]
        return bool(c.get(sym, False))
    lv[f"f{N}"] = [flagged(s, d) for s, d in zip(lv.symbol, lv.date)]
    x = lv[lv[f"f{N}"].notna()]
    fl, nf = x[x[f"f{N}"] == True], x[x[f"f{N}"] == False]     # noqa: E712
    per = (fl.groupby("date").dm.mean() - nf.groupby("date").dm.mean()).dropna()
    t = per.mean() / (per.std(ddof=1) / np.sqrt(len(per)))
    q2.append({"N": N, "flagged_n": int(len(fl)), "unflagged_n": int(len(nf)),
               "flagged_avg_lr8": round(float(fl.r_lr8.mean()), 4), "unflagged_avg_lr8": round(float(nf.r_lr8.mean()), 4),
               "within_setup_effect": round(float(fl.dm.mean() - nf.dm.mean()), 4), "day_t": round(float(t), 2),
               "days": int(len(per)), "days_positive_share": round(float((per > 0).mean()), 2),
               "effect_wo_best_day": round(float(per.drop(per.abs().idxmax()).mean()), 4),
               "effect_wo_top2_days": round(float(per.drop(per.abs().nlargest(2).index).mean()), 4),
               "flagged_setups": int(fl.strategy.nunique())})
# sanity: longs
lg = live[live.side == 1].copy()
lg["dm"] = lg.r_lr8 - lg.groupby("strategy").r_lr8.transform("mean")
lg["f5"] = [(lambda p: bool(chg[p[-1]].get(s, False)) if p else np.nan)([q for q in snaps if q <= d])
            for s, d in zip(lg.symbol, lg.date)]
res["Q2"] = {"configs": q2, "longs_sanity_N10": {"flagged_n": int((lg.f5 == True).sum()),   # noqa: E712
                                                 "effect": round(float(lg[lg.f5 == True].dm.mean() - lg[lg.f5 == False].dm.mean()), 4)}}  # noqa: E712
print(json.dumps(res, indent=1))

# ------------------------------------------------------------------ Q2 breakdown (descriptive, not a config)
lv["etf"] = lv.symbol.map(is_etf)
br = {}
for N in (5, 10):
    for k, g in lv.groupby(lv.etf.map({True: "etf_like", False: "stock", None: "unknown"})):
        fl, nf = g[g[f"f{N}"] == True], g[g[f"f{N}"] == False]   # noqa: E712
        br[f"N{N}_{k}"] = {"flagged_n": int(len(fl)), "effect": round(float(fl.dm.mean() - nf.dm.mean()), 4) if len(fl) else None}
    fl = lv[lv[f"f{N}"] == True]                                   # noqa: E712
    br[f"N{N}_top_setups"] = {s: [int(len(x)), round(float(x.dm.mean()), 3)] for s, x in
                              fl.groupby("strategy") if len(x) >= 15}
    br[f"N{N}_post_1202"] = {"flagged_n": int((fl.date >= "2026-12-02").sum())}
res["Q2"]["breakdown"] = br
print(json.dumps(res["Q2"]["breakdown"], indent=1), file=__import__("sys").stderr)
(OUT / "q23.json").write_text(json.dumps(res, indent=1))
