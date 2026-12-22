"""earnings_cal_1222 step 4: validate the news-derived calendar.
 A. Against the live Nasdaq lists (nasdaq_ref.csv, 2026-10-06..2026-12-18 where the +-4-day lists are dense): recall
    (Nasdaq dates found by the news calendar: same ET date, within 1 and 3 calendar days) and precision (news events
    for symbols the Nasdaq lists cover, in the same window, that have a Nasdaq date within 3 days).
 B. Price check (universe daily bars, fetch_daily.py): volume on the reaction session / its 20-day average and |close-to-
    close| move, vs the session before and after - if the timing (BMO / AMC) is right, the reaction session is the
    biggest of the three.
 C. A few well-known names printed side by side (news event vs Nasdaq date).
 D. Coverage: share of universe common stocks with >= 1 event per calendar quarter (Q2 from 04-29, Q3, Q4 to 12-22).
    python research/earnings_cal_1222/validate.py <daily.parquet | -> <universe.csv>   -> validation.json, validation.txt
Educational only - not financial advice."""
import json
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
C = pd.read_csv(HERE / "earnings_calendar.csv")
C["ev_date"] = C.event_ts_et.str[:10]
R = pd.read_csv(HERE / "nasdaq_ref.csv")
U = pd.read_csv(sys.argv[2])                               # mcf-data universe.csv (2026-12-21 build)
ETF = re.compile(r"ETF|Trust|Fund|ProShares|Direxion|iShares|SPDR|2X|3X|Daily|Shares|Notes|Warrant|Right|Unit", re.I)
STOCKS = set(U[~U.name.fillna("").str.contains(ETF)].symbol)
out, txt = {}, []
W0, W1 = "2026-10-06", "2026-12-18"

# A. Nasdaq agreement
r = R[(R.date >= W0) & (R.date <= W1) & R.symbol.isin(STOCKS)].copy()
cs = C.groupby("symbol").ev_date.apply(lambda s: [pd.Timestamp(x) for x in s]).to_dict()


def near(sym, d, k):
    return any(abs((x - pd.Timestamp(d)).days) <= k for x in cs.get(sym, []))


for k in (0, 1, 3):
    r[f"hit{k}"] = [near(s, d, k) for s, d in zip(r.symbol, r.date)]
out["nasdaq_recall"] = {"n_ref": len(r), **{f"within_{k}d": round(float(r[f"hit{k}"].mean()), 3) for k in (0, 1, 3)}}
rs = R.groupby("symbol").date.apply(lambda s: [pd.Timestamp(x) for x in s]).to_dict()
c = C[(C.ev_date >= W0) & (C.ev_date <= W1) & C.symbol.isin(set(R.symbol))].copy()
c["ok3"] = [any(abs((x - pd.Timestamp(d)).days) <= 3 for x in rs.get(s, [])) for s, d in zip(c.symbol, c.ev_date)]
c["ok0"] = [any(abs((x - pd.Timestamp(d)).days) == 0 for x in rs.get(s, [])) for s, d in zip(c.symbol, c.ev_date)]
out["news_precision"] = {"n_news_events": len(c), "nasdaq_same_date": round(float(c.ok0.mean()), 3),
                         "nasdaq_within_3d": round(float(c.ok3.mean()), 3)}
txt.append(f"A. Nasdaq recall {out['nasdaq_recall']}; news precision {out['news_precision']}")
txt.append("   news events with no Nasdaq date within 3 days (sample):")
txt += [f"     {x.symbol} {x.event_ts_et} {x.headline[:100]}" for x in c[~c.ok3].head(15).itertuples()]
txt.append("   Nasdaq dates the news calendar missed (sample):")
txt += [f"     {x.symbol} {x.date}" for x in r[~r.hit3].head(15).itertuples()]

# B. price check
if len(sys.argv) > 1 and Path(sys.argv[1]).exists():
    D = pd.read_parquet(sys.argv[1]).sort_values(["symbol", "date"])
    D["date"] = pd.to_datetime(D.date).dt.strftime("%Y-%m-%d")
    g = D.groupby("symbol")
    D["vr"] = D.volume / g.volume.transform(lambda v: v.shift(1).rolling(20, min_periods=10).mean())
    D["absret"] = (D.close / g.close.shift(1) - 1).abs() * 100
    D["i"] = g.cumcount()
    key = D.set_index(["symbol", "date"])
    rows = []
    for e in C.itertuples():
        if (e.symbol, e.reaction_date) not in key.index:
            continue
        i0 = key.loc[(e.symbol, e.reaction_date), "i"]
        s = D[(D.symbol == e.symbol) & D.i.between(i0 - 1, i0 + 1)].set_index("i")
        if len(s) < 3:
            continue
        rows.append({"symbol": e.symbol, "timing": e.timing, "single": e.n_cand_sessions == 1, "vr_prev": s.vr[i0 - 1], "vr_react": s.vr[i0],
                     "vr_next": s.vr[i0 + 1], "mv_prev": s.absret[i0 - 1], "mv_react": s.absret[i0], "mv_next": s.absret[i0 + 1]})
    P = pd.DataFrame(rows)
    P["react_biggest_vol"] = (P.vr_react >= P.vr_prev) & (P.vr_react >= P.vr_next)
    P["react_vol2x"] = P.vr_react >= 2
    b = P.groupby("timing").agg(n=("symbol", "size"), med_vr_prev=("vr_prev", "median"), med_vr_react=("vr_react", "median"),
                                med_vr_next=("vr_next", "median"), med_move_react=("mv_react", "median"),
                                med_move_prev=("mv_prev", "median"), react_biggest_vol=("react_biggest_vol", "mean"),
                                react_vol2x=("react_vol2x", "mean")).round(3)
    sg = P[P.single]
    out["price_check_single_candidate_events"] = {"n": len(sg), "react_biggest_vol": round(float(sg.react_biggest_vol.mean()), 3),
                                                  "react_vol2x": round(float(sg.react_vol2x.mean()), 3),
                                                  "note": "events whose cluster had ONE candidate session: the volume pick played no part"}
    out["price_check_all"] = {"n": len(P), "react_biggest_vol": round(float(P.react_biggest_vol.mean()), 3),
                                      "react_vol2x": round(float(P.react_vol2x.mean()), 3), "by_timing": b.to_dict("index")}
    txt.append("B. price check (universe daily bars, Alpaca SIP 1Day; vr = volume / 20-day avg, move = |close-to-close| %); "
               f"single-candidate events (no volume pick): {out['price_check_single_candidate_events']}")
    txt.append(b.to_string())

# C. well-known names
txt.append("C. well-known names: news events (ET) vs Nasdaq dates (Nasdaq lists cover 10-02..12-22 only)")
for s in ["AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL", "TSLA", "JPM", "WMT", "ORCL", "NFLX", "COST", "AVGO", "MU", "NKE"]:
    ev = C[C.symbol == s][["event_ts_et", "timing", "reaction_date"]].to_numpy().tolist()
    txt.append(f"   {s}: news {[f'{a} {b}->{c}' for a, b, c in ev]} | nasdaq {R[R.symbol == s].date.tolist()}")

# D. coverage
q = {"Q2 (04-29..06-30)": ("2026-04-29", "2026-06-30"), "Q3 (07-01..09-30)": ("2026-07-01", "2026-09-30"),
     "Q4 (10-01..12-22)": ("2026-10-01", "2026-12-22")}
cov = {}
for lab, (a, z) in q.items():
    has = set(C[(C.ev_date >= a) & (C.ev_date <= z)].symbol)
    cov[lab] = {"universe_common_stocks": round(len(has & STOCKS) / len(STOCKS), 3),
                "lab_symbols": round(len(has & set((ROOT / "research" / "lab_symbols.txt").read_text().split()) & STOCKS)
                                     / len(set((ROOT / "research" / "lab_symbols.txt").read_text().split()) & STOCKS), 3)}
out["coverage_symbols_with_event"] = cov
out["n_events"], out["n_symbols"] = len(C), int(C.symbol.nunique())
out["timing_counts"] = C.timing.value_counts().to_dict()
txt.insert(0, f"D. coverage (share of common stocks with >= 1 event): {json.dumps(cov)}")
(HERE / "validation.json").write_text(json.dumps(out, indent=1, default=str))
(HERE / "validation.txt").write_text("Educational only - not financial advice.\n" + "\n".join(txt) + "\n")
print("\n".join(txt))
