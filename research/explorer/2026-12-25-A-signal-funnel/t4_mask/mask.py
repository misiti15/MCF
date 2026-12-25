"""A9 track T4: which LATER gates (code order) would also have stopped each blocked opportunity. NO R is read or computed.

Source: Live journals (run 1 signal rows, recorded quotes; run 1 trade entry / exit TIMES only, for lots held), frozen
setups (gate limits), pack bars (volume and price at the decision). Educational only - not financial advice.
Run: PYTHONPATH=/home/user/MCF python mask.py [scratchpad root]"""
import json
import os
import sqlite3
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

S = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/-home-user-MCF/b03ec55f-b97e-5313-87fe-06ca5bec3d9b/scratchpad"
OUT = os.path.dirname(os.path.abspath(__file__))
ACC = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]
D0, D1 = "2026-12-02", "2026-12-24"
MAX_BPS, MAX_FRAC = 30, 0.25
ORDER = {"MISSED": 0, "MISMATCH": 1, "BURST": 2, "BORROW": 3, "HALTED": 4, "MIN-PRICE": 5, "DAILY-STOP": 6, "HELD": 7,
         "PASSED-REF": 8, "XCHECK": 9, "SPREAD": 10, "SPREAD-STOP": 11, "COST": 12, "PASSED-QUOTE": 13, "SIZE": 14, "TAKEN": 15}
MAIN = ["borrow", "min_price", "passed_ref", "spread", "spread_stop", "cost", "passed_quote", "size"]   # -> masked
STATE = ["halted", "daily_stop", "held"]                                                               # -> masked_plus_state
POS = {"borrow": 3, "halted": 4, "min_price": 5, "daily_stop": 6, "held": 7, "passed_ref": 8, "spread": 10,
       "spread_stop": 11, "cost": 12, "passed_quote": 13, "size": 14}
DELAY = 55     # s from poll start to quote read (build/README: arena median 54 s)
NEAR = 1800    # AMENDMENTS 22


def gate(st, r):
    r = str(r)
    if st == "submitted" or st == "rejected":
        return "TAKEN"
    for p, g in [("spread is", "SPREAD-STOP"), ("spread ", "SPREAD"), ("cost filter", "COST"), ("setup daily loss", "DAILY-STOP"),
                 ("burst", "BURST"), ("not shortable", "BORROW"), ("opposite", "HELD"), ("lot cap", "HELD"), ("max lots", "HELD"),
                 ("twin", "HELD"), ("already in", "HELD"), ("max pos", "HELD"), ("max conc", "HELD"), ("halted", "HALTED"),
                 ("daily loss limit", "HALTED"), ("size < 1", "SIZE"), ("missed", "MISSED"), ("crosscheck", "XCHECK"),
                 ("no quote", "XCHECK"), ("no two", "XCHECK"), ("position mis", "MISMATCH"), ("price already", "PASSED-REF"),
                 ("target passed", "PASSED-QUOTE"), ("stop passed", "PASSED-QUOTE"), ("price below", "MIN-PRICE")]:
        if r.startswith(p):
            return g
    return "HALTED" if "loss limit" in r or "shock" in r.lower() else "?" + r


def pr(truth, pred):
    t, p = np.asarray(truth, bool), np.asarray(pred, bool)
    tp = int((t & p).sum())
    return {"n": len(t), "true": int(t.sum()), "pred": int(p.sum()), "tp": tp,
            "precision": round(tp / p.sum(), 3) if p.sum() else None, "recall": round(tp / t.sum(), 3) if t.sum() else None,
            "accuracy": round(float((t == p).mean()), 3) if len(t) else None}


# ---------------------------------------------------------------- load
sig, trd, lim, tw = [], [], {}, {}
for a in ACC:
    c = sqlite3.connect(f"file:{S}/tree/{a}/journal.db?mode=ro", uri=True)
    x = pd.read_sql("select id,day,ts,symbol,strategy,side,ref_price ref,stop,target,status,reason,qty,info from signals "
                    "where run_id=1 and day between ? and ?", c, params=(D0, D1))
    y = pd.read_sql("select date day,symbol,strategy,side,entry_time,exit_time from trades where run_id=1 "
                    "and date between ? and ?", c, params=(D0, D1))
    c.close()
    x["account"] = y["account"] = a
    sig.append(x)
    trd.append(y)
    for d in x.day.unique():
        f = json.load(open(f"{S}/tree/{a}/setups/{d}.json"))
        lim[a, d] = f["live"].get("max_stop_cost_r")
        for k, v in f["strategies"].items():
            if "max_stop_cost_r" in v:
                lim[a, d, k] = v["max_stop_cost_r"]
            tw[a, d, k] = "g:" + v["twin_group"] if v.get("twin_group") else (k[:-3] if k.endswith("-FD") else k)
s, t = pd.concat(sig, ignore_index=True), pd.concat(trd, ignore_index=True)
info = [json.loads(i) if i else {} for i in s["info"]]
for k in ("bid", "ask", "cap_qty", "size_capped_from", "bar_time"):
    s[k] = [i.get(k) for i in info]
    if k != "bar_time":
        s[k] = pd.to_numeric(s[k])
s["g"] = [gate(a, b) for a, b in zip(s.status, s.reason)]
assert not s.g.str.startswith("?").any(), s[s.g.str.startswith("?")].reason.unique()
s["gp"] = s.g.map(ORDER)
s["sec"] = pd.to_datetime(s.ts, utc=True, format="ISO8601").astype("datetime64[ns, UTC]").astype("int64") / 1e9
for c in ("entry_time", "exit_time"):
    t[c] = pd.to_datetime(t[c], utc=True, format="ISO8601").astype("datetime64[ns, UTC]").astype("int64") / 1e9

o = pd.read_csv(f"{OUT}/../build/opps.csv.gz", dtype={"bar_time": str},
                usecols=["opp_id", "account", "arena", "gate", "gate_sub", "delayed", "signal_id", "first_ts_et", "r_partial_pack"])
key = s.set_index(["account", "id"])
# work rows = every opportunity's representing row + the first blocked row of every delayed one (AMENDMENTS 17)
w = o.assign(kind=np.where(o.gate == "TAKEN", "taken", "blocked"))
w = w.join(key, on=["account", "signal_id"], rsuffix="_s")
w["setup_day"] = w.account + "|" + w.day + "|" + w.strategy
dl = o[o.delayed].copy()
meta = w.set_index("opp_id")
rows = []
for r in dl.itertuples():
    m = meta.loc[r.opp_id]
    z = s[(s.account == r.account) & (s.ts == r.first_ts_et) & (s.symbol == m.symbol) & (s.strategy == m.strategy) & (s.side == m.side)]
    assert len(z) == 1
    rows.append({**z.iloc[0].to_dict(), "opp_id": r.opp_id, "arena": r.arena, "gate": z.iloc[0].g, "gate_sub": "", "delayed": True,
                 "signal_id": z.iloc[0].id, "r_partial_pack": r.r_partial_pack, "kind": "delayed_first",
                 "setup_day": f"{m.account}|{m.day}|{m.strategy}"})
w = pd.concat([w, pd.DataFrame(rows)], ignore_index=True)
w["pos"] = w.g.map(ORDER)
w["risk"] = (w.ref - w.stop).abs()

# ---------------------------------------------------------------- quotes: own, else nearest of the symbol, any account
P = s[s.bid.gt(0) & (s.ask >= s.bid) & (s.g != "XCHECK")].copy()
P["bps"] = ((P.ask - P.bid) / ((P.ask + P.bid) / 2) * 1e4).round(1)
pool = {k: (v.sec.to_numpy(), v.bps.to_numpy(), v.account.to_numpy(), v.strategy.to_numpy())
        for k, v in P.sort_values("sec").groupby(["day", "symbol"])}


def nearest(r, mode):
    """(bps, dt) of the nearest other quote. mode 'near' = nearest in time, 'past' = latest earlier one within 30 min first.
    The row's own poll (same account and moment) and its own setup are left out, so validation never sees itself."""
    p = pool.get((r.day, r.symbol))
    if p is None:
        return np.nan, np.nan
    dt = p[0] - r.sec
    ok = ~((p[2] == r.account) & (np.abs(dt) < 1e-3)) & ~((p[2] == r.account) & (p[3] == r.strategy))
    if r.own == 0:
        ok = np.ones(len(dt), bool)       # a real target has no own quote: every record of the symbol is evidence
    if not ok.any():
        return np.nan, np.nan
    c = np.abs(dt) + np.where(ok, 0, 1e9)
    if mode == "past":
        c = c + np.where((dt <= 0) & (dt >= -NEAR), 0, 1e6)
    i = int(np.argmin(c))
    return p[1][i], dt[i]


w["own"] = (w.bid.gt(0) & (w.ask >= w.bid)).astype(int)
w["own_bps"] = ((w.ask - w.bid) / ((w.ask + w.bid) / 2) * 1e4).round(1).where(w.own == 1)
for m in ("near", "past"):
    z = [nearest(r, m) for r in w.itertuples()]
    w[f"{m}_bps"], w[f"{m}_dt"] = [i[0] for i in z], [i[1] for i in z]
w["q_src"] = np.select([w.own == 1, w.near_dt.abs() <= NEAR, w.near_dt.notna()], ["own", "near30", "sameday"], "none")
w["q_bps"] = np.where(w.own == 1, w.own_bps, w.near_bps)

# ---------------------------------------------------------------- bars: volume of the last 5 one-minute bars, price at +55 s
w["vol5"] = np.nan
w["px_dec"] = np.nan
for d, g in w.groupby("day"):
    f = f"{S}/bars/1min-{d}.parquet"
    b = pq.read_table(f, columns=["symbol", "ts", "open", "close", "volume"],
                      filters=[("symbol", "in", sorted(g.symbol.unique()))]).to_pandas()
    b["symbol"] = b.symbol.astype(str)
    b["m"] = b.ts.astype("datetime64[ns, UTC]").astype("int64") / 1e9
    b = b.sort_values(["symbol", "m"])
    open_s = pd.Timestamp(f"{d} 09:30", tz="America/New_York").timestamp()
    B = {k: (v.m.to_numpy(), v.open.to_numpy(), v.close.to_numpy(), v.volume.to_numpy()) for k, v in b[b.m >= open_s].groupby("symbol")}
    for r in g.itertuples():
        v = B.get(r.symbol)
        if v is None:
            continue
        end = np.nan if not isinstance(r.bar_time, str) else pd.Timestamp(f"{d} {r.bar_time[:2]}:{r.bar_time[2:]}", tz="America/New_York").timestamp()
        i = np.searchsorted(v[0], end, "right") if end == end else 0
        if i > 0 and end - v[0][i - 1] <= 600:
            w.at[r.Index, "vol5"] = v[3][max(0, i - 5):i].mean()
        x = r.sec + DELAY
        j = np.searchsorted(v[0], x, "right") - 1
        if j >= 0 and x - v[0][j] <= 600:
            w.at[r.Index, "px_dec"] = v[1][j] if x - v[0][j] < 60 else v[2][j]

# ---------------------------------------------------------------- equity per account-day, backed out of whole-share sizes
SZ = {True: dict(a=.00125, k=2 / 400, m=3, c=.01)}        # U2 (config/account_*.yaml)
cfgy = json.loads(json.dumps(__import__("yaml").safe_load(open("/home/user/MCF/config/account_graveyard.yaml"))["account"]))
dfl = __import__("yaml").safe_load(open("/home/user/MCF/config/default.yaml"))["account"]
gy = {**dfl, **cfgy}
SZ[False] = dict(a=gy["risk_per_trade_pct"] / 100, k=gy["buying_power_multiple"] / gy["slots"], m=int(gy.get("min_shares") or 0),
                 c=float(gy.get("min_shares_notional_pct") or 0) / 100)


def shares(eq, ps, px, z):
    n = np.floor(np.minimum(eq * z["a"] / ps, eq * z["k"] / px))
    if z["m"]:
        n = np.where(n < z["m"], np.maximum(n, np.minimum(np.minimum(z["m"], np.floor(eq * z["c"] / px)), np.floor(eq * z["a"] / ps))), n)
    return n


u = s[(s.status == "submitted")].copy()
u["n"] = u.size_capped_from.fillna(u.qty)
u["ps"] = (u.ref - u.stop).abs()
u = u[(u.n >= 5) & (u.ps > 0)]
eq = {}
for (a, d), g in u.groupby(["account", "day"]):
    z = SZ[a != "graveyard"]
    lo = np.maximum(g.n * g.ps / z["a"], g.n * g.ref / z["k"])
    hi = np.maximum((g.n + 1) * g.ps / z["a"], (g.n + 1) * g.ref / z["k"])
    eq[a, d] = float((np.quantile(lo, .99) + np.quantile(hi, .01)) / 2)
for a in ACC:                                   # a day without fills of 5+ shares: the account's median
    med = np.median([v for k, v in eq.items() if k[0] == a])
    for d in s.day.unique():
        eq.setdefault((a, d), float(med))
w["equity"] = [eq[k] for k in zip(w.account, w.day)]
n_sz = np.where(w.arena, shares(w.equity, w.risk.clip(lower=1e-9), w.ref, SZ[True]), shares(w.equity, w.risk.clip(lower=1e-9), w.ref, SZ[False]))
w["cap_est"] = np.floor(.10 * w.vol5)

# ---------------------------------------------------------------- would-stop value per gate: 1 / 0 / nan (unknown)
V = pd.DataFrame(index=w.index)
one = .01 + w.ref * 1e-4
w["cost_r"] = ((2 * one + .02) / w.risk.where(w.risk > 0)).round(3)
w["lim"] = [lim.get((a, d, k), lim[a, d]) for a, d, k in zip(w.account, w.day, w.strategy)]
w["lim"] = pd.to_numeric(w["lim"])
raw_cost = (2 * one + .02) / w.risk.where(w.risk > 0)
V["cost"] = np.where(w.lim.isna(), 0, (raw_cost > w.lim).astype(float))
V["min_price"] = (w.ref < 5).astype(float)
V["passed_ref"] = ((w.side * (w.ref - w.stop) <= 0) | (w.target.notna() & (w.side * (w.target - w.ref) <= 0))).astype(float)


def spread_vals(bps):
    ok = bps.notna()
    return (bps > MAX_BPS).astype(float).where(ok), (bps / 1e4 * w.ref / w.risk.where(w.risk > 0) > MAX_FRAC).astype(float).where(ok)


sp_l, ss_l = spread_vals(pd.Series(w.q_bps, index=w.index))                    # loose: any same-day quote
own = w.own == 1
ss_own = ((w.ask - w.bid) / w.risk.where(w.risk > 0) > MAX_FRAC).astype(float)
ss_l = ss_l.where(~own, ss_own)
strict = w.q_src.isin(["own", "near30"])
V["spread"], V["spread_stop"] = sp_l.where(strict), ss_l.where(strict)


def passed_q(fill, ext):
    return ((w.target.notna() & (w.side * (w.target - fill) <= .01)) | (w.side * (ext - w.stop) <= .01)).astype(float)


pq_own = passed_q(w.ask.where(w.side == 1, w.bid), w.bid.where(w.side == 1, w.ask))
half = pd.Series(w.q_bps, index=w.index).fillna(8) / 2e4 * w.ref
w["pq_src"] = np.select([own, w.px_dec.notna()], ["own", "bar"], "ref")
base = w.px_dec.fillna(w.ref)
pq_bar = passed_q(base + w.side * half, base - w.side * half)
pq_ref = passed_q(w.ref + w.side * half, w.ref - w.side * half)
V["passed_quote"] = np.where(own, pq_own, pq_bar)
cap = w.cap_qty.where(w.cap_qty.notna(), w.cap_est)
V["size"] = ((n_sz < 1) | (cap.fillna(1e9) < 1)).astype(float)
w["size_src"] = np.where(w.cap_qty.notna(), "own_cap", np.where(w.cap_est.notna(), "bars", "slot_only"))

# borrow: other setups' same-day journal rows of the symbol (any account), nearest in time
sh = s[(s.side == -1) & (s.gp >= 3)]
bp = {k: (v.sec.to_numpy(), (v.g == "BORROW").to_numpy(), v.account.to_numpy(), v.strategy.to_numpy()) for k, v in sh.groupby(["day", "symbol"])}
bv = []
for r in w.itertuples():
    p = bp.get((r.day, r.symbol)) if r.side == -1 else None
    if r.side == 1:
        bv.append(0.)
    elif p is None:
        bv.append(np.nan)
    else:
        ok = np.ones(len(p[0]), bool) if r.pos < 3 else ~((p[2] == r.account) & (p[3] == r.strategy))
        bv.append(float(p[1][np.argmin(np.abs(p[0] - r.sec) + np.where(ok, 0, 1e9))]) if ok.any() else np.nan)
V["borrow"] = bv

# state gates (journal evidence only)
stop_t = s[s.g == "DAILY-STOP"].groupby(["account", "day", "strategy"]).sec.min().to_dict()
past_stop = s[s.gp >= 7].groupby(["account", "day", "strategy"]).sec.max().to_dict()
halt_t = s[s.g == "HALTED"].groupby(["account", "day"]).sec.min().to_dict()
past_halt = s[s.gp >= 5].groupby(["account", "day"]).sec.max().to_dict()
kk = list(zip(w.account, w.day, w.strategy, w.sec))
V["daily_stop"] = [1. if stop_t.get(k[:3], 9e18) <= k[3] else 0. if past_stop.get(k[:3], 0) >= k[3] else np.nan for k in kk]
V["halted"] = [0. if past_halt.get(k[:2], 0) >= k[3] else 1. if halt_t.get(k[:2], 9e18) <= k[3] else np.nan for k in kk]
lots = {k: v for k, v in t.groupby(["account", "day", "symbol"])}
hv = []
for r in w.itertuples():
    v = lots.get((r.account, r.day, r.symbol))
    if v is None:
        hv.append(0.)
        continue
    h = v[(v.entry_time <= r.sec) & (v.exit_time > r.sec)]
    me = tw.get((r.account, r.day, r.strategy), r.strategy)
    twin = any(x.strategy != r.strategy and tw.get((r.account, r.day, x.strategy), x.strategy) == me and x.side == r.side for x in h.itertuples())
    hv.append(float(bool(len(h) and ((h.side != r.side).any() or len(h) >= 3 or twin))))
V["held"] = hv

# ---------------------------------------------------------------- validation (truth = the row's own gate outcome)
val = {}
q = w[own & w.pos.ge(9) & (w.kind != "delayed_first")].copy()          # truth from the row's own quote; each opportunity once
q["t_sp"], q["t_ss"] = q.own_bps > MAX_BPS, ss_own[q.index] == 1
j = q[q.pos >= 10]
val["own_quote_reproduces_SPREAD"] = pr(j.g == "SPREAD", j.t_sp)
j = j[j.pos >= 11]
val["own_quote_reproduces_SPREAD-STOP"] = pr(j.g == "SPREAD-STOP", j.t_ss)
j = j[(j.pos >= 12)]
val["COST_formula_vs_actual"] = pr(j.g == "COST", V.cost[j.index] == 1)
j = j[j.pos >= 13]
val["PASSED-QUOTE_own_quote"] = pr(j.g == "PASSED-QUOTE", pq_own[j.index] == 1)
val["PASSED-QUOTE_bar_price"] = pr(j.g == "PASSED-QUOTE", pq_bar[j.index] == 1)
val["PASSED-QUOTE_ref_price"] = pr(j.g == "PASSED-QUOTE", pq_ref[j.index] == 1)
j2 = w[(w.pos >= 14)]
val["SIZE_estimate_vs_actual"] = pr(j2.g == "SIZE", (n_sz[j2.index] < 1) | (w.cap_est[j2.index].fillna(1e9) < 1))
jj = j2[j2.cap_qty.notna() & j2.cap_est.notna() & (j2.cap_qty > 0) & (j2.cap_est > 0)]
rr = jj.cap_est / jj.cap_qty
val["liquidity_cap_bars_over_journal"] = {"n": len(jj), "median": round(float(rr.median()), 3), "p05": round(float(rr.quantile(.05)), 3), "p95": round(float(rr.quantile(.95)), 3)}
ok = j2[j2.kind == "taken"]
real = ok.size_capped_from.fillna(ok.qty)
val["share_count_estimate_exact_match"] = round(float((n_sz[ok.index] == real).mean()), 3)
val["equity_estimates_range"] = {a: [round(min(v for k, v in eq.items() if k[0] == a)), round(max(v for k, v in eq.items() if k[0] == a))] for a in ACC}

BK = [("0-1min", 0, 60), ("1-5min", 60, 300), ("5-30min", 300, 1800), ("sameday>30min", 1800, 1e6)]
tgt = w[(w.kind == "blocked") & (w.own == 0) & w.near_dt.abs().le(NEAR) & w.g.isin(["DAILY-STOP", "BURST"])]
w["ss_near"] = w.near_bps / 1e4 * w.ref / w.risk.where(w.risk > 0) > MAX_FRAC
w["ss_past"] = w.past_bps / 1e4 * w.ref / w.risk.where(w.risk > 0) > MAX_FRAC
for m in ("near", "past"):
    e = q.join(w[["ss_near", "ss_past"]])
    e = e[e[f"{m}_dt"].notna()]
    out = {}
    adt = e[f"{m}_dt"].abs()
    for lab, lo, hi in BK + [("strict<=30min", 0, 1800.001)]:
        z = e[(adt >= lo) & (adt < hi)]
        any_t, any_p = z.t_sp | z.t_ss, (z[f"{m}_bps"] > MAX_BPS) | z[f"ss_{m}"]
        out[lab] = {"SPREAD": pr(z.t_sp, z[f"{m}_bps"] > MAX_BPS), "SPREAD-STOP": pr(z.t_ss, z[f"ss_{m}"]), "either": pr(any_t, any_p)}
    # weight the buckets to the gap mix of the real targets (DAILY-STOP + BURST with a quote within 30 min)
    wt = np.array([((tgt[f"{m}_dt"].abs() >= lo) & (tgt[f"{m}_dt"].abs() < hi)).mean() for _, lo, hi in BK[:3]])
    for gk in ("SPREAD", "SPREAD-STOP", "either"):
        c = [out[b[0]][gk] for b in BK[:3]]
        tp, pd_, tr = (sum(x * y[f] / y["n"] for x, y in zip(wt, c)) for f in ("tp", "pred", "true"))
        out[f"{gk}_weighted_to_target_gap_mix"] = {"precision": round(tp / pd_, 3), "recall": round(tp / tr, 3), "true_rate": round(tr, 3), "pred_rate": round(pd_, 3)}
    out["target_gap_mix_0-1_1-5_5-30min"] = [round(float(x), 3) for x in wt]
    out["rows_without_any_other_quote"] = int(q[f"{m}_dt"].isna().sum())
    val[f"quote_proxy_{m}"] = out
# borrow: every short whose borrow outcome is known, judged from OTHER setups' rows
z = w[(w.side == -1) & (w.pos >= 3) & (w.kind != "delayed_first")]
k = V.borrow[z.index].notna()
val["BORROW_from_other_setups"] = {**pr(z.g[k] == "BORROW", V.borrow[z.index][k] == 1), "unknown_share": round(float(1 - k.mean()), 3)}
cf = sh.assign(b=sh.g == "BORROW").groupby(["day", "symbol"]).b.agg(["mean", "size"])
val["BORROW_symbol_days_with_both_answers"] = {"symbol_days": int((cf["size"] > 1).sum()), "mixed": int(((cf["mean"] > 0) & (cf["mean"] < 1)).sum())}
z = w[(w.pos >= 7) & (w.kind != "delayed_first")]
val["HELD_from_trade_times"] = pr(z.g == "HELD", V.held[z.index] == 1)

# ---------------------------------------------------------------- mask
R = w[w.kind != "taken"].copy()
M = pd.DataFrame(index=R.index)
for c in MAIN + STATE:
    app = R.pos < POS[c]
    M[c] = np.where(~app, "", np.where(V.loc[R.index, c].isna(), "u", np.where(V.loc[R.index, c] == 1, "1", "0")))
loose = M.copy()
for c, lv in (("spread", sp_l), ("spread_stop", ss_l)):
    app = R.pos < POS[c]
    loose[c] = np.where(~app, "", np.where(lv[R.index].isna(), "u", np.where(lv[R.index] == 1, "1", "0")))
R["masked"] = (M[MAIN] == "1").any(axis=1).astype(int)
R["masked_loose"] = (loose[MAIN] == "1").any(axis=1).astype(int)
R["masked_plus_state"] = (M == "1").any(axis=1).astype(int)
R["unknown"] = ((M[MAIN] == "u").any(axis=1) & (R.masked == 0)).astype(int)
R["unknown_loose"] = ((loose[MAIN] == "u").any(axis=1) & (R.masked_loose == 0)).astype(int)
first = pd.Series("", index=R.index)
for c in sorted(MAIN, key=POS.get, reverse=True):
    first = first.where(M[c] != "1", c)
R["first_later_gate"] = first
need_q = R.pos < POS["spread_stop"]
R["quote_source"] = np.where(R.own == 1, "own", np.where(need_q, R.q_src, ""))
R["quote_gap_s"] = R.near_dt.where((R.own == 0) & need_q).round(0)
R["proxy_spread_bps"] = R.q_bps.round(1)
f = pd.concat([R[["opp_id", "kind", "gate"]], M.add_prefix("later_"), loose[["spread", "spread_stop"]].add_prefix("loose_"),
               R[["masked", "masked_loose", "masked_plus_state", "unknown", "unknown_loose", "first_later_gate", "quote_source",
                  "quote_gap_s", "proxy_spread_bps"]], R.pq_src.rename("passed_quote_source"), R.size_src.rename("size_source")], axis=1)
assert not f.duplicated(["opp_id", "kind"]).any() and (f.kind == "blocked").sum() == (o.gate != "TAKEN").sum()
f.to_csv(f"{OUT}/mask.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})

# ---------------------------------------------------------------- shares per gate
res = {"label": "mask only, no R; Educational only - not financial advice", "source": "Live journals run 1 (runs 2 / 3 never read), 17 sessions "
       "2026-12-02..12-24", "masked_flag": MAIN, "state_flag_adds": STATE, "configs_tried": 5,
       "configs": ["quote proxy nearest (used)", "quote proxy past-first (validated only)", "same-day quotes allowed (loose)",
                   "passed-at-quote from bar price (used)", "passed-at-quote from ref (validated only)"],
       "validation": val, "arena": {}, "graveyard": {}}
EX = ["min_price", "passed_ref", "cost", "size", "borrow"]
R["sd"] = R.day + R.symbol
B = R[R.kind == "blocked"]
for lab, A in (("arena", True), ("graveyard", False)):
    for gname, g in list(B[B.arena == A].groupby("gate")) + [(f"DAILY-STOP/{x}", g) for x, g in B[(B.arena == A) & (B.gate == "DAILY-STOP")].groupby("gate_sub")]:
        d = {"n": len(g), "masked": round(float(g.masked.mean()), 3), "unknown": round(float(g.unknown.mean()), 3),
             "masked_upper_if_all_unknown_blocked": round(float((g.masked | g.unknown).mean()), 3),
             "masked_known_quote_rows_only": round(float(g[g.q_src.isin(["own", "near30"])].masked.mean()), 3) if g.q_src.isin(["own", "near30"]).any() else None,
             "masked_loose": round(float(g.masked_loose.mean()), 3), "unknown_loose": round(float(g.unknown_loose.mean()), 3),
             "masked_plus_state": round(float(g.masked_plus_state.mean()), 3),
             "masked_by_exact_gate": round(float((M.loc[g.index, EX] == "1").any(axis=1).mean()), 3),   # needs no quote or proxy
             "masked_only_by_quote_proxy": round(float(((g.masked == 1) & (g.own == 0) & ~(M.loc[g.index, EX] == "1").any(axis=1)).mean()), 3),
             "by_later_gate": {c: {"applies": int((M.loc[g.index, c] != "").sum()), "yes": int((M.loc[g.index, c] == "1").sum()),
                                   "no": int((M.loc[g.index, c] == "0").sum()), "unknown": int((M.loc[g.index, c] == "u").sum())}
                               for c in MAIN + STATE if (M.loc[g.index, c] != "").any()},
             "quote_source": f.loc[g.index].quote_source.value_counts().to_dict()}
        h = g[~g.r_partial_pack]
        un, kn = h[h.masked == 0], h[(h.masked == 0) & (h.unknown == 0)]
        d["r_sessions_15"] = {"n": len(h), "masked": round(float(h.masked.mean()), 3), "unmasked_opps": len(un), "unmasked_symbol_days": int(un.sd.nunique()),
                              "sessions_with_5plus_unmasked_symbol_days": int((un.groupby("day").symbol.nunique() >= 5).sum()),
                              "known_unmasked_opps": len(kn), "known_unmasked_symbol_days": int(kn.sd.nunique()),
                              "known_sessions_with_5plus": int((kn.groupby("day").symbol.nunique() >= 5).sum())}
        res[lab][gname] = d
dd = f[(f.kind == "delayed_first")]
res["delayed_first_rows"] = {"n": len(dd), "arena": int(dd.opp_id.str.contains(r"\|arena\|").sum()), "masked": int(dd.masked.sum())}
json.dump(res, open(f"{OUT}/results.json", "w"), indent=1)
print(json.dumps(val, indent=None))
for lab in ("arena", "graveyard"):
    print(pd.DataFrame({k: {**{a: v[a] for a in ("n", "masked", "unknown", "masked_upper_if_all_unknown_blocked", "masked_known_quote_rows_only", "masked_loose", "unknown_loose", "masked_plus_state")}, **v["r_sessions_15"]} for k, v in res[lab].items()}).T.to_string())
    for k, v in res[lab].items():
        print(k, {a: (b["yes"], b["no"], b["unknown"]) for a, b in v["by_later_gate"].items()}, v["quote_source"])
print(res["delayed_first_rows"])
