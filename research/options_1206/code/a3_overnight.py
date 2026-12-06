"""A3: how much of the move happens overnight vs during the session, for MCF's traded universe (daily SIP bars,
split+dividend adjusted). Earnings days from research-data:earnings_cal.parquet (Nasdaq calendar dates; reaction day =
the calendar date or the next session, whichever has the larger |gap| — BMO/AMC times are mostly missing).
Locked block removed; the first session after it has no valid prior close and is dropped. Educational only - not financial advice."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
D = pd.read_parquet(sys.argv[1]); E = pd.read_parquet(sys.argv[2]); OUT = Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
ETFS = {"SPY", "QQQ", "IWM", "DIA"} | set(x.strip() for x in open(sys.argv[4])) if len(sys.argv) > 4 else {"SPY", "QQQ", "IWM", "DIA"}
D = D.sort_values(["sym", "date"])
D["pc"] = D.groupby("sym").c.shift(1); D["pdate"] = D.groupby("sym").date.shift(1)
D = D[D.pc.notna() & ~((D.pdate < "2024-11-01") & (D.date > "2025-02-28"))]
D = D[(D.pc >= 5)]
D["gap"] = D.o / D.pc - 1; D["intra"] = D.c / D.o - 1; D["tot"] = D.c / D.pc - 1
D["win"] = np.where(D.date <= "2022-12-31", "T3 2021-22", np.where(D.date <= "2024-10-31", "T2 2023-24", "R 2025-26"))
D = D[D.date >= "2021-01-01"]
E = E[(E.date < "2024-11-01") | (E.date > "2025-02-28")]
E["date"] = E.date.dt.strftime("%Y-%m-%d")
# reaction day: calendar date d or next session d+1 for that symbol, larger |gap|
D["nd"] = D.groupby("sym").date.shift(-1)
ek = set(zip(E.symbol, E.date))
cal = D[[ (s, d) in ek for s, d in zip(D.sym, D.date)]][["sym", "date", "nd"]]
G = D.set_index(["sym", "date"]).gap
react = set()
for s, d, nd in cal.itertuples(index=False):
    a = abs(G.get((s, d), 0)); b = abs(G.get((s, nd), 0)) if isinstance(nd, str) else 0
    react.add((s, d) if a >= b else (s, nd))
D["earn"] = [(s, d) in react for s, d in zip(D.sym, D.date)]
D["etf"] = D.sym.isin(ETFS)
res = {}
def summ(x):
    g, i = x.gap.clip(-0.5, 0.5), x.intra.clip(-0.5, 0.5)
    vg, vi = (g ** 2).mean(), (i ** 2).mean()
    pn = pd.DataFrame({"g2": g ** 2, "i2": i ** 2, "s": x.sym}).groupby("s").sum()
    pn = pn[(pn.g2 + pn.i2) > 0]
    return dict(n=int(len(x)), names=int(x.sym.nunique()), gap_var_share=round(vg / (vg + vi) * 100, 1),
                gap_var_share_median_name=round(float((pn.g2 / (pn.g2 + pn.i2)).median() * 100), 1),
                abs_gap_share=round(x.gap.abs().mean() / (x.gap.abs().mean() + x.intra.abs().mean()) * 100, 1),
                mean_abs_gap=round(x.gap.abs().mean() * 100, 2), mean_abs_intra=round(x.intra.abs().mean() * 100, 2),
                p_gap3=round((x.gap.abs() >= 0.03).mean() * 100, 2), p_gap5=round((x.gap.abs() >= 0.05).mean() * 100, 2),
                p_gap10=round((x.gap.abs() >= 0.10).mean() * 100, 3),
                gap_p99=round(x.gap.abs().quantile(0.99) * 100, 1), intra_p99=round(x.intra.abs().quantile(0.99) * 100, 1))
for w, x in D.groupby("win"):
    res[w] = {"stocks": summ(x[~x.etf]), "ETFs": summ(x[x.etf]),
              "stocks_earnings_days": summ(x[~x.etf & x.earn]), "stocks_other_days": summ(x[~x.etf & ~x.earn])}
res["all"] = {"stocks": summ(D[~D.etf]), "ETFs": summ(D[D.etf]), "stocks_earnings_days": summ(D[~D.etf & D.earn]),
              "stocks_other_days": summ(D[~D.etf & ~D.earn])}
# share of big gaps (|gap|>=5%) that are earnings reaction days, stocks
big = D[~D.etf & (D.gap.abs() >= 0.05)]
res["big_gap_earnings_share_pct"] = round(big.earn.mean() * 100, 1)
res["big10_gap_earnings_share_pct"] = round(D[~D.etf & (D.gap.abs() >= 0.10)].earn.mean() * 100, 1)
# per-name earnings coverage (calendar covers the name at all)
res["names_with_calendar_rows"] = int(D[~D.etf].sym.isin(set(E.symbol)).groupby(D[~D.etf].sym).first().sum())
# overnight-hold approximation for a 0.50-delta weekly (premium ~ 0.4 * sigma_daily * sqrt(3 days) * S): P&L / premium
# = 0.5 * gap / premium, signed against a position that was on the wrong side; worst decile of |gap|
sd = D.groupby("sym").intra.transform(lambda s: s.rolling(20, min_periods=10).std().shift(1))
D["prem_frac"] = 0.4 * sd * np.sqrt(3)
x = D[~D.etf & D.prem_frac.notna() & (D.prem_frac > 0)]
q = x.gap.abs().quantile(0.9)
w = x[x.gap.abs() >= q]
res["overnight_weekly_approx"] = dict(top_decile_gap_threshold_pct=round(q * 100, 2),
                                      median_loss_wrong_side_pct_of_premium=round(float(np.median(np.maximum(-100, -50 * w.gap.abs() / w.prem_frac))), 1),
                                      share_lose_half_or_more=round(float((50 * w.gap.abs() / w.prem_frac >= 50).mean() * 100), 1),
                                      note="approximation: delta 0.5 x gap / premium, premium = 0.4 x 20d intraday sd x sqrt(3 days) x price; ignores gamma and IV crush")
# worst gaps list (stocks)
W = D[~D.etf].assign(ag=D.gap.abs()).nlargest(15, "ag")[["sym", "date", "gap", "intra", "earn"]]
res["worst_gaps"] = [dict(sym=r.sym, date=r.date, gap_pct=round(r.gap * 100, 1), intra_pct=round(r.intra * 100, 1), earnings=bool(r.earn)) for r in W.itertuples()]
json.dump(res, open(OUT / "a3_overnight.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "worst_gaps"}, indent=1)[:4000])
