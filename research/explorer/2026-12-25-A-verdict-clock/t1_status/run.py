"""A8 T1: where each seated setup stands on the verdict clock (15 seated days AND 30 trades), 12-24. Educational only - not financial advice.
python run.py -> status.csv, weekly.csv, results.json (then: python chart.py). Every date is a FORECAST "if it stays seated"."""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import poisson
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../t2_forecast"))
import forecast as F
CUT = "2026-12-24"; K = json.load(open(os.path.join(HERE, "../t2_forecast/frozen.json")))["k"]
CLOSED = ["2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26"]
CAL = [str(x.date()) for x in pd.bdate_range("2026-12-28", "2027-03-31") if str(x.date()) not in CLOSED]; H = len(CAL)
assert (H, CAL.index("2027-01-08") + 1, CAL.index("2027-01-29") + 1) == (64, 9, 23)
LATE = "after 2027-03-31"; ORDER = ["READY", "SOON", "ON THE WAY", "SLOW", "STUCK"]
LABEL = dict(primary="Testing H", testing="Testing G", testing2="Testing A", explore1="Testing B", livelab="Testing C", testingd="Testing D",
             testinge="Testing E", testingf="Testing F", gen="Setup Generator")
full = F.load(CUT); now = full[(full.date == CUT) & (full.testing == 1)].setup.sort_values().tolist()
st = full.assign(traded=(full.trades > 0).astype(int)).groupby("setup").agg(family=("family", "first"), seated_days=("seated", "sum"), traded_days=("traded", "sum"), trades=("trades", "sum")).loc[now]
raw = pd.read_csv(f"{F.DATA}/setup_sessions.csv.gz", usecols=["date", "account", "setup", "seat_inferred"])
acc = raw[(raw.date == CUT) & (raw.seat_inferred == 0) & (raw.account != "graveyard")].groupby("setup").account.apply(lambda a: " + ".join(LABEL[x] for x in a))
READY = (st.seated_days >= 15) & (st.trades >= 30)
assert (len(st), (st.seated_days >= 15).sum(), (st.trades >= 30).sum(), READY.sum()) == (182, 133, 81, 68)

def cdf_f3(past):
    """P(clock reached) by session 1..H per setup. Counts so far are always the real 12-24 ones; `past` only sets the pace."""
    out, src = {}, {}
    for s in now:
        x, src[s] = F.f3_paths(past, s, H, K); d = st.seated_days[s] + np.arange(1, H + 1)
        out[s] = 1.0 * READY[s] if READY[s] else ((x + st.trades[s] >= 30) & (d >= 15)).mean(0)
    return pd.DataFrame({s: np.ones(H) * v for s, v in out.items()}).T, src

def cdf_own():
    """Extra, exploratory: own lifetime average (T2's F1, Poisson)."""
    m = full[full.seated == 1].groupby("setup").trades.mean(); n = np.arange(1, H + 1)
    return pd.DataFrame({s: np.ones(H) if READY[s] else poisson.sf(29 - st.trades[s], m[s] * n) * (st.seated_days[s] + n >= 15) for s in now}).T

def first(c, q): return pd.Series({s: 0 if READY[s] else (int(np.argmax(v >= q)) + 1 if v[-1] >= q else H + 1) for s, v in zip(c.index, c.to_numpy())})
def cls(n): return "READY" if n == 0 else "SOON" if n <= 9 else "ON THE WAY" if n <= 23 else "SLOW" if n <= H else "STUCK"
def day(n): return "reached" if n == 0 else CAL[n - 1] if n <= H else LATE
def counts(c): return first(c, .5).map(cls).value_counts().reindex(ORDER).fillna(0).astype(int).to_dict()

base, src = cdf_f3(full)
V = {"base": base, "without_1224": cdf_f3(full[full.date != CUT])[0], "arena_days_only": cdf_f3(full[full.date >= "2026-12-02"])[0], "own_average_extra": cdf_own()}
n50, n80 = first(base, .5), first(base, .8); C = pd.DataFrame({v: first(c, .5).map(cls) for v, c in V.items()})
o = st.reset_index(); o.insert(1, "account", o.setup.map(acc)); d, t = st.seated_days.to_numpy(), st.trades.to_numpy()
o["missing_leg"] = np.select([READY, (d < 15) & (t < 30), d < 15], ["none", "both", "days only"], "trades only")
o["days_short"], o["trades_short"] = np.maximum(15 - d, 0), np.maximum(30 - t, 0)
o["p50_date_if_stays"], o["p80_date_if_stays"] = [day(n50[s]) for s in o.setup], [day(n80[s]) for s in o.setup]
o["class"] = o.setup.map(C.base); o["p_clock_by_0129"] = o.setup.map(base[22]).round(3)
o["class_without_1224"], o["class_arena_days_only"], o["class_own_average_extra"] = (o.setup.map(C[v]) for v in list(V)[1:])
o["pool"] = o.setup.map(src); o["note"] = np.where(d < 5, "mostly family guess", "")
o["label"] = o["class"].map(lambda c: "Live count" if c == "READY" else "FORECAST, method failed its test (T2 FAIL)" if c == "SOON" else "FORECAST, untested at this range (T2 FAIL)")
o["rank"] = o.setup.map(n50); o = o.sort_values(["rank", "p_clock_by_0129", "setup"], ascending=[True, False, True]).drop(columns="rank"); o.to_csv(f"{HERE}/status.csv", index=False)

wk = pd.Series(CAL).groupby(pd.to_datetime(pd.Series(CAL)).dt.to_period("W-FRI")).agg(["first", "last", "size"]).reset_index(drop=True); wk.columns = ["week_start", "week_end", "sessions"]
for v, c in V.items():
    tot = c.sum(axis=0).to_numpy(); e = tot[[CAL.index(x) for x in wk.week_end]]; f = first(c, .5)
    wk[f"past_clock_{v}"] = e.round(1); wk[f"arrivals_{v}"] = np.diff(np.r_[READY.sum(), e]).round(1)
    wk[f"p50_dates_{v}"] = [int(((f > 0) & (f <= H)).to_numpy()[[a <= day(q) <= b for q in f]].sum()) for a, b in zip(wk.week_start, wk.week_end)]
wk.to_csv(f"{HERE}/weekly.csv", index=False)
late = full[full.date.isin(["2026-12-17", "2026-12-18"])].groupby("setup").seated.sum().reindex(now).fillna(0)
flip = [f"{s} ({st.seated_days[s]} days)" for s in now if READY[s] and st.seated_days[s] - late[s] < 15]
R = dict(label="Status counts Live to 12-24; dates FORECAST (T2 verdict FAIL), if it stays seated", configs_tried=1 + 2 + 1, configs_note="base + 2 requested sensitivities + 1 extra (own average)",
         k=K, class_counts={v: counts(c) for v, c in V.items()}, class_changes_vs_base={v: int((C[v] != C.base).sum()) for v in list(V)[1:]},
         missing_leg=o.missing_leg.value_counts().to_dict(), class_by_missing_leg=pd.crosstab(o.missing_leg, o["class"]).reindex(columns=ORDER).to_dict("index"),
         class_by_account=pd.crosstab(o.account, o["class"]).reindex(columns=ORDER, fill_value=0).to_dict("index"),
         p80_not_before_0331=int((n80 > H).sum()), under_5_days=o[o.note != ""]["class"].value_counts().to_dict(), zero_trades=int((t == 0).sum()),
         expected_past_clock={v: {q: round(float(c[CAL.index(q)].sum()), 1) for q in ("2027-01-08", "2027-01-29", "2027-03-31")} for v, c in V.items()},
         expected_among_not_ready_by_0129=round(float(base[22][~READY].sum()), 1), same_class_in_all_versions=int((C.nunique(axis=1) == 1).sum()),
         stuck_in_all_versions=int((C == "STUCK").all(axis=1).sum()), ready_flips_if_1217_1218_left_out=flip,
         soon=o[o["class"] == "SOON"][["setup", "account", "seated_days", "trades", "p50_date_if_stays", "p80_date_if_stays", "p_clock_by_0129"]].to_dict("records"), weekly=wk.to_dict("records"))
json.dump(R, open(f"{HERE}/results.json", "w"), indent=1, default=lambda v: v.item())
print(json.dumps({a: b for a, b in R.items() if a not in ("weekly", "class_by_account")}, indent=0, default=lambda v: v.item())); print(wk.to_string())
