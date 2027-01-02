"""KH-20 skeptic (universe / leak lens), step 4: remaining checks.
(a) KH-04 'gone from the last 20 packs' names split by what really happened, (b) off-list pack names that are renames,
(c) names the 2-year-style universe has that the Live universe never held, (d) corrected dropped-vs-kept rates,
(e) independent no-look-ahead recompute of 09:50 facts on one Live session from the raw pack, (f) Holm over the 12
pre-registered configurations, (g) 2-year placebo.  BAR STUDY.  Educational only - not financial advice."""
import json, glob, os, sys
import numpy as np, pandas as pd
import math
def t_sf2(t, df):
    x = np.linspace(abs(t), abs(t) + 400, 4000001)
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    y = c * (1 + x * x / df) ** (-(df + 1) / 2)
    return float(2 * ((y[:-1] + y[1:]) / 2 * np.diff(x)).sum())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skeptic_universe_rates as K
S, SC, RUN = K.S, K.SC, K.RUN
res = {}
ent = pd.read_csv(f"{S}/entities.csv"); E = ent.set_index("symbol"); ses = pd.read_csv(f"{S}/sessions.csv")
R = pd.read_csv(f"{SC}/off_list_renames.csv").set_index("symbol")
ren_ok = set(R[R.new_is_candidate].index)
U = pd.read_parquet(f"{S}/universe_2y.parquet", columns=["session", "symbol", "in_pgone", "y_p", "rep5_p", "adv20"])
U["y"] = U.y_p.astype(bool); U["rep"] = U.rep5_p.astype(bool)
def pooled(x):
    return dict(rows=len(x), names=int(x.symbol.nunique()), mover_pct=round(float(100 * x.y.mean()), 3) if len(x) else None, rep_rows=int(x.rep.sum()),
                repeat_pct=round(float(100 * x[x.rep].y.mean()), 3) if x.rep.sum() else None, ratio=round(float(x[x.rep].y.mean() / x.y.mean()), 3) if x.rep.sum() and x.y.mean() else None)
# (a) gone20 as KH-04: symbols in no pack of the last 20 good sessions to 2026-12-23
good = sorted(ses[ses.good & (ses.session <= "2026-12-23")].session)[-20:]
last20 = set().union(*[set(pd.read_parquet(f"{S}/daily/{s}.parquet", columns=["symbol"]).symbol) for s in good])
dev = sorted(U.session.unique())[5:285]                      # KH-04 DEV = 280 sessions after the 5 catalogue sessions (approximation stated)
D = U[U.session.isin(dev)].copy(); D["gone"] = ~D.symbol.isin(last20)
st = E.list_status.to_dict()
def kind(s):
    if st.get(s) == "active": return "still listed and active (quiet / screened out)"
    if st.get(s) == "inactive": return "inactive on the list (merger)"
    if s in ren_ok: return "off the list: RENAME (history also under the new symbol)"
    return "off the list: really gone"
g = D[D.gone]; gk = g.symbol.map(kind)
res["kh04_gone20_DEV"] = {"all_gone": pooled(g), "still_there": pooled(D[~D.gone]), **{k: pooled(g[gk == k]) | {"symbols": sorted(g[gk == k].symbol.unique())[:12]} for k in sorted(gk.unique())}}
# (b) off-list names in the Live packs
offl = ent[(ent.list_status == "off_list") & (ent.last_pack >= "2026-10-06")]
res["off_list_in_live_packs"] = dict(symbols=len(offl), builder_carried=int(offl.successor.notna().sum()), not_carried=int(offl.successor.isna().sum()),
                                     not_carried_but_rename_to_listed_candidate=sorted(set(offl[offl.successor.isna()].symbol) & ren_ok),
                                     not_carried_rename_to_OTC_or_escrow=sorted(set(offl[offl.successor.isna()].symbol) & (set(R[R.ca_new_symbol.notna()].index) - ren_ok)))
# per-session count of off-list pack names, builder's rule against the corrected rule
rows = []
for s in sorted(ses[(ses.block == "LIVE") & ses.good].session):
    p = set(pd.read_parquet(f"{S}/daily/{s}.parquet", columns=["symbol"]).symbol)
    o = [x for x in p if st.get(x) == "off_list" and not isinstance(E.successor.get(x), str)]
    rows.append(dict(session=s, n_pack=len(p), off_builder=len(o), off_corrected=len([x for x in o if x not in ren_ok])))
ps = pd.DataFrame(rows); ps.to_csv(f"{SC}/off_list_pack_per_session.csv", index=False)
res["off_list_pack_per_session"] = dict(mean_builder=float(ps.off_builder.mean()), mean_corrected=float(ps.off_corrected.mean()), first_session=ps.iloc[0].to_dict(),
                                        share_pct_first_third_builder=float(100 * (ps.off_builder / ps.n_pack).iloc[:19].mean()), share_pct_first_third_corrected=float(100 * (ps.off_corrected / ps.n_pack).iloc[:19].mean()))
# (c) universe-definition gap at the seam
UL = pd.read_parquet(f"{S}/universe_live.parquet", columns=["session", "symbol", "entity", "in_slist", "y_t", "rep5_t"])
live_pack_any = set(ent[ent.last_pack >= "2026-10-06"].symbol)
y60 = sorted(U.session.unique())[-60:]
x = U[U.session.isin(y60)]
nev = x[~x.symbol.isin(live_pack_any)]
res["2y_last60_eligible_never_in_any_live_pack"] = nev.groupby("symbol").agg(rows=("session", "size"), last=("session", "max"), movers=("y", "sum")).assign(status=lambda d: d.index.map(st)).reset_index().to_dict("records")
first = E.first_pack.to_dict()
late = x[x.symbol.isin(live_pack_any) & (x.symbol.map(first) <= "2026-10-05") & x.symbol.map(st).eq("active")]
lp = {}
for s in sorted(ses[(ses.block == "LIVE") & ses.good].session)[:10]:
    lp[s] = set(pd.read_parquet(f"{S}/daily/{s}.parquet", columns=["symbol"]).symbol)
res["seam_counts"] = dict(eligible_2y_last60_names=int(x.symbol.nunique()), never_in_live_pack=int(nev.symbol.nunique()), never_in_live_pack_active_today=int((nev.groupby("symbol").size().index.map(st) == "active").sum()))
# (d) corrected dropped-vs-kept on the 2-year tier, per session (14 really-gone names; PSKY is a rename / duplicate)
def paired(mask_drop):
    a = U[mask_drop].groupby("session").y.mean() * 100; b = U[U.in_pgone].groupby("session").y.mean() * 100
    d = (a - b.reindex(a.index)).dropna(); return dict(sessions=len(d), **{k: round(float(v), 4) for k, v in K.stat(d.to_numpy()).items()})
res["pgone_mover_rate_minus_kept_per_session"] = {"builder_15": paired(~U.in_pgone), "corrected_14_no_PSKY": paired(~U.in_pgone & (U.symbol != "PSKY"))}
pe = U[~U.in_pgone].groupby("symbol").agg(rows=("y", "size"), mover_pct=("y", lambda v: 100 * v.mean()))
kept_rate = 100 * U[U.in_pgone].y.mean()
res["pgone_entity_level"] = dict(kept_mover_pct=float(kept_rate), names_above_kept=int((pe.mover_pct > kept_rate).sum()), names=len(pe), per_name={k: [int(v.rows), round(float(v.mover_pct), 2)] for k, v in pe.iterrows()})
res["pooled_2y"] = {"removed_15": pooled(U[~U.in_pgone]), "removed_14_no_PSKY": pooled(U[~U.in_pgone & (U.symbol != "PSKY")]), "kept": pooled(U[U.in_pgone])}
# Live dropped rows: what the 4 really-dead names did (INDV is a rename)
UL["y"] = UL.y_t.astype(bool); UL["rep"] = UL.rep5_t.astype(bool); UL = UL.rename(columns={})
res["pooled_live"] = {"removed_5": pooled(UL[~UL.in_slist]), "removed_4_no_INDV": pooled(UL[~UL.in_slist & (UL.symbol != "INDV")]), "kept": pooled(UL[UL.in_slist])}
# (e) independent 09:50 facts from the raw Live pack of 2026-10-06, using ONLY bars stamped before 09:50 ET and daily bars dated before the session
m = pd.read_parquet("/home/user/kh20-scratch/scout/packs/1min-2026-10-06.parquet"); assert m.ts.min() >= pd.Timestamp("2026-10-06", tz="UTC")
d = pd.read_parquet("/home/user/kh20-scratch/scout/packs/1day-2026-10-06.parquet"); assert d.ts.min() >= pd.Timestamp("2026-07-01", tz="UTC")
m["symbol"] = m.symbol.astype(str); d["symbol"] = d.symbol.astype(str)
m["et"] = m.ts.dt.tz_convert("America/New_York"); pre = m[(m.et.dt.time >= pd.Timestamp("09:30").time()) & (m.et.dt.time < pd.Timestamp("09:50").time())]
d = d[d.ts.dt.tz_convert("America/New_York").dt.date < pd.Timestamp("2026-10-06").date()].sort_values(["symbol", "ts"])
d["pc"] = d.groupby("symbol").close.shift(1)
d["tr"] = np.maximum(d.high - d.low, np.maximum((d.high - d.pc).abs(), (d.low - d.pc).abs()))
last = d.groupby("symbol").agg(prev_close=("close", "last"), atr14=("tr", lambda v: v.iloc[-14:].mean()), n=("close", "size"),
                               vol20=("volume", lambda v: v.iloc[-20:].mean()))
o = pre.sort_values("ts").groupby("symbol").agg(o930=("open", "first"), t0=("et", "first"), hi=("high", "max"), lo=("low", "min"), v=("volume", "sum"))
mine = last.join(o, how="inner"); mine["gap"] = (mine.o930 - mine.prev_close).abs() / mine.atr14; mine["or20"] = (mine.hi - mine.lo) / mine.atr14; mine["rvol20"] = mine.v / mine.vol20
B = pd.read_parquet(f"{S}/universe_live.parquet", columns=["session", "symbol", "prev_close", "atr14", "gap", "or20", "rvol20"]); B = B[B.session == "2026-10-06"].set_index("symbol")
j = B.join(mine, rsuffix="_m", how="left")
has930 = j.t0.dt.strftime("%H:%M") == "09:30"
res["lookahead_recompute_2026-10-06"] = dict(rows=len(j), matched=int(j.prev_close_m.notna().sum()),
                                             **{c: float((j[c] / j[c + "_m"] - 1).abs()[has930 if c == "gap" else slice(None)].max()) for c in ("prev_close", "atr14", "gap", "or20", "rvol20")},
                                             gap_rows_checked=int(has930.sum()), dropped_names_rows={s: [float(j.loc[s, c] - j.loc[s, c + "_m"]) for c in ("gap", "or20", "rvol20")] for s in ("KVUE", "ROKU") if s in j.index})
# (f) Holm over the 12 pre-registered p-values (A's 6 + B's 6)
a = pd.read_csv(f"{RUN}/analyst_a/cells.csv"); b = pd.read_csv(f"{RUN}/analyst_b/cells.csv", comment="#")
pv = pd.concat([a[["config", "p_raw", "day_t", "sessions"]], b[["config", "p_raw", "day_t", "sessions"]]]).drop_duplicates("config").sort_values("p_raw").reset_index(drop=True)
pv["p_check"] = [t_sf2(t, n - 1) for t, n in zip(pv.day_t, pv.sessions)]
h = []; mx = 0
for i, p in enumerate(pv.p_raw): mx = max(mx, min(1, (len(pv) - i) * p)); h.append(mx)
pv["p_holm"] = h; res["holm12"] = pv.round(6).to_dict("records")
# (g) placebo, 2-year tier
fl = glob.glob(f"{SC}/placebo_2y_*.csv")
if fl:
    pl = pd.concat([pd.read_csv(f) for f in fl]); obs = json.load(open(f"{SC}/rates.json"))["Y_pgone_builder_rule"]
    res["placebo_2y"] = {k: dict(obs=obs[k]["mean"], null_mean=float(pl[k].mean()), null_sd=float(pl[k].std()), p5=float(pl[k].quantile(.05)), p95=float(pl[k].quantile(.95)),
                                 z=float((obs[k]["mean"] - pl[k].mean()) / pl[k].std()), two_sided_p=float(((pl[k] - pl[k].mean()).abs() >= abs(obs[k]["mean"] - pl[k].mean())).mean())) for k in ("R1", "R2", "R3", "R4", "R5", "R6")}
    res["placebo_2y"]["draws"] = len(pl); res["placebo_2y"]["rows_mean"] = float(pl.rows.mean())
json.dump(res, open(f"{SC}/extra.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
