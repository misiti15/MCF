"""A9 VERIFIER 2, part 3: T5 claims (a)-(e) with own code from raw journals (runs 1, 2, 3) + yard.csv.gz + my own mask. Context only.
Sources labelled Live / Yardstick / What-if / Shadow; R after costs. Educational only - not financial advice."""
import json, sqlite3, collections as C, re
import numpy as np, pandas as pd
from scipy import stats as sp
from v1_counts import load, T, ACC, H, g as GATE
S = T[:-5]; SIX = "SPREAD SPREAD-STOP COST DAILY-STOP BURST HELD".split(); PART = ("2026-12-02", "2026-12-15"); R = {}
def oid(a, d, s, y, sd): return f"{d}|{'gy' if a=='graveyard' else 'arena'}|{s}|{y}|{'L' if sd>0 else 'S'}"
S1, S3, T1, T2, T3 = [], [], [], [], []
for a in ACC:
    c = sqlite3.connect(f"file:{T}/{a}/journal.db?mode=ro", uri=True); f = lambda q: pd.read_sql(q, c).assign(a=a); w = "between '2026-12-02' and '2026-12-24'"
    S1.append(f(f"select id,day,ts,symbol,strategy,side,ref_price ref,stop,status,reason,broker_order_id b,info from signals where run_id=1 and day {w}"))
    S3.append(f(f"select id,day,ts,symbol,strategy,side,ref_price ref,stop,status,reason,broker_order_id b from signals where run_id=3 and day {w}"))
    for n, L in ((1, T1), (2, T2), (3, T3)): L.append(f(f"select id,date day,signal_time,symbol,strategy,side,entry,stop,exit_time,r_multiple r,pnl_adj,shares,meta,broker_order_id b from trades where run_id={n} and date {w}"))
S1, S3, T1, T2, T3 = [pd.concat(x, ignore_index=True) for x in (S1, S3, T1, T2, T3)]
for x in (S1, S3, T1, T2, T3): x["o"] = [oid(*k) for k in zip(x.a, x.day, x.strategy, x.symbol, x.side)]
S1["g"] = [GATE(s, w) for s, w in zip(S1.status, S1.reason)]; S1["t"] = pd.to_datetime(S1.ts, utc=True); S1 = S1.sort_values(["t", "a", "id"])
S1["m"] = S1.ts.str[11:13].astype(int) * 60 + S1.ts.str[14:16].astype(int)
tk = S1[S1.g == "TAKEN"].drop_duplicates("o"); fb = S1[~S1.o.isin(tk.o)].drop_duplicates("o"); O = pd.concat([tk, fb])
O = O.merge(T1[["a", "b", "pnl_adj", "shares", "exit_time"]], on=["a", "b"], how="left"); O["live"] = O.pnl_adj / ((O.ref - O.stop).abs() * O.shares); O.loc[O.g != "TAKEN", "live"] = np.nan
Y = pd.read_csv(f"{H}/../t2_yardstick/yard.csv.gz"); O = O.merge(Y[["opp_id", "status", "r_yard", "r_gross"]].rename(columns={"opp_id": "o", "status": "ys"}), on="o", how="left")
M = pd.read_pickle(S + "/v2_mask.pkl"); O = O.merge(M[["opp_id", "masked", "unknown"]].rename(columns={"opp_id": "o"}), on="o", how="left")
O["ar"] = O.a != "graveyard"; O["fam"] = O.strategy.str.replace(r"-.*|_[a-z]$", "", regex=True); K = O[(O.ys == "ok") & ~O.day.isin(PART)]; O["hr"] = O.m // 60; K = K.assign(hr=K.m // 60)
def se(z, c="r_yard"):
    m = z.groupby(["day", "symbol"])[c].mean().groupby("day").mean(); n = len(m); t = m.mean() / m.std() * n ** .5 if n > 2 else np.nan
    s = m.sort_values(); return dict(n=len(z), days=n, mean=round(m.mean(), 4), wo1=round(s[:-1].mean(), 4), t=round(t, 2), p=round(2 * sp.t.sf(abs(t), n - 1), 4), avg=round(z[c].mean(), 4))
# (a)
U = K[K.ar & (K.masked == 0) & K.g.isin(SIX)]; A = {}
for g, z in [("ALL", U)] + list(U.groupby("g")):
    for f, q in z.groupby("fam"):
        if len(q) >= 20 and q.day.nunique() >= 5: A[g + " " + f] = se(q)
c = {k: v for k, v in A.items() if k[:3] != "ALL"}; R["a"] = dict(cells=len(c), pos=sum(v["mean"] > 0 for v in c.values()), pos_wo_best=sum(v["wo1"] > 0 for v in c.values()), sigpos=sum(v["p"] < .05 and v["t"] > 0 for v in c.values()),
    signeg=[k for k, v in c.items() if v["p"] < .05 and v["t"] < 0], L3={k: v for k, v in A.items() if k.endswith(" L3")}, ALL={k: v for k, v in A.items() if k[:3] == "ALL"})
L3 = U[U.fam == "L3"]; fl = L3.groupby(["day", "symbol"]).r_yard.mean().groupby("day").agg(["mean", "size"]); R["a"]["L3_days"] = {d: [round(x, 3), int(n)] for d, (x, n) in fl.iterrows()}
R["a"]["L3_5plus_symbol_days_floor"] = {"days": int((fl["size"] >= 5).sum()), "mean": round(fl[fl["size"] >= 5]["mean"].mean(), 4), "t": round(float(sp.ttest_1samp(fl[fl["size"] >= 5]["mean"], 0)[0]), 2)}
R["a"]["L3_setups"] = L3.strategy.value_counts().to_dict(); R["a"]["L3_sides"] = L3.side.value_counts().to_dict()
R["a"]["L3_rows_already_taken_same_symbol_side"] = int(sum((d, s, x) in set(zip(K[K.g == "TAKEN"].day, K[K.g == "TAKEN"].symbol, K[K.g == "TAKEN"].side)) for d, s, x in zip(L3.day, L3.symbol, L3.side)))
R["a"]["L3_borrow_blocked_yardstick"] = se(K[K.ar & (K.fam == "L3") & (K.g == "BORROW")])
# (b)
B = {}
for ar, lab in ((True, "arena"), (False, "gy")):
    x = O[O.ar == ar]; s0 = S1[(S1.g == "DAILY-STOP") & ((S1.a != "graveyard") == ar)]; key = ["a", "day", "strategy"]; st = set(map(tuple, s0[key].values)); x = x.assign(stp=[k in st for k in zip(x.a, x.day, x.strategy)])
    b, t = x[x.g == "DAILY-STOP"], x[x.g == "TAKEN"]; raw_last = S1[S1.g == "TAKEN"].groupby(key).t.max(); raw_first = s0.groupby(key).t.min(); j = pd.concat([raw_first.rename("f"), raw_last.rename("l")], axis=1).loc[raw_first.index]
    mb, mt = b.groupby(key).m.median(), t[t.stp].groupby(key).m.median()
    r = dict(stopped=len(st), both=int(len(pd.concat([mb, mt], axis=1).dropna())), no_fill_at_all=int(j.l.isna().sum()), fills_after_first_stop_rawrows=int((j.l > j.f).sum()), med_blocked=b.m.median(), med_same=t[t.stp].m.median(), med_never=t[~t.stp].m.median(),
             med_open=b[b.reason.str.contains("open")].m.median(), med_closed=b[~b.reason.str.contains("open")].m.median(), gap=(mb - mt).dropna().median())
    k = K[K.ar == ar]; k = k.assign(stp=[z in st for z in zip(k.a, k.day, k.strategy)]); tt = k[k.g == "TAKEN"]; bb = k[k.g == "DAILY-STOP"]
    for nm, q in (("all", bb), ("unmasked", bb[bb.masked == 0]), ("known", bb[(bb.masked == 0) & (bb.unknown == 0)])):
        for rn, ref in (("anyfill", tt), ("never", tt[~tt.stp])):
            for cn in ("live", "r_yard"):
                m = ref.groupby(["day", "side", "hr"])[cn].agg(["mean", "size"]).reset_index(); z = q.merge(m[m["size"] >= 5], on=["day", "side", "hr"]); d = (z.r_yard - z["mean"]).groupby(z.day).mean()
                r[f"{nm}|{rn}|{cn}"] = dict(n=len(z), of=len(q), days=len(d), blocked=round(z.groupby("day").r_yard.mean().mean(), 4), ref=round(z.groupby("day")["mean"].mean().mean(), 4), diff=round(d.mean(), 4), t=round(d.mean() / d.std() * len(d) ** .5, 2))
    r["hours_avg_blocked_live"] = {int(h): [len(bb[bb.hr == h]), round(bb[bb.hr == h].r_yard.mean(), 3), round(tt[tt.hr == h].live.mean(), 3)] for h in sorted(tt.hr.unique())}
    r["hours_unmasked_dayclustered"] = {int(h): se(z) for h, z in bb[bb.masked == 0].groupby("hr")}
    # same session, all-day taken on the same sessions and sides: how much of the gap does the clock remove?
    q = bb[bb.masked == 0]; m = tt.groupby(["day", "side"]).live.agg(["mean", "size"]).reset_index(); z = q.merge(m, on=["day", "side"]); d = (z.r_yard - z["mean"]).groupby(z.day).mean(); r["unmasked_vs_day_side_only_live"] = [round(d.mean(), 4), round(d.mean() / d.std() * len(d) ** .5, 2), len(d)]
    B[lab] = r
R["b"] = B
# (c) What-if: raw mean + first-row match on (account, opp, reason, order)
T2["reason"] = T2.meta.str.split("why=", n=1).str[1]; T2["g"] = [GATE("skipped", w) if "rejected" not in m else "REJECTED" for w, m in zip(T2.reason, T2.meta)]
T2["bm"] = T2.signal_time.str[11:13].astype(int) * 60 + T2.signal_time.str[14:16].astype(int); S1["bt"] = [json.loads(i).get("bar_time") if i else None for i in S1["info"]]; S1["bm"] = [int(b[:2]) * 60 + int(b[2:]) + 1 if b else -1 for b in S1.bt]
Cc = {}; q2 = T2[~T2.day.isin(PART)]
fr = O[(O.g != "TAKEN") & (O.ys == "ok")].merge(S1[["a", "id", "bm"]], on=["a", "id"]); w2 = q2.assign(sk=q2.stop.round(5)).drop_duplicates(["o", "a", "reason", "bm", "sk"])
F = fr.assign(sk=fr.stop.round(5)).merge(w2[["o", "a", "reason", "bm", "sk", "r", "entry"]], on=["o", "a", "reason", "bm", "sk"])
for g in SIX + ["BORROW"]:
    z = F[F.ar & (F.g == g)]; rw = q2[(q2.a != "graveyard") & (q2.g == g)]
    Cc[g] = dict(raw_n=len(rw), raw=round(rw.r.mean(), 4), n=len(z), wi=round(z.r.mean(), 4), yard=round(z.r_yard.mean(), 4), gap=round(z.r.mean() - z.r_yard.mean(), 4), gross=round(z.r_gross.mean(), 4), gap_unmasked=round((z.r - z.r_yard)[z.masked == 0].mean(), 4), corr=round((z.r * (z.entry - z.stop).abs() / (z.ref - z.stop).abs()).corr(z.r_yard), 3), n_unm=int((z.masked == 0).sum()))
R["c"] = Cc
# (d) Shadow
e = S3[S3.status == "shadow_entered"][["a", "b", "ts", "ref", "stop"]]; h = T3.drop(columns="stop").merge(e, on=["a", "b"], how="left"); h["sh"] = h.pnl_adj / ((h.ref - h.stop).abs() * h.shares); h = h.sort_values("ts").drop_duplicates("o")
X = O.merge(h[["o", "ts", "sh"]].rename(columns={"ts": "tsh"}), on="o", how="left"); Dd = {}
for g in SIX + ["HALTED", "BORROW", "TAKEN"]:
    z = X[X.ar & (X.g == g)]; q = z[(z.tsh == z.ts) & (z.ys == "ok") & ~z.day.isin(PART) & z.sh.notna()]; d = (q.r_yard - q.sh).groupby(q.day).mean()
    Dd[g] = dict(n=len(z), traded=int(z.sh.notna().sum()), cmp=len(q), sh=round(q.sh.mean(), 4), yard=round(q.r_yard.mean(), 4), diff=round(d.mean(), 4), corr=round(q.sh.corr(q.r_yard), 3), not_traded_yard=round(z[z.sh.isna() & (z.ys == "ok") & ~z.day.isin(PART)].r_yard.mean(), 4))
R["d"] = Dd
# (e)
S1["spr"] = [json.loads(i).get("spread_bps") if i else None for i in S1["info"]]; S1["spr"] = pd.to_numeric(S1.spr); E = {}
for lab, ar in (("arena", True), ("gy", False)):
    z = S1[(S1.a != "graveyard") == ar]; f0 = z.drop_duplicates("o"); f0 = f0[f0.g == "SPREAD"].set_index("o"); l = z[z.o.isin(f0.index)]; l = l[l.t > l.o.map(f0.t)]; lq = l[l.spr.notna()]; n = lq[lq.spr <= 30].drop_duplicates("o"); gp = (n.t - n.o.map(f0.t)).dt.total_seconds() / 60
    al = {k: list(zip(v.t, v.spr)) for k, v in S1[S1.spr.notna()].groupby(["day", "symbol"])}; req = nar = w5 = w30 = 0; gaps = []
    for r in f0.itertuples():
        u = [q for q in al[r.day, r.symbol] if q[0] > r.t]; req += bool(u); v = [q for q in u if q[1] <= 30]
        if v: gaps.append((v[0][0] - r.t).total_seconds() / 60)
    E[lab] = dict(first=len(f0), med=f0.spr.median(), again=l.o.nunique(), quoted=lq.o.nunique(), next_narrow=int((lq.drop_duplicates("o").spr <= 30).sum()), narrow=len(n), filled=int((n.g == "TAKEN").sum()), med_min=round(gp.median(), 1), any_req=req, any_nar=len(gaps), any_med=round(np.median(gaps), 1), w5=sum(x <= 5 for x in gaps), w30=sum(x <= 30 for x in gaps))
R["e"] = E
# taken reference
R["taken_live_avg_arena17"] = round(O[O.ar & (O.g == "TAKEN")].live.mean(), 4); R["taken_live_missing"] = int(O[O.g == "TAKEN"].live.isna().sum())
json.dump(R, open(f"{H}/v3_t5.json", "w"), indent=1, default=lambda x: x.item()); 
for k, v in R.items(): print("==", k); print(json.dumps(v, default=lambda x: x.item()))
