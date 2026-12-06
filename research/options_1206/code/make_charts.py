"""charts.json: plain arrays (labels + units) for the OPTIONS_1206 charts. Educational only - not financial advice."""
import sys, json
from pathlib import Path
import pandas as pd
O = Path(sys.argv[1]); dst = Path(sys.argv[2])
A1 = pd.read_csv(O / "a1_results.csv"); A45 = json.load(open(O / "a45_results.json")); A3 = json.load(open(O / "a3_overnight.json"))
LQ = pd.read_csv(O / "liquidity_by_name.csv", index_col=0); BE = json.load(open(O / "a1_breakeven.json"))
order = ["L50-0D", "L70-0D", "DV-0D", "CV-0D", "L50-W", "L70-W", "DV-W", "CV-W", "L50-M", "L70-M", "DV-M", "CV-M"]
nice = {"L50": "long option 0.50 delta", "L70": "long option 0.70 delta", "DV": "debit spread 0.50/0.30", "CV": "credit spread 0.30/0.15 (adverse side)",
        "0D": "same-day expiry", "W": "1-7 days", "M": "14-28 days"}
lab = [f"{nice[s.split('-')[0]]}, {nice[s.split('-')[1]]}" for s in order]
def col(setn, c):
    x = A1[A1.set == setn].set_index("structure")
    return [None if pd.isna(x.loc[s, c]) else float(x.loc[s, c]) for s in order]
charts = {"disclaimer": "Educational only - not financial advice.", "charts": []}
charts["charts"].append(dict(id="structure_comparison", title="MCF live trades repriced as options: average return on money at risk",
    source="option-bar repricing (Alpaca OPRA 1-minute bars) of Live paper trades 10-06..12-04 on 64 liquid names; costs = measured spread x1.5 + fees",
    unit="% of money at risk per trade", labels=lab,
    series={"all trades (n 3,092 trades)": col("ALL", "avg"), "top-20 setups (picked on their live record)": col("TOP20", "avg"),
            "same trades, before any costs (all)": col("ALL", "avg_gross")},
    compare={"stock, same trades, LR8 R per 1R risk (all)": float(A1[(A1.set == 'ALL') & (A1.structure == 'L50-W')].stock_R_same_trades.iloc[0]),
             "stock, same trades (top-20)": float(A1[(A1.set == 'TOP20') & (A1.structure == 'L50-W')].stock_R_same_trades.iloc[0])},
    note="48 structure x signal-set configs, 0 pass. Stock R is per unit of planned risk, so it reads on the same 'per $1 at risk' scale (x100 for %)."))
cost = A1[A1.set == "ALL"].set_index("structure")
charts["charts"].append(dict(id="cost_breakdown", title="What costs do to the same option trades (all live trades)", unit="% of money at risk per trade",
    source="option-bar repricing, Live 10-06..12-04", labels=lab,
    series={"before costs": col("ALL", "avg_gross"), "tight fills (half the measured spread)": col("ALL", "avg_x0.5"),
            "measured spread": col("ALL", "avg_x1.0"), "measured spread x1.5 (decides)": col("ALL", "avg")},
    breakeven_move_pct={k: v["breakeven_move_pct_x1_5"] for k, v in BE.items()},
    breakeven_note="stock move in the trade's direction a 0.50-delta option needed to break even after x1.5 costs (linear fit, approximate): same-day / 1-7 days / 14-28 days"))
cls = LQ.list.value_counts()
charts["charts"].append(dict(id="liquidity_map", title="Which MCF names have options you can trade intraday", unit="number of names",
    source="12-04 closing option quotes (snapshot), 1,536 live-traded names with an option chain; ATM full spread of the nearest weekly",
    labels=["A: spread <= 3%", "B: 3-6%", "C: 6-10%", "D: over 10% (don't)", "no weekly options"],
    values=[int(cls.get(k, 0)) for k in ["A (<=3%)", "B (3-6%)", "C (6-10%)", "D (>10%: don't)", "no weekly"]],
    share_of_live_trades_pct={"A": 2.4, "B": 3.1, "C": 4.5, "D": 45.3, "no weekly": 41.0, "no options": 3.8},
    by_price_bucket=LQ.groupby("pxb", observed=True).atm_W.median().round(1).to_dict(), by_price_unit="median ATM weekly spread %"))
win = ["T3 2021-22", "T2 2023-24", "R 2025-26"]
charts["charts"].append(dict(id="overnight_vs_intraday", title="How much of a stock's daily move happens overnight (the gap) vs during the session",
    source="2-year-style daily SIP bars 2021-01..2026-12-04 (locked block removed), 1,620 live-traded names; earnings days from the Nasdaq calendar",
    unit="% of daily variance from the overnight gap", labels=win,
    series={"stocks, normal days": [A3[w]["stocks_other_days"]["gap_var_share"] for w in win],
            "stocks, earnings days": [A3[w]["stocks_earnings_days"]["gap_var_share"] for w in win],
            "SPY/QQQ/IWM/DIA": [A3[w]["ETFs"]["gap_var_share"] for w in win]},
    extra={"gap >= 5%: share of stock days, normal / earnings": [A3["all"]["stocks_other_days"]["p_gap5"], A3["all"]["stocks_earnings_days"]["p_gap5"]],
           "approx. loss on a wrong-way 0.50-delta weekly held overnight on a top-10% gap day (median % of premium)": A3["overnight_weekly_approx"]["median_loss_wrong_side_pct_of_premium"]}))
d = A45["a4_decay"]
charts["charts"].append(dict(id="zero_dte_decay", title="Same-day (0DTE) at-the-money straddle: time value left during the day",
    source="option-bar repricing, SPY/QQQ, 633 sessions each, 2024-02..2026-12-04 (locked block removed)", unit="% of the 09:50 time value (median)",
    labels=d["SPY"]["times"], series={"SPY 0DTE": d["SPY"]["extrinsic_median_pct_of_0950"], "QQQ 0DTE": d["QQQ"]["extrinsic_median_pct_of_0950"],
                                     "SPY 1-7 day straddle (whole value)": d["SPY"]["W_median_pct_of_0950"]},
    iv_change_vs_0935_pct={"SPY 1-7 day": d["SPY"]["W_iv_change_vs_0935_median_pct"], "QQQ 1-7 day": d["QQQ"]["W_iv_change_vs_0935_median_pct"]}))
st = pd.DataFrame(A45["a4_structures"])
charts["charts"].append(dict(id="premium_buy_vs_sell", title="Buying vs selling same-day index premium, 09:50 to 15:55", unit="% of money at risk per trade",
    source="option-bar repricing, SPY/QQQ 0DTE, 2024-02..2026-12-04", labels=list(st.under + " " + st.structure),
    series={"before costs": st.avg_gross_no_costs.tolist(), "tight fills": st["avg_x0.5_tight"].tolist(), "measured-style costs x1.5 (decides)": st.avg.tolist()},
    win_pct=st.win.tolist()))
C = pd.read_csv(O / "a5_cells.csv")
x = C[(C.under == "SPY") & (C.reading == "d opening range / ATR") & (C.outcome == "range after 09:50 / ATR")].set_index("category")
y = C[(C.under == "SPY") & (C.reading == "a day type") & (C.outcome == "signed return 09:50-15:55 (%)")].set_index("category")
charts["charts"].append(dict(id="indicator_readings", title="What the 09:50 readings tell you about SPY's rest of day", source="SPY 1-minute bars, 2021-01..2026-12-04 (locked block removed)",
    panels=[dict(label="quiet vs busy first 20 minutes -> size of the rest of the day", unit="range after 09:50 in ATRs (avg)", labels=["low", "mid", "high"],
                 values=[float(x.loc[c, "mean_in"]) for c in ["low", "mid", "high"]]),
            dict(label="day type -> direction of the rest of the day", unit="avg SPY return 09:50-15:55 (%)", labels=list(y.index), values=[float(v) for v in y.mean_in],
                 note="no day type passes the direction test (same sign in all 3 windows and t >= 2)")]))
lt = pd.DataFrame(A45["live_by_daytype"])
charts["charts"].append(dict(id="live_by_daytype", title="MCF live trades by the morning's SPY day type", source="Live paper trades 10-06..12-04, LR8 R",
    unit="avg R per trade", labels=lt.daytype.tolist(), values=lt.avg_R.tolist(), sessions=lt.sessions.tolist(), trades=lt.trades.tolist(),
    note="only 2-11 sessions per type: descriptive, not evidence"))
json.dump(charts, open(dst, "w"), indent=1)
print("charts", len(charts["charts"]))
