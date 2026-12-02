"""ROUND 11 (cost audit) step 4: Primary paper fills vs SIP NBBO -> per-fill table with features (fills11.parquet).
Definitions (bps of the NBBO mid at submission; s = +1 buy, -1 sell):
  hs        quoted half-spread at submission
  slip_mid  s x (fill - mid_sub)                       = what a mid-to-mid model must charge
  exc       slip_mid - hs = s x (fill - touch_sub)       = non-spread slippage (the thing LIVE-L's b x w stands for)
  drift     s x (mid_fill - mid_sub)                     = mid move during the paper fill delay
  vtf       s x (fill - touch_fill)                      = paper fill vs the touch prevailing at the fill time
Stops: slip_stop = s x (fill - stop price); exc_trig = s x (fill - touch at the estimated trigger quote).
Features: price, sigma30 (std of 1-min mid-ish close returns, 30 min before submission, bps), ATR14 % (daily), ADV20 $,
pace RVOL (cum volume to the submission minute / (ADV20 shares x elapsed session fraction)), |gap| %, notional / ADV,
qty / displayed touch size. Usage: python ana11.py DATADIR JOURNAL_DB.  Educational only - not financial advice."""
import sys, sqlite3, json
import numpy as np, pandas as pd

D, J = sys.argv[1], sys.argv[2]
f = pd.read_parquet(f"{D}/fills_q.parquet")
f["px"] = f.filled_avg_price.astype(float); f["qty_f"] = f.filled_qty.astype(float)
f["s"] = np.where(f.side == "buy", 1, -1)
ET = "America/New_York"
f["t_sub"] = pd.to_datetime(f.submitted_at, utc=True); f["t_fill"] = pd.to_datetime(f.filled_at, utc=True)
f["date"] = f.t_fill.dt.tz_convert(ET).dt.strftime("%Y-%m-%d")
f["delay_s"] = (f.t_fill - f.t_sub).dt.total_seconds()
f["role"] = np.select([(f.type == "market") & (f.order_class == "bracket"), (f.type == "market"),
                       (f.type == "stop") & f.is_leg, (f.type == "limit") & f.is_leg],
                      ["entry_mkt", "exit_mkt", "exit_stop", "exit_target"], "entry_other")
tref = f.t_sub.where(f.type == "market", f.t_fill)
hm = tref.dt.tz_convert(ET); f["mins"] = hm.dt.hour * 60 + hm.dt.minute - 570
f["tod"] = pd.cut(f.mins, [-1e9, 30, 120, 375, 385, 1e9], labels=["09:30-10:00", "10:00-11:30", "11:30-15:45", "15:45-15:55+", "after"],
                  right=False).astype(str)
f.loc[(f.role == "exit_mkt") & (f.mins >= 385) & (f.mins < 390), "tod"] = "15:55-16:00"
# NBBO measures
ms = (f.sub_bid + f.sub_ask) / 2; mf = (f.fill_bid + f.fill_ask) / 2
f["mid_ref"] = ms.where(f.type == "market", mf)
f["hs"] = ((f.sub_ask - f.sub_bid) / 2 / ms * 1e4).where(f.type == "market", (f.fill_ask - f.fill_bid) / 2 / mf * 1e4)
f["slip_mid"] = f.s * (f.px - ms) / ms * 1e4
f["exc"] = f.slip_mid - f.hs
f["drift"] = f.s * (mf - ms) / ms * 1e4
f["vtf"] = f.s * (f.px - np.where(f.s > 0, f.fill_ask, f.fill_bid)) / mf * 1e4
f["vmf"] = f.s * (f.px - mf) / mf * 1e4
st = f.stop_price.astype(float)
f["slip_stop"] = f.s * (f.px - st) / st * 1e4
mt = (f.trig_bid + f.trig_ask) / 2
f["hs_trig"] = (f.trig_ask - f.trig_bid) / 2 / mt * 1e4
f["slip_trig_mid"] = f.s * (f.px - mt) / mt * 1e4
f["exc_trig"] = f.slip_trig_mid - f.hs_trig
f["trig_delay"] = (f.t_fill - pd.to_datetime(f.trig_t, utc=True, format="mixed")).dt.total_seconds()
# displayed touch size on the side we take (Alpaca SIP sizes: shares)
f["touch_sz"] = np.where(f.s > 0, f.sub_as, f.sub_bs).astype(float)
f["notional"] = f.px * f.qty_f
f["n_part"] = f.id.map(pd.read_parquet(f"{D}/fills.parquet").groupby("order_id").size()).fillna(1)
# bars
dl = pd.read_parquet(f"{D}/daily.parquet"); dl["d"] = pd.to_datetime(dl.timestamp, utc=True).dt.tz_convert(ET).dt.strftime("%Y-%m-%d")
dl = dl.sort_values(["symbol", "d"])
g = dl.groupby("symbol")
dl["adv_sh"] = g.volume.transform(lambda v: v.shift(1).rolling(20, min_periods=10).median())
dl["adv_usd"] = g.apply(lambda x: (x.volume * x.close).shift(1).rolling(20, min_periods=10).median()).reset_index(level=0, drop=True)
tr = np.maximum(dl.high - dl.low, np.maximum((dl.high - g.close.shift(1)).abs(), (dl.low - g.close.shift(1)).abs()))
dl["atr_pct"] = (tr / dl.close).groupby(dl.symbol).transform(lambda v: v.shift(1).rolling(14, min_periods=7).mean()) * 100
dl["pclose"] = g.close.shift(1)
f = f.merge(dl[["symbol", "d", "adv_sh", "adv_usd", "atr_pct", "pclose", "open"]].rename(columns={"d": "date", "open": "dopen"}),
            on=["symbol", "date"], how="left")
f["gap_pct"] = (f.dopen / f.pclose - 1) * 100
m1 = pd.read_parquet(f"{D}/min1.parquet"); m1["ts"] = pd.to_datetime(m1.timestamp, utc=True)
m1 = m1[(m1.ts.dt.tz_convert(ET).dt.hour * 60 + m1.ts.dt.tz_convert(ET).dt.minute).between(570, 959)]
m1["date"] = m1.ts.dt.tz_convert(ET).dt.strftime("%Y-%m-%d")
m1 = m1.sort_values(["symbol", "ts"])
m1["r"] = np.log(m1.close).groupby([m1.symbol, m1.date]).diff()
m1["cumv"] = m1.groupby(["symbol", "date"]).volume.cumsum()
m1["sig30"] = m1.groupby(["symbol", "date"]).r.transform(lambda v: v.rolling(30, min_periods=10).std()) * 1e4
key = m1.set_index(["symbol", "ts"])[["sig30", "cumv", "open"]]
fm = f.assign(ts=tref.dt.floor("min") - pd.Timedelta(minutes=1)).merge(key[["sig30", "cumv"]].reset_index(), on=["symbol", "ts"], how="left")
f["sig30"] = fm.sig30.to_numpy(); f["cumv"] = fm.cumv.to_numpy()
frac = np.clip(f.mins / 390.0, 1 / 390, 1)
f["rvol_pace"] = f.cumv / (f.adv_sh * frac)
f["part_adv"] = f.notional / f.adv_usd
f["q_touch"] = f.qty_f / f.touch_sz
# minute-open of the exit minute (LIVE-L's market-exit reference) and the journal
xo = key["open"].reset_index().rename(columns={"open": "x_open", "ts": "xts"})
f["xts"] = f.t_fill.dt.floor("min")
f = f.merge(xo, left_on=["symbol", "xts"], right_on=["symbol", "xts"], how="left")
con = sqlite3.connect(J)
t = pd.read_sql("SELECT strategy, symbol, side AS tside, date AS tdate, entry, stop AS tstop, exit, exit_reason, shares, broker_order_id "
                "FROM trades WHERE run_id=1 AND exit_time IS NOT NULL", con)
sg = pd.read_sql("SELECT broker_order_id, ref_price, info FROM signals WHERE run_id=1 AND status='submitted' AND broker_order_id IS NOT NULL", con)
sg["bar_age_min"] = sg["info"].str.extract(r'"bar_age_min": ([\d.]+)')[0].astype(float)
t = t.merge(sg.drop(columns="info").drop_duplicates("broker_order_id"), on="broker_order_id", how="left")
f["trade_id"] = np.where(f.role == "entry_mkt", f.id, f.parent)
# flatten / time exits are separate simple orders: match them to the open trade by symbol + date + closing side
fl = t[t.exit_reason.isin(["flatten", "timestop", "spy_exit"])]
f = f.merge(t.rename(columns={"broker_order_id": "trade_id"}), on="trade_id", how="left", suffixes=("", "_t"))
ex = f.role == "exit_mkt"
mk = fl.assign(cs=np.where(fl.tside > 0, -1, 1)).groupby(["symbol", "tdate", "cs"]).agg(
    ref_price_x=("ref_price", "first"), tstop_x=("tstop", "first"), strategy_x=("strategy", "first"), n=("strategy", "size")).reset_index()
f = f.merge(mk, left_on=["symbol", "date", "s"], right_on=["symbol", "tdate", "cs"], how="left", suffixes=("", "_m"))
for a, b in (("ref_price", "ref_price_x"), ("tstop", "tstop_x"), ("strategy", "strategy_x")):
    f[a] = f[a].where(~ex, f[b])
f["w_bps"] = (f.ref_price - f.tstop).abs() / f.ref_price * 1e4
f.drop(columns=[c for c in f.columns if c.endswith("_x") or c.endswith("_m") or c in ("cs", "n", "tdate_m")], inplace=True)
f.to_parquet(f"{D}/fills11.parquet")
print(f.role.value_counts().to_dict(), "w_bps known", int(f.w_bps.notna().sum()))
print(f[["sig30", "atr_pct", "adv_usd", "rvol_pace", "gap_pct", "part_adv", "q_touch", "touch_sz", "x_open"]].describe().round(4).to_string())
