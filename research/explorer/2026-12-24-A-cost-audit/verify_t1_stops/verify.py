"""Independent check of t1_stops (Live paper vs SIP tape, stop leg only). Own code from live.pkl + ev/*.jsonl + bars. Educational only."""
import json, glob, os, sys
import numpy as np, pandas as pd
D = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
t = pd.read_pickle(f"{D}/live.pkl").reset_index(drop=True)
ev = {}
for f in glob.glob(f"{D}/ev/*.jsonl"):
    for l in open(f):
        x = json.loads(l); ev[(x["acct"], x["id"])] = x
R = {}
meta = t.meta.astype(str); mp = meta.str.contains("exit_parts")
tst = t.acct != "mcf-data-graveyard"
R["n"] = dict(stop_testing=int(((t.exit_reason == "stop") & tst).sum()), multipart=int(((t.exit_reason == "stop") & tst & mp).sum()),
              scaled_breakeven_testing=int(((t.exit_reason == "scaled+breakeven") & tst).sum()))
s = t[(t.exit_reason == "stop") & ~mp].copy(); s["tight"] = meta[s.index].str.contains("stop_tight")
s["risk"] = (s.entry - s.stop).abs()
rows = []
def near(q, lat, sd):
    e = q.get(lat) if q else None
    return (np.nan,) * 5 if e is None else (e[1] if sd > 0 else e[2], e[0], e[2] - e[1], (e[1] + e[2]) / 2, e[3] if sd > 0 else e[4])
for r in s.itertuples():
    e = ev.get((r.acct, r.id), {}); xq = (e.get("ex_fill") or {}).get("q"); tr = e.get("trig"); rd = e.get("trig_round")
    better = r.side * (r.exit - r.stop) / r.risk
    def pick(p):
        if r.tight or not p: return "c", xq
        if p["lead_s"] < 0 and better > .02: return "c", xq
        return ("a" if p["lead_s"] >= 0 else "b"), (p.get("q") or (tr or {}).get("q"))
    c, q = pick(rd); co, qo = pick(tr); o = dict(case=c, better=better, err="err" in e, cut=e.get("cut"), win=e.get("win_s"),
        lead=rd["lead_s"] if rd else np.nan, fs=rd["from_start_s"] if rd else np.nan)
    for L in ("0", "0.25", "1", "2"): o["f" + L], o["age" + L], o["w" + L], _, o["sz" + L] = near(q, L, r.side)
    o["fodd"] = near(qo, "0.25", r.side)[0]; o["fpap"], _, _, o["midx"], _ = near(xq, "0", r.side); o["midt"] = near(q, "0.25", r.side)[3]
    rows.append(o)
s = pd.concat([s.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
s["lr8ps"] = np.maximum(.02, 4e-4 * s.exit); s["lr8"] = s.lr8ps / s.risk
for k in ("0", "0.25", "1", "2", "odd", "pap"):
    s["a" + k] = s.side * (s.exit - s["f" + k]) / s.risk; s["m" + k] = s.lr8 - s["a" + k]
s["M"] = s["m0.25"]; s["add"] = s["a0.25"]; s["cents"] = s["add"] * s.risk * 100
x = pd.to_datetime(s.exit_time, utc=True, format="ISO8601").dt.tz_convert("America/New_York"); s["xm"] = x.dt.hour * 60 + x.dt.minute
s["xt"] = x; s["half"] = s.date == "2026-11-27"
s["tb"] = np.select([s.half & (s.xm >= 765), s.xm < 630, s.xm < 720, s.xm < 840, s.xm < 945], ["5late", "1<1030", "2<12", "3<14", "4<1545"], "5late")
s["sb"] = pd.cut(s.shares, [0, 2, 9, 49, 1e9], labels=["1-2", "3-9", "10-49", "50+"]).astype(str)
s["pb"] = pd.cut(s.exit, [0, 10, 20, 50, 100, 1e9], right=False).astype(str)
s["spr"] = s["w0.25"] / s.risk; s["spb"] = pd.cut(s.spr, [-1, .02, .05, .1, .2, 1e9], right=False).astype(str)
s["per"] = np.where(s.date < "2026-12-02", "pre", "post")
g = s[s.acct == "mcf-data-graveyard"]; T = s[s.acct != "mcf-data-graveyard"]
rng = np.random.default_rng(7)
def st(d, c="M"):
    d = d[d[c].notna()]; a = d.groupby("date")[c].agg(["sum", "size"]); G = len(a); n = a["size"].sum(); m = a["sum"].sum() / n
    if G < 2: return dict(n=int(n), mean=round(m, 4), G=G)
    e = a["sum"] - m * a["size"]; se = np.sqrt(G / (G - 1) * (e ** 2).sum()) / n
    i = rng.integers(0, G, (2000, G)); b = a["sum"].values[i].sum(1) / a["size"].values[i].sum(1)
    return dict(n=int(n), mean=round(m, 4), lo=round(np.quantile(b, .05), 4), hi=round(np.quantile(b, .95), 4), t=round(m / se, 1), G=G)
R["missing"] = dict(ev=int(T.err.sum()), M_nan=int(T.M.isna().sum()), cut=int((T.cut == True).sum()), touched_before=int(((T.fs < 1) & (T.win > 89)).sum()), tight=int(T.tight.sum()))
R["main"] = {k: st(T, k) for k in ("M", "add", "lr8", "cents", "m0", "m1", "m2", "modd", "mpap", "a0", "a1", "a2", "aodd", "apap")}
R["lr8_cents"] = round(T.lr8ps.mean() * 100, 2); R["median"] = round(T.M.median(), 4); R["graveyard"] = st(g)
rd = T.risk * T.shares; R["dollar_w"] = round((T.M * rd).sum() / rd.sum(), 4); R["equal_acct"] = round(T.groupby("acct").M.mean().mean(), 4)
for c in ("acct", "case", "per", "pb", "spb", "tb", "sb", "side"): R[c] = {str(k): st(d) for k, d in T.groupby(c)}
R["late1555"] = st(T[(T.xm >= 955) & ~T.half | T.half & (T.xm >= 775)]); R["late1555_under"] = round((T[T.xm >= 955].M < 0).mean(), 3)
R["clean_quotes"] = st(T[(T["w0.25"] / T.exit <= .05) & (T["age0.25"] <= 30)])
R["dedupe_first"] = st(T.sort_values("exit_time").drop_duplicates(["date", "symbol", "side", "stop"]))
ab = T[T.case.isin(["a", "b"])]; R["lag"] = dict(mean=st(ab, "lead"), q={q: round(ab.lead.quantile(q), 2) for q in (.5, .9, .99)}, neg=int((ab.lead < 0).sum()), over85=int((ab.lead > 85).sum()))
a = T[T.case == "a"].copy(); a["lb"] = pd.cut(a.lead, [-1, 1, 2, 5, 15, 91]).astype(str)
R["add_by_lag"] = {k: dict(add=st(d, "add"), M=st(d)) for k, d in a.groupby("lb")}
R["paper_eq_quote0"] = dict(exact=round((T.apap.abs() < 1e-6).mean(), 3), within1c=round(((T.apap * T.risk).abs() <= .0101).mean(), 3)) if "apap" in T else None
R["tail"] = dict(p90=round(T["add"].quantile(.9), 4), p99=round(T["add"].quantile(.99), 4), max=round(T["add"].max(), 3), min=round(T["add"].min(), 3), under=round((T.M < 0).mean(), 4), worst20=round(T.M.nsmallest(20).sum(), 2), total=round(T.M.sum(), 1),
  best20=round(T.M.nlargest(20).sum(), 2), paper_flattered_share=round((T["add"] > 1e-9).mean(), 3), paper_worse_share=round((T["add"] < -1e-9).mean(), 3), trimmed1pct=round(T["add"][T["add"].between(T["add"].quantile(.01), T["add"].quantile(.99))].mean(), 4))
w = T.nsmallest(20, "M")
R["worst20"] = [dict(acct=r.acct, sym=r.symbol, d=r.date, t=str(r.xt)[11:19], case=r.case, M=round(r.M, 3), spr_R=round(r.spr, 2)) for r in w.itertuples()]
for z, (_, r) in zip(R["worst20"], w.iterrows()):
    z["past_stop_R"] = round(r.side * (r.stop - r["f0.25"]) / r.risk, 2); z["lead"] = None if pd.isna(r.lead) else round(r.lead, 1)
    z["bars"] = False
    for dd in ("bars", "bars_extra"):
        p = f"{D}/{dd}/{r.date}.parquet"
        if os.path.exists(p):
            b = pd.read_parquet(p); b = b[b.symbol == r.symbol]
            if len(b): z["bars"] = True; k = pd.to_datetime(b.t, utc=True).sort_values(); z["max_hole_min"] = float(k.diff().max().total_seconds() / 60)
d = T.groupby("date").M.agg(["sum", "mean", "size"]); R["days"] = dict(neg=int((d["mean"] < 0).sum()), min=round(d["mean"].min(), 4), share=(d["sum"] / d["sum"].sum()).nlargest(3).round(3).to_dict(), wo1125=st(T[T.date != "2026-11-25"]))
R["size_over_displayed"] = dict(all=round((T.shares > T["sz0.25"]).mean(), 4), big=round((T.shares >= 50).pipe(lambda k: (T.shares > T["sz0.25"])[k].mean()), 3))
T = T.copy(); T["agg"] = T.groupby(["date", "symbol", "side", T.xt.dt.floor("min")]).shares.transform("sum")
R["size_over_displayed"]["added_up_same_minute"] = round((T["agg"] > T["sz0.25"]).mean(), 4)
c = T[T.case == "c"]; R["case_c"] = dict(better=int((c.better > .02).sum()), no_round=int(c.lead.isna().sum()), mean_abs_add=round(c["add"].abs().mean(), 4))
# [added] stress: worst of 0/.25/1/2 s; worse of tape and paper; cross-cells
T["worst"] = T[["f0", "f0.25", "f1", "f2"]].mul(T.side, axis=0).min(axis=1); T["mworst"] = T.lr8 - (T.side * T.exit - T.worst) / T.risk
T["addpos"] = T["add"].clip(lower=0); T["mpos"] = T.lr8 - T.addpos
T["m_double"] = T.lr8 - T["add"] - .5 * T["w0.25"] / T.risk; T["wps"] = .02 / T.risk
R["stress_added"] = dict(worst_of_latencies=st(T, "mworst"), no_credit_when_paper_worse=st(T, "mpos"), tape_plus_half_spread=st(T, "m_double"), pre1120=st(T[T.date < "2026-11-20"]), pre1120_1c=round((T.M - np.where(T.date < "2026-11-20", .01 / T.risk, 0)).mean(), 4))
xc = T.groupby(["acct", "tb"]).M.agg(["size", "mean"]); xc2 = T.groupby(["acct", "sb"]).M.agg(["size", "mean"]); R["cross_neg"] = [dict(cell=str(i), n=int(r["size"]), m=round(r["mean"], 3)) for q in (xc, xc2) for i, r in q.iterrows() if r["mean"] < 0.01]
R["account_day_neg"] = dict(n=int((T.groupby(["acct", "date"]).M.mean() < 0).sum()), of=int(T.groupby(["acct", "date"]).ngroups))
json.dump(R, open(OUT, "w"), indent=1, default=float)
for k, v in R.items(): print(k, json.dumps(v, default=float))
