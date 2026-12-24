"""Independent check of t3_entry_market from raw live.pkl + ev jsonl (own code). Live paper vs SIP tape. Educational only - not financial advice."""
import json, glob, os, sys
import numpy as np, pandas as pd, yaml
S = "/tmp/claude-0/-home-user-MCF/6e02829b-3d79-5608-9538-4a8abe63f237/scratchpad"
sys.path.insert(0, S + "/rb")
from mcf.costs import lot_costs   # the model under audit
OUT = os.path.dirname(os.path.abspath(__file__)); RNG = np.random.default_rng(7)
model = yaml.safe_load(open(S + "/rb/config/default.yaml"))["costs"]["live_model"]
d = pd.read_pickle(S + "/data/live.pkl")
rows = []
for f in sorted(glob.glob(S + "/data/ev/*.jsonl")):
    for l in open(f):
        o = json.loads(l); r = dict(acct=o["acct"], id=o["id"], everr="err" in o)
        for k in ("ent_sub", "ent_fill", "ex_fill"):
            q = (o.get(k) or {}).get("q") or {}
            if (o.get(k) or {}).get("trunc"): r[k + "_trunc"] = True
            for L in ("0", "0.25", "1", "2"):
                for n, v in zip(("age", "bid", "ask", "bs", "as"), q.get(L) or [np.nan] * 5): r[f"{k}_{L}_{n}"] = v
        z = o.get("trig_round") or {}; z = z if z.get("q") else (o.get("trig") if z else None) or {}
        for n, v in zip(("tbs", "tas"), ((z.get("q") or {}).get("0.25") or [np.nan] * 5)[3:]): r[n] = v
        rows.append(r)
ev = pd.DataFrame(rows); d = d.merge(ev, on=["acct", "id"], how="left", validate="1:1", indicator=True)
R = {"n_all": len(d), "ev_unmatched": int((d._merge != "both").sum()), "ev_err": int((d.everr == True).sum())}
d["parts"] = d.meta.astype(str).str.contains("exit_parts=")
risk = (d.entry - d.stop).abs() * d.shares; d["risk"] = risk
c = [lot_costs(int(a.side), a.entry, a.shares, [(a.shares, a.exit, a.exit_reason)], a.target, a.date, model) for a in d.itertuples()]
C = pd.DataFrame(c, index=d.index).add_prefix("c_"); d = pd.concat([d, C], axis=1)
np_ = ~d.parts; R["lot_costs_mismatch_gt_1c"] = int(((d.pnl - d.pnl_adj - d.c_total).abs()[np_] > .01).sum())
R["bad_risk"] = int((~(risk > 0)).sum())
T = d[~d.acct.str.contains("graveyard")]; R["testing_all"] = len(T); R["excluded_parts"] = int(T.parts.sum())
R["excluded_parts_exit"] = T[T.parts].exit_reason.value_counts().to_dict()
T = T[~T.parts].copy(); s = T.side
MK = ["flatten", "timestop", "spy_exit"]
et = pd.to_datetime(T.exit_time, utc=True, format="mixed").dt.tz_convert("America/New_York"); en = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
sg = pd.to_datetime(T.signal_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
T["xhm"] = et.dt.hour * 100 + et.dt.minute; T["lag"] = (en - sg).dt.total_seconds()
T["nextday"] = et.dt.strftime("%Y-%m-%d") != T.date
def far(k, L): return np.where(s > 0, T[f"{k}_{L}_ask"], T[f"{k}_{L}_bid"])
def near(k, L): return np.where(s > 0, T[f"{k}_{L}_bid"], T[f"{k}_{L}_ask"])
for L in ("0", "0.25", "1", "2"):
    T["ea" + L] = s * (far("ent_sub", L) - T.entry); T["me" + L] = (T.c_entry - T.shares * T["ea" + L]) / T.risk
    T["xa" + L] = s * (T.exit - near("ex_fill", L)); T["mx" + L] = (T.c_market - T.shares * T["xa" + L]) / T.risk
T["ef"] = s * (far("ent_fill", "0") - T.entry)
mk = T.exit_reason.isin(MK); sess = sorted(T.date.unique()); S_ = pd.Categorical(T.date, sess).codes; T["si"] = S_
W_ = RNG.multinomial(len(sess), [1 / len(sess)] * len(sess), size=2000)
def bs(x, w=None, m=None, ndig=4):
    m = x.notna() if m is None else m & x.notna(); y = x[m].to_numpy(); w1 = np.ones(len(y)) if w is None else w[m].to_numpy(); g = T.si[m].to_numpy()
    a = np.bincount(g, y * w1, len(sess)); b = np.bincount(g, w1, len(sess)); A, B = W_ @ a, W_ @ b; z = A[B > 0] / B[B > 0]
    q = b > 0
    return dict(n=len(y), sess=int(q.sum()), mean=round(a.sum() / b.sum(), ndig), lo=round(np.quantile(z, .05), ndig), hi=round(np.quantile(z, .95), ndig),
                median=round(float(np.median(y)), ndig), neg_share=round(float((y < 0).mean()), 3), min_session=round((a[q] / b[q]).min(), ndig), neg_sessions=int((a[q] < 0).sum()))
al = pd.Series(True, index=T.index)
R["missing_quote"] = {"entry": int(T.me0.isna().sum()), "entry0.25": int(T["me0.25"].isna().sum()), "market": int((mk & T.mx0.isna()).sum())}
R["entry"] = bs(T["me0.25"]); R["market"] = bs(T.mx0, m=mk)
bp = lambda x, p: 1e4 * x / p
nt_e, nt_x = T.entry * T.shares, T.exit * T.shares
R["bp"] = {"entry_tape_lotmean": bs(bp(T["ea0.25"], T.entry), ndig=3), "mkt_tape_lotmean": bs(bp(T.xa0, T.exit), m=mk, ndig=3),
  "mkt_lr8_lotmean": round((1e4 * T.c_market / nt_x)[mk].mean(), 3), "entry_tape_notional": round(1e4 * (T["ea0.25"] * T.shares).sum() / nt_e.sum(), 3), "mkt_tape_notional": round(1e4 * (T.xa0 * T.shares)[mk].sum() / nt_x[mk].sum(), 3)}
R["R_lr8_charge"] = {"entry": round((T.c_entry / T.risk).mean(), 4), "market": round((T.c_market / T.risk)[mk].mean(), 4)}
R["latency"] = {**{f"entry{L}": bs(T["me" + L]) for L in ("0", "1", "2")}, **{f"mkt{L}": bs(T["mx" + L], m=mk) for L in ("1", "2")}}
R["by_reason"] = {k: bs(T.mx0, m=T.exit_reason == k) for k in MK}
fl = T.exit_reason == "flatten"; hd = T.date == "2026-11-27"
R["flatten_minute"] = {str(k): bs(T.mx0, m=fl & ~hd & (T.xhm == k)) for k in sorted(T.xhm[fl & ~hd].unique())}; R["flatten_half"] = bs(T.mx0, m=fl & hd)
R["nextday"] = T[T.nextday][["acct", "symbol", "date", "exit_time", "exit_reason", "xa0", "mx0"]].astype(str).to_dict("records")
R["after_close"] = {str(k): {**bs(T.mx0, m=v), "xa": round(T.xa0[v].mean(), 4)} for k, v in {"all": mk & (T.xhm >= 1600), "1113": mk & (T.xhm >= 1600) & (T.date == "2026-11-13")}.items()}
def cells(col, m, by):
    out = {str(k): bs(T[col], m=m & (by == k)) for k in pd.unique(by.dropna())}
    return dict(sorted(out.items()))
spr = 1e4 * (T["ent_sub_0.25_ask"] - T["ent_sub_0.25_bid"]) / T.entry; xspr = 1e4 * (T.ex_fill_0_ask - T.ex_fill_0_bid) / T.exit
rb = pd.cut(T.risk / T.shares / T.entry * 100, [0, .5, 1, 2, 999]).astype(str)
BY = dict(acct=T.acct, size=pd.cut(T.shares, [0, 2, 9, 49, 1e9]).astype(str), price=pd.cut(T.entry, [0, 10, 50, 200, 1e9], right=False).astype(str), side=T.side,
          period=pd.Series(np.where(T.date >= "2026-12-02", "from1202", "before"), T.index), stopdist=rb)
R["cells_entry"] = {k: cells("me0.25", al, v) for k, v in {**BY, "spread": pd.cut(spr, [-1, 2, 5, 10, 20, 1e9], right=False).astype(str)}.items()}
R["cells_market"] = {k: cells("mx0", mk, v) for k, v in {**BY, "spread": pd.cut(xspr, [-1, 2, 5, 10, 20, 1e9], right=False).astype(str)}.items()}
R["negative_cells"] = [(leg, k, c, v["mean"], v["n"]) for leg in ("cells_entry", "cells_market") for k, g in R[leg].items() for c, v in g.items() if v["mean"] < 0]
for col, m, n in (("me0.25", al, "entry"), ("mx0", mk, "market")):
    g = T[m].groupby("date")[col].agg(["sum", "count"]); best = g["sum"].idxmax()
    R["robust_" + n] = dict(ex_best=round(T[col][m & (T.date != best)].mean(), 4), ex_highest_mean=round(T[col][m & (T.date != (g["sum"] / g["count"]).idxmax())].mean(), 4), eq_acct=round(T[m].groupby("acct")[col].mean().mean(), 4),
      dollar_w=round((T[col] * T.risk)[m].sum() / T.risk[m & T[col].notna()].sum(), 4))
# where paper fills sit (circularity test)
def cmp(x, m): y = x[m].dropna().round(4); return dict(better=round(float((y > 0).mean()), 3), same=round(float((y == 0).mean()), 3), worse=round(float((y < 0).mean()), 3))
R["fill_vs_quote"] = {"entry_sub0.25": cmp(T["ea0.25"], al), "entry_at_fill_clock": cmp(T.ef, al), "market_at_fill_clock": cmp(T.xa0, mk)}
R["submit_to_fill_s"] = T.lag.describe(percentiles=[.05, .25, .5, .75, .95]).round(3).to_dict()
R["quote_age"] = {"entry_gt30s": int((T["ent_sub_0.25_age"] > 30).sum()), "market_gt30s": int((mk & (T.ex_fill_0_age > 30)).sum())}
gd = (T["ent_sub_0.25_age"] <= 30) & (spr <= 500); gx = mk & (T.ex_fill_0_age <= 30) & (xspr <= 500)
R["clean_quotes"] = {"entry": bs(T["me0.25"], m=gd), "market": bs(T.mx0, m=gx)}
# excluded multi-part lots: entry leg still measurable
P = d[~d.acct.str.contains("graveyard") & d.parts]; f_ = np.where(P.side > 0, P["ent_sub_0.25_ask"], P["ent_sub_0.25_bid"])
R["excluded_entry_margin"] = dict(n=len(P), mean=round(float(((P.c_entry - P.shares * P.side * (f_ - P.entry)) / P.risk).mean()), 4))
# size
Sz = {"entry": (al, np.where(s > 0, T["ent_sub_0.25_as"], T["ent_sub_0.25_bs"]), T.entry), "market": (mk, np.where(s > 0, T.ex_fill_0_bs, T.ex_fill_0_as), T.exit), "stop_fillclock": (T.exit_reason == "stop", np.where(s > 0, T.ex_fill_0_bs, T.ex_fill_0_as), T.exit)}
R["size"] = {}
for n, (m, q, px) in Sz.items():
    q = pd.Series(q, T.index); m = m & q.notna(); r = {}
    for k in (1, 10, 50):
        o = T.shares[m] * k; r[f"{k}x"] = dict(lots=round(float((o > q[m]).mean()) * 100, 2), dollars=round(float(((o - q[m]).clip(lower=0) * px[m]).sum() / (o * px[m]).sum()) * 100, 2))
    r["over1x_acct"] = T.acct[m & (T.shares > q)].value_counts().to_dict()
    mn = (sg if n == "entry" else et).dt.floor("min"); sm = T.shares[m].groupby([T.symbol[m], T.side[m], mn[m]]).transform("sum"); r["same_minute"] = round(float((sm > q[m]).mean()) * 100, 2); R["size"][n] = r
# fees, borrow
fee = T.c_sec + T.c_taf + T.c_cat
R["fees"] = dict(total=round(fee.sum(), 2), sec=round(T.c_sec.sum(), 2), taf=round(T.c_taf.sum(), 2), cat=round(T.c_cat.sum(), 2), perlot=bs(fee / T.risk))
Q = T.date.str[:7]; R["fees"]["shares_both_sides"] = int(2 * T.shares.sum())
R["borrow_1.2bp"] = bs(1.2e-4 * nt_e / T.risk, m=s < 0); up = lambda v: np.ceil((v * 100).round(6)) / 100
R["roundup"] = bs((up(T.c_sec) + up(T.c_taf) + up(T.c_cat) - fee) / T.risk)
w = T["me0.25"].idxmin(); R["worst_entry"] = T.loc[w, ["acct", "symbol", "date", "entry", "stop", "me0.25", "ent_sub_0.25_age"]].astype(str).to_dict()
R["entry_shorts"] = bs(T["me0.25"], m=s < 0); R["shorts_entry_after_borrow"] = bs(T["me0.25"] - 1.2e-4 * nt_e / T.risk, m=s < 0)
# follow-ups after the first pass
m = T.exit_reason == "stop"; q = pd.Series(np.where(s > 0, T.tbs, T.tas), T.index).fillna(pd.Series(np.where(s > 0, T.ex_fill_0_bs, T.ex_fill_0_as), T.index))[m]
R["size"]["stop_trigger_clock"] = {k: [round(float((T.shares[m] * k > q).mean()) * 100, 2), round(float(((T.shares[m] * k - q).clip(lower=0) * T.exit[m]).sum() / (T.shares[m] * k * T.exit[m]).sum()) * 100, 2)] for k in (1, 10, 50)}
both = T["me0.25"] + T.mx0.where(mk, 0) - 1.2e-4 * nt_e / T.risk
R["short_entry_plus_market_after_borrow"] = {"all_shorts": bs(both, m=s < 0), "market_exit_shorts": bs(both, m=(s < 0) & mk), "stop_or_target_shorts": bs(both, m=(s < 0) & ~mk)}
R["roundup_cat_each_side"] = bs((up(T.c_sec) + up(T.c_taf) + 2 * up(T.c_cat / 2) - fee) / T.risk)
tb = lambda h: pd.cut(h, [0, 1029, 1159, 1359, 1544, 2400]).astype(str); BY["time_entry"] = tb(en.dt.hour * 100 + en.dt.minute); BY["time_exit"] = tb(T.xhm); BY["spread"] = pd.cut(spr, [-1, 5, 10, 20, 1e9], right=False).astype(str)
R["cross_cells"] = {}
for n, col, mm in (("entry", "me0.25", al), ("market", "mx0", mk)):
    ks = list(BY); tot = 0; neg = []
    for i, a in enumerate(ks):
        for b in ks[i:]:
            g = T[mm].groupby([BY[a][mm], BY[b][mm]] if a != b else BY[a][mm])[col].agg(["mean", "size"]); g = g[g["size"] >= 30]; tot += len(g); neg += [(a, b, str(k), round(v["mean"], 4), int(v["size"])) for k, v in g[g["mean"] <= 0].iterrows()]
    R["cross_cells"][n] = dict(cells_n30=tot, negative=neg)
as_ = T[al].groupby(["acct", "date"])["me0.25"].mean(); am = T[mk].groupby(["acct", "date"]).mx0.mean(); R["acct_sessions_negative"] = dict(entry=[int((as_ < 0).sum()), len(as_)], market=[int((am < 0).sum()), len(am)])
R["fill_before_signal_plus_0.25s"] = int((T.lag < .25).sum())
st_ = T.exit_reason.isin(["target"]); R["entry_targets_only"] = bs(T["me0.25"], m=st_)
R["trunc"] = {k: int((T[k + "_trunc"] == True).sum()) for k in ("ent_sub", "ex_fill") if k + "_trunc" in T}
json.dump(R, open(OUT + "/results.json", "w"), indent=1, default=str)
for k, v in R.items():
    if k.startswith("cells"):
        for a, g in v.items(): print(k, a, {c: (x["n"], x["mean"], x["lo"], x["neg_sessions"]) for c, x in g.items()})
    else: print(k, v)
