"""KH-16 skeptic (costs) 01 — Live paper shorts against the bar proxy of the short-sale restriction.
Educational only - not financial advice.

Source labels: Live (journal.db of the `mcf-data` branch = the account with workflow key `primary`, display name
Testing H; run kind paper = Live, whatif / shadow shown apart), restriction state = bar study proxy from the KH-16
builder's per-session reduction (scratch r16/<session>.parquet: pc, carry, o_first, tdn_1000 on Live session bars).
Sessions 2026-10-06..2026-12-23 only (rows from 2026-12-24 are never read). R = LR8 basis (mcf.costs.cost_r_lr8 of the
code branch, config costs.live_model). Read-only: no order, no Alpaca / MarcoFlow request. Post hoc, exploratory:
every table here is counted in SKEPTIC_COSTS.md; none is a finalist. The full audit is Explorer B28's.
"""
import json, os, sqlite3, sys
import numpy as np, pandas as pd

S = "/home/user/kh16-scratch"
sys.path.insert(0, f"{S}/skc/cb")
import yaml
from mcf import costs as MC  # noqa: E402

OUT = sys.argv[1]
CFG = {"costs": yaml.safe_load(open(f"{S}/skc/cb/config/default.yaml"))["costs"]}
LAST = "2026-12-23"
con = sqlite3.connect(f"file:{S}/skc/journal.db?mode=ro", uri=True)
tr = pd.read_sql_query("select * from trades where side=-1 and date<=? and date>='2026-10-06'", con, params=(LAST,))
sg = pd.read_sql_query("select * from signals where side=-1 and day<=? and day>='2026-10-06'", con, params=(LAST,))
kinds = dict(con.execute("select id,kind from runs").fetchall())
tr["kind"] = tr.run_id.map(kinds)
sg["kind"] = sg.run_id.map(kinds)
ses = pd.read_csv(f"{S}/panel/sessions.csv", keep_default_na=False).set_index("session")


def state(df, day_col, t_col):
    """restriction state at the minute of t_col (UTC stamp) from r16; a sale inside minute m is 'restricted' when
    carried, opened under, or tripped in an EARLIER minute; tripped in the SAME minute = ambiguous (kept apart)."""
    out = []
    for d, g in df.groupby(day_col):
        p = f"{S}/r16/{d}.parquet"
        if not os.path.exists(p):
            x = g.assign(pc=np.nan, carry=False, carry_known=False, o_first=np.nan, tdn_1000=-1, m_first=-1, in_r16=False)
        else:
            r = pd.read_parquet(p, columns=["symbol", "pc", "carry", "carry_known", "o_first", "tdn_1000", "m_first",
                                            "day_low"]).assign(in_r16=True)
            x = g.merge(r, on="symbol", how="left")
            x["in_r16"] = x.in_r16.fillna(False).astype(bool)
        out.append(x)
    x = pd.concat(out, ignore_index=True)
    t = pd.to_datetime(x[t_col], utc=True, format="mixed").dt.tz_convert("America/New_York")
    x["m"] = ((t.dt.hour * 60 + t.dt.minute) - 570).astype(int)
    ref = x.pc.notna() & (x.pc > 0)
    x["carry"] = x.carry.fillna(False).astype(bool)
    x["open_under"] = ref & ~x.carry & (x.o_first <= 0.90 * x.pc)
    td = x.tdn_1000.fillna(-1)
    x["trip_before"] = ref & ~x.carry & ~x.open_under & (td >= 0) & (td < x.m)
    x["trip_same_min"] = ref & ~x.carry & ~x.open_under & (td >= 0) & (td == x.m)
    x["restricted"] = x.carry | x.open_under | x.trip_before
    x["state"] = np.select([~ref, x.carry, x.open_under, x.trip_before, x.trip_same_min],
                           ["no_ref", "CARRY", "OPEN-UNDER", "TRIPPED-EARLIER", "same-minute"], "free")
    x["scored_session"] = x[day_col].map(lambda d: d in ses.index and str(ses.loc[d, "scored"]) == "True")
    return x


def dstat(v, by):
    g = pd.DataFrame({"v": v, "d": by}).dropna().groupby("d").v.agg(["sum", "count", "mean"])
    n, T, tot = int(g["count"].sum()), len(g), float(g["sum"].sum())
    if n == 0:
        return dict(n=0, sessions=0)
    o = g.sort_values("sum", ascending=False)
    dm = g["mean"].to_numpy()
    se = dm.std(ddof=1) / np.sqrt(T) if T > 1 else np.nan
    return dict(n=n, sessions=T, avg_R=tot / n, total_R=tot,
                wo_best=(tot - o["sum"].iloc[0]) / (n - o["count"].iloc[0]) if T > 1 else np.nan,
                wo_top2=(tot - o["sum"].iloc[:2].sum()) / (n - o["count"].iloc[:2].sum()) if T > 2 else np.nan,
                best_day_share=float(o["sum"].iloc[0] / tot) if tot > 0 else np.nan,
                day_t=float(dm.mean() / se) if T > 1 and se > 0 else np.nan)


res = {}
# ---------------------------------------------------------------- Live paper short trades
live = tr[tr.kind == "paper"].copy()
live["R"] = MC.cost_r_lr8(live, CFG)
live["risk_bp"] = (live.entry - live.stop).abs() / live.entry * 1e4
def _meta(s):
    try:
        return json.JSONDecoder().raw_decode(s)[0] if isinstance(s, str) and s.startswith("{") else {}
    except ValueError:
        return {}


meta = live.meta.map(_meta)
live["spread_bps"] = meta.map(lambda m: m.get("spread_bps"))
live = state(live, "date", "entry_time")
live["from_0950"] = live.m >= 20
rows = []
for nm, d in (("all Live short trades", live), ("restricted at entry (carry / open-under / tripped earlier)", live[live.restricted]),
              ("  of which CARRY", live[live.state == "CARRY"]), ("  of which OPEN-UNDER", live[live.state == "OPEN-UNDER"]),
              ("  of which TRIPPED-EARLIER today", live[live.state == "TRIPPED-EARLIER"]),
              ("tripped in the entry minute (ambiguous)", live[live.state == "same-minute"]),
              ("free of the restriction", live[live.state == "free"]), ("no reference close", live[live.state == "no_ref"])):
    st = dstat(d.R, d.date)
    rows.append(dict(group=nm, **st, share_of_trades=len(d) / len(live), median_spread_bps=d.spread_bps.median(),
                     mean_spread_bps=d.spread_bps.mean(), p90_spread_bps=d.spread_bps.quantile(.9) if len(d) else np.nan,
                     median_slip_bps=d.slip_bps.median(), median_risk_bp=d.risk_bp.median(),
                     spread_over_1R=(d.spread_bps / d.risk_bp).median()))
t1 = pd.DataFrame(rows)
t1.to_csv(f"{OUT}/01a_live_short_trades_by_restriction.csv", index=False, float_format="%.4f")
print(t1.to_string())
res["live_short_trades"] = len(live)
res["live_short_restricted"] = int(live.restricted.sum())
res["live_sessions"] = int(live.date.nunique())
res["live_sessions_with_restricted_fill"] = int(live[live.restricted].date.nunique())
live[live.restricted | (live.state == "same-minute")][["date", "symbol", "strategy", "entry_time", "m", "entry", "pc", "o_first",
    "tdn_1000", "state", "exit_reason", "R", "spread_bps", "slip_bps"]].to_csv(f"{OUT}/01b_live_restricted_fills.csv", index=False,
                                                                           float_format="%.4f")
bs = live.groupby("strategy").agg(n=("R", "size"), restricted=("restricted", "sum")).assign(
    share=lambda x: x.restricted / x.n).sort_values("restricted", ascending=False)
bs.head(25).to_csv(f"{OUT}/01c_live_restricted_by_setup.csv", float_format="%.4f")
print(bs.head(12).to_string())

# ---------------------------------------------------------------- signals: what the Live gates did with restricted names
s1 = state(sg[sg.kind == "paper"].copy(), "day", "ts")
s1["what"] = np.where(s1.status == "submitted", "submitted", np.where(s1.reason.str.contains("ETB", na=False), "skip: not shortable/ETB",
               np.where(s1.reason.str.contains("spread|cost filter", na=False), "skip: spread / cost filter", "skip: other (risk, caps, halt)")))
fun = s1.groupby(["restricted", "what"]).size().unstack(fill_value=0)
fun["total"] = fun.sum(axis=1)
fun.to_csv(f"{OUT}/01d_live_short_signals_funnel.csv")
print(fun.to_string())
res["signals_short"] = len(s1)
res["signals_restricted"] = int(s1.restricted.sum())
res["rejected_status_rows"] = int((sg.status == "rejected").sum())
res["reasons_with_restrict_words"] = int(sg.reason.fillna("").str.contains("restrict|SSR|uptick|short sale", case=False).sum())

# ---------------------------------------------------------------- the dated borrow flag against the Live ETB gate
snap = pd.read_parquet(f"{S}/panel/borrow_snapshots.parquet")
snap["ok"] = snap.shortable.astype(bool) & snap.easy_to_borrow.astype(bool)
sd = sorted(snap.snap_date.astype(str).unique())
s1["gate_etb_skip"] = s1.what == "skip: not shortable/ETB"
s1["gate_passed_etb"] = ~s1.gate_etb_skip & ~s1.reason.fillna("").str.contains("shorts disabled|halted|position mismatch|burst|split-tape")
cmp_ = []
for d, g in s1.groupby("day"):
    if d not in sd:
        continue
    k = snap[snap.snap_date.astype(str) == d].set_index("symbol").ok
    prev = [x for x in sd if x < d]
    kp = snap[snap.snap_date.astype(str) == prev[-1]].set_index("symbol").ok if prev else None
    u = g.drop_duplicates(["symbol", "gate_etb_skip"])
    u = u.assign(snap_ok=u.symbol.map(k), prev_ok=u.symbol.map(kp) if kp is not None else np.nan)
    cmp_.append(u)
c = pd.concat(cmp_)
# only signals whose ETB state the runner actually evaluated: ETB skip (gate False) or submitted (gate True)
ev = c[c.gate_etb_skip | (c.status == "submitted")].copy()
ev["gate_ok"] = ~ev.gate_etb_skip
tab = ev.assign(snap=ev.snap_ok.map({True: "snapshot ok", False: "snapshot not ok"}).fillna("not in snapshot")).groupby(
    ["gate_ok", "snap"]).size().unstack(fill_value=0)
tab.to_csv(f"{OUT}/01e_live_etb_gate_vs_dated_snapshot.csv")
print(tab.to_string())
tabp = ev.assign(snap=ev.prev_ok.map({True: "prev snapshot ok", False: "prev snapshot not ok"}).fillna("not in prev snapshot")).groupby(
    ["gate_ok", "snap"]).size().unstack(fill_value=0)
tabp.to_csv(f"{OUT}/01f_live_etb_gate_vs_previous_snapshot.csv")
print(tabp.to_string())
res["etb_compare_symbol_days"] = len(ev)
# day-to-day flips of the flag itself
fl = []
for a, b in zip(sd[:-1], sd[1:]):
    x = snap[snap.snap_date.astype(str) == a].set_index("symbol").ok
    y = snap[snap.snap_date.astype(str) == b].set_index("symbol").ok
    j = pd.concat([x.rename("a"), y.rename("b")], axis=1, join="inner")
    fl.append(dict(a=a, b=b, both=len(j), flips=int((j.a != j.b).sum()), ok_to_not=int((j.a & ~j.b).sum()), not_to_ok=int((~j.a & j.b).sum())))
fl = pd.DataFrame(fl)
fl.to_csv(f"{OUT}/01g_borrow_flag_day_to_day_flips.csv", index=False)
res["flag_flip_rate_per_day"] = float(fl.flips.sum() / fl.both.sum())
res["flag_flips_per_day_mean"] = float(fl.flips.mean())

# ---------------------------------------------------------------- Live cost check for the lane-C trade form
lv = live[live.from_0950 & live.spread_bps.notna()]
e = lv[(lv.m >= 20) & (lv.m <= 26)]
stops = live[live.exit_reason == "stop"]
res["live_entry_0950_0956"] = dict(n=len(e), median_spread_bps=float(e.spread_bps.median()), mean_spread_bps=float(e.spread_bps.mean()),
                                   half_spread_mean_bps=float(e.spread_bps.mean() / 2), median_risk_bp=float(e.risk_bp.median()),
                                   mean_spread_over_1R=float((e.spread_bps / e.risk_bp).mean()))
res["live_all_short_entries"] = dict(n=len(lv), median_spread_bps=float(lv.spread_bps.median()), mean_spread_bps=float(lv.spread_bps.mean()),
                                     mean_spread_over_1R=float((lv.spread_bps / lv.risk_bp).mean()))
res["live_stop_exits"] = dict(n=len(stops), median_paper_slip_past_stop_bps=float(((stops.exit - stops.stop) / stops.stop * 1e4).median()),
                              mean_paper_slip_past_stop_bps=float(((stops.exit - stops.stop) / stops.stop * 1e4).mean()),
                              stop_rate=float(len(stops) / len(live)))
res["live_R_lr8_all_shorts"] = dstat(live.R, live.date)
json.dump(res, open(f"{OUT}/01_counts.json", "w"), indent=1, default=float)
print(json.dumps(res, indent=1, default=float))
