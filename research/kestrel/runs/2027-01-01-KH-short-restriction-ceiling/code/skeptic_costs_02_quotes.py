"""KH-16 skeptic (costs) 02 — a small paced sample of Alpaca SIP quotes (GET only, historical) for (A) names around
the minute they trip the -10% line against their matched near-line controls and (B) the lane-C list names at the
09:51 entry. Educational only - not financial advice.

Source label: Alpaca SIP quotes sample (historical NBBO records, read-only GET /v2/stocks/{symbol}/quotes), joined to
the bar-study panel. Sessions: Live tier of the holdout only (2026-10-06..2026-12-23). Keys from the environment,
never printed or written. Pace: <= 45 requests a minute. Post hoc, exploratory: counted, never a finalist.
A point reading = the median quoted spread of the first up-to-100 NBBO records in the 60 seconds from the stamp.
"""
import json, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

S, OUT = "/home/user/kh16-scratch", sys.argv[1]
CACHE = f"{S}/skc/quotes_cache.jsonl"
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"],
     "User-Agent": "research-client"}
NY, UTC = ZoneInfo("America/New_York"), ZoneInfo("UTC")
RNG = np.random.default_rng(16)
N_TRIP, N_TAKE = 110, 110

cache = {}
if os.path.exists(CACHE):
    for ln in open(CACHE):
        r = json.loads(ln)
        cache[(r["sym"], r["day"], r["m"])] = r
n_req, t_win = [0], [time.time(), 0]


def point(sym, day, m):
    """median quoted spread (bp of the mid) of the first <=100 NBBO records in the minute starting 09:30 + m."""
    k = (sym, day, int(m))
    if k in cache:
        return cache[k]
    if t_win[1] >= 45:                                  # pace: 45 requests a minute at most
        time.sleep(max(0.0, 61 - (time.time() - t_win[0])))
        t_win[0], t_win[1] = time.time(), 0
    t0 = datetime.fromisoformat(day).replace(hour=9, minute=30, tzinfo=NY) + timedelta(minutes=int(m))
    q = urllib.parse.urlencode({"start": t0.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                "end": (t0 + timedelta(seconds=60)).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                "limit": 100, "feed": "sip"})
    rec = {"sym": sym, "day": day, "m": int(m), "n": 0}
    try:
        t_win[1] += 1
        n_req[0] += 1
        with urllib.request.urlopen(urllib.request.Request(
                f"https://data.alpaca.markets/v2/stocks/{urllib.parse.quote(sym)}/quotes?{q}", headers=H), timeout=30) as r:
            qs = json.loads(r.read()).get("quotes") or []
        v = [(x["bp"], x["ap"], x.get("bs", 0), x.get("as", 0)) for x in qs if x.get("bp", 0) > 0 and x.get("ap", 0) > x.get("bp", 0)]
        if v:
            a = np.array(v, float)
            mid = (a[:, 0] + a[:, 1]) / 2
            rec.update(n=len(v), spread_bp=float(np.median((a[:, 1] - a[:, 0]) / mid * 1e4)),
                       spread_c=float(np.median(a[:, 1] - a[:, 0]) * 100), mid=float(np.median(mid)),
                       bid_sz=float(np.median(a[:, 2])), ask_sz=float(np.median(a[:, 3])),
                       locked_or_crossed=int(len(qs) - len(v)))
    except Exception as e:                               # noqa: BLE001
        rec["err"] = type(e).__name__ + ":" + str(getattr(e, "code", ""))
        if getattr(e, "code", None) == 429:
            time.sleep(30)
    cache[k] = rec
    with open(CACHE, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


# ------------------------------------------------------------------ sample A: trips and their first control
P = pd.read_parquet(f"{S}/panel/holdout_outcomes_pairs.parquet")
P = P[(P.kind == "main") & (P.tier == "live") & (P.ctl_rank == 1)]
assert P.session.min() >= "2026-10-06" and P.session.max() <= "2026-12-23"
P = P.sample(n=min(N_TRIP, len(P)), random_state=16).sort_values(["session", "x_symbol"]).reset_index(drop=True)
nm = pd.read_parquet(f"{S}/panel/holdout_outcomes_names.parquet", columns=[
    "session", "symbol", "tier", "in_uliq", "atr14", "pc", "m_e", "p_e", "r_e", "ref_ok", "state", "rdn950_rk", "dn950_rank",
    "dn950_left_atr", "borrow_ok", "borrow_known", "common", "hs_x_bp", "cost_quote_bp", "cost_lr8_bp", "one_r", "ts_valid", "shortable950"])
nm = nm[(nm.tier == "live") & nm.in_uliq]
atr = nm.set_index(["session", "symbol"])[["atr14", "pc", "hs_x_bp"]]
rowsA = []
for r in P.itertuples():
    for role, sym, m in (("trip", r.x_symbol, r.x_m), ("control", r.ctl_symbol, r.ctl_m)):
        for off, tag in ((-1, "minute before"), (1, "minute after"), (5, "5 minutes after")):
            mm = int(m) + off
            if mm < 0 or mm > 389:
                continue
            q = point(sym, r.session, mm)
            a = atr.loc[(r.session, sym)] if (r.session, sym) in atr.index else None
            rowsA.append(dict(session=r.session, pair_x=r.x_symbol, role=role, symbol=sym, event_m=int(m), at=tag, **{
                k: q.get(k) for k in ("n", "spread_bp", "spread_c", "mid", "bid_sz", "ask_sz")},
                one_r_bp=(0.25 * a.atr14 / a.pc * 1e4) if a is not None else np.nan,
                hs1121_bp=a.hs_x_bp if a is not None else np.nan))
A = pd.DataFrame(rowsA)
A["spread_over_1R"] = A.spread_bp / A.one_r_bp
A.to_csv(f"{OUT}/02a_quotes_trip_vs_control_rows.csv", index=False, float_format="%.4f")
ga = A.dropna(subset=["spread_bp"]).groupby(["role", "at"]).agg(
    n=("spread_bp", "size"), sessions=("session", "nunique"), median_bp=("spread_bp", "median"), mean_bp=("spread_bp", "mean"),
    p90_bp=("spread_bp", lambda x: x.quantile(.9)), median_cents=("spread_c", "median"),
    median_spread_over_1R=("spread_over_1R", "median"), mean_spread_over_1R=("spread_over_1R", "mean"),
    share_over_30bp=("spread_bp", lambda x: (x > 30).mean()), share_over_quarter_R=("spread_over_1R", lambda x: (x > 0.25).mean()),
    median_bid_size=("bid_sz", "median")).reset_index()
ga.to_csv(f"{OUT}/02b_quotes_trip_vs_control_summary.csv", index=False, float_format="%.4f")
print(ga.to_string())
# paired per session: trip minus its control, minute after
w = A[A["at"] == "minute after"].pivot_table(index=["session", "pair_x"], columns="role", values="spread_bp").dropna()
d = (w.trip - w.control).groupby("session").mean()
print("paired trip - control, minute after, bp: mean %.2f  sessions %d  day t %.2f  (pairs %d)" % (
    d.mean(), len(d), d.mean() / (d.std(ddof=1) / np.sqrt(len(d))), len(w)))

# ------------------------------------------------------------------ sample B: lane-C denominator names at the entry minute
b = nm[(nm.rdn950_rk >= 0) & (nm.rdn950_rk < 50) & nm.dn950_rank.between(1, 25) & nm.ref_ok.fillna(False).astype(bool)
       & (nm.dn950_left_atr >= 0.25) & (nm.m_e >= 0) & (nm.session != "2026-10-06")].copy()
b["restricted"] = b.r_e.fillna(False).astype(bool)
b["bor"] = b.borrow_ok.fillna(False).astype(bool)
b["grp"] = np.where(b.restricted, "restricted at the entry", np.where(~b.bor, "free, not borrowable", "takeable"))
tk = b[b.grp == "takeable"]
pick = pd.concat([b[b.grp != "takeable"], tk.sample(n=min(N_TAKE, len(tk)), random_state=16)]).sort_values(["session", "symbol"])
rowsB = []
for r in pick.itertuples():
    q = point(r.symbol, r.session, int(r.m_e))
    rowsB.append(dict(session=r.session, symbol=r.symbol, grp=r.grp, state=r.state, m_e=int(r.m_e), one_r_bp=r.one_r / r.p_e * 1e4,
                      hs1121_bp=r.hs_x_bp, **{k: q.get(k) for k in ("n", "spread_bp", "spread_c", "mid", "bid_sz")}))
B = pd.DataFrame(rowsB)
B["spread_over_1R"] = B.spread_bp / B.one_r_bp
B["half_vs_1121"] = (B.spread_bp / 2) / B.hs1121_bp
B["gate_pass"] = (B.spread_bp <= 30) & (B.spread_over_1R <= 0.25)       # live.max_spread_bps 30, max_spread_risk_frac 0.25
B.to_csv(f"{OUT}/02c_quotes_entry_0951_rows.csv", index=False, float_format="%.4f")
gb = B.dropna(subset=["spread_bp"]).groupby("grp").agg(
    n=("spread_bp", "size"), sessions=("session", "nunique"), median_bp=("spread_bp", "median"), mean_bp=("spread_bp", "mean"),
    p90_bp=("spread_bp", lambda x: x.quantile(.9)), mean_half_bp=("spread_bp", lambda x: x.mean() / 2),
    mean_1121_half_bp=("hs1121_bp", "mean"), median_half_over_1121=("half_vs_1121", "median"),
    mean_spread_over_1R=("spread_over_1R", "mean"), median_spread_over_1R=("spread_over_1R", "median"),
    gate_pass_share=("gate_pass", "mean")).reset_index()
gb.to_csv(f"{OUT}/02d_quotes_entry_0951_summary.csv", index=False, float_format="%.4f")
print(gb.to_string())
json.dump({"requests_this_run": n_req[0], "cached_points": len(cache), "pairs_sampled": len(P), "entry_names_sampled": len(pick),
           "c1_denominator_names": len(b), "by_group_all": b.grp.value_counts().to_dict(),
           "no_quote_points": int(sum(1 for v in cache.values() if not v.get("n")))},
          open(f"{OUT}/02_counts.json", "w"), indent=1)
print("requests", n_req[0])
