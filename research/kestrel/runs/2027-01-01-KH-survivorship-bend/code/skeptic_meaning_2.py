"""KH-20 skeptic (meaning lens), script 2. BAR STUDY: Live session bars / 2-year history bars, tiers never mixed.
Educational only - not financial advice. Reads only the builder's scratch tables (reduced packs; no raw pack, no Alpaca).
All looks here are POST-HOC and descriptive (counted in SKEPTIC_MEANING.md); they pass nothing.

Q1  who are KH-04's "gone from the last 20 packs" names that are still listed? (profile: price, range, last pack)
Q2  event mornings: the largest overnight gap of each later-gone name - was it ever inside E(s)?
Q3  wider universe (price >= $5, ATR >= 1%, ADV20 >= $5M / $1M instead of $95M): dead share of names and of movers
Q4  asked-but-no-bars names on the Live tier: could dead names be missing from TRUE itself?
"""
import glob
import json
import os
import numpy as np
import pandas as pd

S = "/home/user/kh20-scratch/build"
RUN = "/home/user/MCF-research/research/kestrel/runs/2027-01-01-KH-survivorship-bend"
OUT = {}
pd.set_option("display.width", 250)


def day_t(d):
    d = np.asarray(d, float)
    d = d[~np.isnan(d)]
    sd = d.std(ddof=1)
    return float(d.mean() / (sd / np.sqrt(len(d)))) if len(d) > 1 and sd > 0 else float("nan")


def wo_best(d, k):
    d = np.asarray(d, float)
    sgn = 1 if d.mean() >= 0 else -1
    return float(d[np.argsort(-sgn * d)[k:]].mean())


ses = pd.read_csv(f"{S}/sessions.csv")
good = ses[ses.good == True].sort_values("session")
live_good = good[good.block == "LIVE"].session.tolist() if "LIVE" in set(good.block) else good[good.tier == "live"].session.tolist()
ent = pd.read_csv(f"{S}/entities.csv")
uy = pd.read_parquet(f"{S}/universe_2y.parquet", columns=["session", "symbol", "entity", "in_pgone", "gap", "or20", "atr14", "prev_close",
                                                           "adv20", "y_p", "rep5_p", "top50_gap_p", "top50_or_p", "top50_score_p", "mv_up", "mv_dn"])
ul = pd.read_parquet(f"{S}/universe_live.parquet", columns=["session", "symbol", "entity", "in_slist", "gap", "or20", "atr14", "prev_close",
                                                             "adv20", "y_t", "top50_gap_t", "n_E_t", "mv_up", "mv_dn"])

# ---------------------------------------------------------------- Q1
cut = good[good.session <= "2026-12-23"].session.tolist()[-20]
dev = uy[(uy.session >= "2025-04-07") & (uy.session <= "2026-05-21")]
g = ent[(ent.last_pack < cut) & ent.symbol.isin(dev.symbol.unique())].copy()
act = g[g.list_status == "active"]
print("Q1 KH-04 'gone' names eligible on DEV: %d; active on list %d, off list %d, inactive %d"
      % (len(g), len(act), (g.list_status == "off_list").sum(), (g.list_status == "inactive").sum()))
print("   active ones: type_guess", act.type_guess.value_counts().to_dict(), "| is_candidate", act.is_candidate.value_counts().to_dict())
print("   last_price: median %.2f, share under $5: %.2f, under $10: %.2f | ret20_last median %.2f | last10 true range %% median %.2f, share < 1%%: %.2f"
      % (act.last_price.median(), (act.last_price < 5).mean(), (act.last_price < 10).mean(), act.ret20_last.median(),
         act.last10_tr_pct.median(), (act.last10_tr_pct < 1).mean()))
lp = pd.to_datetime(act.last_pack)
print("   last_pack: before 2026-07: %d, 2026-07..2026-10-05: %d, exactly 2026-10-05 (tier seam): %d, after: %d"
      % ((lp < "2026-07-01").sum(), ((lp >= "2026-07-01") & (lp <= "2026-10-05")).sum(), (act.last_pack == "2026-10-05").sum(), (lp > "2026-10-05").sum()))
print("   n_pack_sessions median %d ; n_elig_sessions median %d" % (act.n_pack_sessions.median(), act.n_elig_sessions.median()))
# price path: eligible-time price vs last price
pe = dev[dev.symbol.isin(act.symbol)].groupby("symbol").prev_close.median()
a2 = act.set_index("symbol").join(pe.rename("elig_price"))
a2["chg"] = a2.last_price / a2.elig_price - 1
print("   last price vs median price while eligible: median %+.0f%%, share down 50%%+: %.2f, share up: %.2f"
      % (100 * a2.chg.median(), (a2.chg <= -.5).mean(), (a2.chg > 0).mean()))
OUT["Q1"] = dict(n=len(g), active=len(act), type=act.type_guess.value_counts().to_dict(), last_price_med=float(act.last_price.median()),
                 under5=float((act.last_price < 5).mean()), tr_med=float(act.last10_tr_pct.median()), tr_lt1=float((act.last10_tr_pct < 1).mean()),
                 chg_med=float(a2.chg.median()), down50=float((a2.chg <= -.5).mean()),
                 seam=int((act.last_pack == "2026-10-05").sum()), before_0701=int((lp < "2026-07-01").sum()))
print(a2.sort_values("n_elig_sessions", ascending=False)[["last_pack", "n_pack_sessions", "n_elig_sessions", "elig_price", "last_price",
                                                            "last10_tr_pct", "type_guess", "is_candidate"]].head(25).round(2).to_string())

# ---------------------------------------------------------------- Q2 event mornings
pg = sorted(uy[~uy.in_pgone.astype(bool)].symbol.unique())
sl = sorted(ul[~ul.in_slist.astype(bool)].symbol.unique())
offlive = sorted(ent[(ent.list_status == "off_list") & ent.successor.isna() & (ent.last_pack >= "2026-10-06")].symbol)
want = set(pg) | set(sl) | set(offlive)
rows = []
for f in sorted(glob.glob(f"{S}/daily/*.parquet")):
    d = pd.read_parquet(f, columns=["symbol", "open", "close", "o930", "dv"])
    d = d[d.symbol.isin(want)]
    d["session"] = os.path.basename(f)[:10]
    rows.append(d)
dd = pd.concat(rows).sort_values(["symbol", "session"])
gi = dict(zip(good.session, range(len(good))))
dd = dd[dd.session.isin(gi)]
dd["gi"] = dd.session.map(gi)
dd["pc"] = dd.groupby("symbol").close.shift(1)
dd["pgi"] = dd.groupby("symbol").gi.shift(1)
dd["ogap"] = np.where(dd.gi - dd.pgi == 1, np.log(dd.open / dd.pc), np.nan)   # consecutive good pack sessions only
el = pd.concat([uy[["session", "symbol", "gap", "y_p", "top50_gap_p", "top50_or_p", "top50_score_p"]].rename(
    columns={"y_p": "y", "top50_gap_p": "tg", "top50_or_p": "to", "top50_score_p": "ts"}),
    ul[["session", "symbol", "gap", "y_t", "top50_gap_t"]].rename(columns={"y_t": "y", "top50_gap_t": "tg"})])
dd = dd.merge(el, on=["session", "symbol"], how="left", indicator="in_E")
dd["in_E"] = dd.in_E == "both"
ev = []
for s_, z in dd.groupby("symbol"):
    z2 = z.dropna(subset=["ogap"])
    if not len(z2):
        continue
    i = z2.ogap.abs().idxmax()
    r = z2.loc[i]
    ev.append(dict(symbol=s_, set=("P-GONE" if s_ in pg else "") + ("/S-LIST" if s_ in sl else "") + ("" if (s_ in pg or s_ in sl) else "off-list, never eligible"),
                   max_gap_day=r.session, gap_pct=100 * (np.exp(r.ogap) - 1), in_E=bool(r.in_E), mover=r.y, gap_top50=r.tg,
                   n_sessions_in_pack=len(z), n_gap5=int((z2.ogap.abs() >= np.log(1.05)).sum()),
                   n_gap5_in_E=int(((z2.ogap.abs() >= np.log(1.05)) & z2.in_E).sum()),
                   n_gap10=int((z2.ogap.abs() >= np.log(1.10)).sum()), n_gap10_in_E=int(((z2.ogap.abs() >= np.log(1.10)) & z2.in_E).sum()),
                   dv_med_musd=z.dv.median() / 1e6))
ev = pd.DataFrame(ev)
print("\nQ2 largest overnight gap (open vs prior pack-session close) per later-gone name; in_E = eligible that morning")
print(ev[ev.set != "off-list, never eligible"].round(2).to_string(index=False))
x = ev[ev.set == "off-list, never eligible"]
print("   off-list names in Live packs never eligible: %d names; overnight gaps >= 10%%: %d (in E: %d); >= 5%%: %d"
      % (len(x), x.n_gap10.sum(), x.n_gap10_in_E.sum(), x.n_gap5.sum()))
e2 = ev[ev.set != "off-list, never eligible"]
print("   later-gone eligible names: gaps >= 5%%: %d, of them inside E(s): %d ; gaps >= 10%%: %d, inside E(s): %d"
      % (e2.n_gap5.sum(), e2.n_gap5_in_E.sum(), e2.n_gap10.sum(), e2.n_gap10_in_E.sum()))
# outcome of those in-E gap mornings (>= 5%) for later-gone names vs kept names with gaps of the same size (2-year history bars)
big = dd[(dd.ogap.abs() >= np.log(1.05)) & dd.in_E & dd.symbol.isin(pg) & (dd.session <= "2026-10-05")]
print("   2-year history bars, P-GONE names, eligible mornings with |overnight gap| >= 5%%: rows %d, names %d, movers %d (%.1f%%), on gap top-50 %d"
      % (len(big), big.symbol.nunique(), big.y.sum(), 100 * big.y.mean() if len(big) else np.nan, big.tg.sum()))
# kept comparison via ATR-unit gap on the same scale: use gap top-50 precision instead (universe file only)
k = uy[uy.in_pgone.astype(bool) & (uy.top50_gap_p == 1)]
r_ = uy[~uy.in_pgone.astype(bool) & (uy.top50_gap_p == 1)]
print("   gap top-50 precision (share that are movers), 2-year history bars: kept %.1f%% (%d rows), P-GONE names %.1f%% (%d rows, %d names)"
      % (100 * k.y_p.mean(), len(k), 100 * r_.y_p.mean(), len(r_), r_.symbol.nunique()))
pn = r_.groupby("symbol").y_p.agg(["size", "sum"])
print("   by name:", pn.to_dict("index"))
loo = [(pn["sum"].sum() - pn.loc[n_, "sum"]) / (pn["size"].sum() - pn.loc[n_, "size"]) for n_ in pn.index]
print("   leave-one-name-out precision range: %.1f%%..%.1f%%" % (100 * min(loo), 100 * max(loo)))
OUT["Q2"] = dict(events=ev.to_dict("records"), big_rows=len(big), big_movers=float(big.y.sum()),
                 gap50_prec_kept=float(k.y_p.mean()), gap50_prec_gone=float(r_.y_p.mean()), gap50_gone_rows=len(r_), loo=[min(loo), max(loo)])
ev.to_csv(f"{RUN}/skeptic_meaning/event_mornings.csv", index=False)

# ---------------------------------------------------------------- Q3 wider universe on Live session bars
dead_ent = set(ent[ent.drop_slist == True].symbol)
res = []
chk = []
wide_dead = []
for s_ in live_good:
    d1 = pd.read_parquet(f"{S}/d1/{s_}.parquet")
    d1 = d1[d1.date.astype(str) < s_].sort_values(["symbol", "date"])
    d1["pc"] = d1.groupby("symbol").close.shift(1)
    d1["tr"] = np.maximum(d1.high - d1.low, np.maximum((d1.high - d1.pc).abs(), (d1.low - d1.pc).abs()))
    d1["tr"] = d1.tr.fillna(d1.high - d1.low)
    d1["dv"] = d1.close * d1.volume
    d1["brk"] = (np.log(d1.open / d1.pc).abs() >= np.log(1.5))
    d1["rk"] = d1.groupby("symbol").cumcount(ascending=False)
    f = d1.groupby("symbol").agg(n=("close", "size"), prev_close=("close", "last"))
    f["atr14"] = d1[d1.rk < 14].groupby("symbol").tr.mean()
    f["adv20"] = d1[d1.rk < 20].groupby("symbol").dv.mean()
    f["brk14"] = d1[d1.rk < 14].groupby("symbol").brk.max()
    dy = pd.read_parquet(f"{S}/daily/{s_}.parquet", columns=["symbol", "o930", "n20"]).set_index("symbol")
    cr = pd.read_parquet(f"{S}/catraw/{s_}.parquet", columns=["symbol", "mv_u", "mv_d"]).set_index("symbol")
    f = f.join(dy, how="inner").join(cr, how="inner")
    f["brk0"] = np.log(f.o930 / f.prev_close).abs() >= np.log(1.5)
    base = (f.n >= 20) & (f.prev_close >= 5) & (f.atr14 / f.prev_close >= 0.01) & ~f.brk14.astype(bool) & ~f.brk0 & (f.n20 >= 15)
    f["up"] = f.mv_u / f.atr14
    f["dn"] = f.mv_d / f.atr14
    f["dead"] = f.index.isin(dead_ent)
    for floor in (95e6, 5e6, 1e6):
        u = f[base & (f.adv20 >= floor)].copy()
        if floor == 95e6:
            mine = set(u.index)
            theirs = set(ul[ul.session == s_].symbol)
            chk.append((len(mine), len(theirs), len(mine & theirs)))

        def movers(v):
            a = set(v.sort_values(["up"], ascending=False).head(25).index)
            b = set(v.sort_values(["dn"], ascending=False).head(25).index)
            return a | b
        mt = movers(u)
        if floor == 5e6:
            for x_ in u[u.dead].index:
                wide_dead.append(dict(session=s_, symbol=x_, mover=int(x_ in mt), adv=u.adv20[x_] / 1e6, price=u.prev_close[x_], atrp=100 * u.atr14[x_] / u.prev_close[x_]))
        ms = movers(u[~u.dead])
        res.append(dict(session=s_, floor=floor, n=len(u), n_dead=int(u.dead.sum()), movers=len(mt), dead_movers=len([x for x in mt if x in dead_ent]),
                        base_true=100 * len(mt) / len(u), base_surv=100 * len(ms) / (len(u) - u.dead.sum()),
                        kept_lost=len(mt - ms - dead_ent), replaced=len(ms - mt)))
res = pd.DataFrame(res)
ck = np.array(chk)
print("\nQ3 check of my own eligibility at the $95M floor against the builder's E(s): mine %d, builder %d, shared %d (%.1f%% of builder)"
      % (ck[:, 0].sum(), ck[:, 1].sum(), ck[:, 2].sum(), 100 * ck[:, 2].sum() / ck[:, 1].sum()))
for floor, z in res.groupby("floor", sort=False):
    d = (z.base_true - z.base_surv).values
    nz = z[z.n_dead > 0]
    dead_rate = 100 * z.dead_movers.sum() / max(1, z.n_dead.sum())
    kept_rate = 100 * (z.movers.sum() - z.dead_movers.sum()) / (z.n.sum() - z.n_dead.sum())
    # per-session dead minus kept mover rate on sessions with a dead name
    pd_ = (100 * nz.dead_movers / nz.n_dead - 100 * (nz.movers - nz.dead_movers) / (nz.n - nz.n_dead)).values
    print("   floor $%3.0fM: names a session %.0f; dead name-sessions %d (%.3f%%), on %d sessions; dead movers %d -> dead mover rate %.2f%% vs kept %.2f%%;"
          " per-session dead minus kept %+.2f pts, day t %.2f (n %d), w/o best %+.2f, w/o top 2 %+.2f; base-rate d %.4f pts (%.2f%% of rate), t %.2f"
          % (floor / 1e6, z.n.mean(), z.n_dead.sum(), 100 * z.n_dead.sum() / z.n.sum(), (z.n_dead > 0).sum(), z.dead_movers.sum(), dead_rate, kept_rate,
             pd_.mean(), day_t(pd_), len(pd_), wo_best(pd_, 1), wo_best(pd_, 2), d.mean(), 100 * d.mean() / z.base_surv.mean(), day_t(d)))
    OUT[f"Q3_{int(floor/1e6)}M"] = dict(n_mean=float(z.n.mean()), dead_ns=int(z.n_dead.sum()), dead_share_pct=float(100 * z.n_dead.sum() / z.n.sum()),
                                        sessions_with_dead=int((z.n_dead > 0).sum()), dead_movers=int(z.dead_movers.sum()), dead_rate=dead_rate,
                                        kept_rate=kept_rate, per_session_diff=float(pd_.mean()), t=day_t(pd_), wo1=wo_best(pd_, 1), wo2=wo_best(pd_, 2),
                                        base_d=float(d.mean()), base_rel=float(100 * d.mean() / z.base_surv.mean()))
res.to_csv(f"{RUN}/skeptic_meaning/wider_universe_per_session.csv", index=False)
# which dead names, wide universe
w = res[res.floor == 1e6]
print("   thirds of the Live block, $1M floor, dead share of names: %s" % [round(100 * x.n_dead.sum() / x.n.sum(), 3) for x in (w.iloc[:19], w.iloc[19:38], w.iloc[38:])])
print("   dead names in the $5M universe, by name (name-sessions, movers):")
print(pd.DataFrame(wide_dead).groupby("symbol").agg(ns=("mover", "size"), movers=("mover", "sum"), adv_musd=("adv", "median"), price=("price", "median"),
      atr_pct=("atrp", "median")).join(ent.set_index("symbol")[["type_guess", "last_pack"]]).sort_values("movers", ascending=False).round(2).to_string())
wd = pd.DataFrame(wide_dead).groupby("symbol").mover.agg(["size", "sum"])
loo = [100 * (wd["sum"].sum() - wd.loc[n_, "sum"]) / (wd["size"].sum() - wd.loc[n_, "size"]) for n_ in wd.index]
print("   leave-one-name-out dead mover rate, $5M floor: %.2f%%..%.2f%%; names with a mover: %d of %d; names above the kept rate: %d"
      % (min(loo), max(loo), (wd["sum"] > 0).sum(), len(wd), (wd["sum"] / wd["size"] > 0.019).sum()))
OUT["Q3_names"] = dict(loo=[min(loo), max(loo)], names=len(wd), names_with_mover=int((wd["sum"] > 0).sum()))
lw = dd[(dd.session >= "2026-10-06") & dd.symbol.isin(sl)]
print("   S-LIST dropped names inside the Live window: mornings with |overnight gap| >= 5%%: %d, of them eligible: %d; >= 3%%: %d, eligible %d"
      % ((lw.ogap.abs() >= np.log(1.05)).sum(), ((lw.ogap.abs() >= np.log(1.05)) & lw.in_E).sum(),
         (lw.ogap.abs() >= np.log(1.03)).sum(), ((lw.ogap.abs() >= np.log(1.03)) & lw.in_E).sum()))
OUT["Q2_live_window"] = dict(gap5=int((lw.ogap.abs() >= np.log(1.05)).sum()), gap5_E=int(((lw.ogap.abs() >= np.log(1.05)) & lw.in_E).sum()))

# ---------------------------------------------------------------- Q4 asked but no bars (Live tier)
nb = {}
inpack = {}
for s_ in good[good.session >= "2026-10-06"].session:
    m = json.load(open(f"{S}/meta/{s_}.json"))
    uni = set(m["pack_lists"]["universe"])
    have = set(pd.read_parquet(f"{S}/daily/{s_}.parquet", columns=["symbol"]).symbol)
    for x in uni - have:
        nb[x] = nb.get(x, 0) + 1
    for x in uni & have:
        inpack[x] = inpack.get(x, 0) + 1
nb = pd.Series(nb, name="no_bar_sessions").to_frame()
nb["bar_sessions"] = [inpack.get(x, 0) for x in nb.index]
st = ent.set_index("symbol").list_status
assets = pd.read_csv(f"{S}/assets_snapshot.csv")
stat = assets.groupby("symbol").status.agg(lambda v: "active" if (v == "active").any() else "inactive")
nb["list"] = [stat.get(x, "off_list") for x in nb.index]
never = nb[nb.bar_sessions == 0]
print("\nQ4 Live tier: universe-list names with no bar on some session: %d names, %d name-sessions; never a bar on any Live session: %d names"
      % (len(nb), nb.no_bar_sessions.sum(), len(never)))
print("   list status of never-a-bar names:", never.list.value_counts().to_dict(), "| of sometimes-no-bar names:", nb[nb.bar_sessions > 0].list.value_counts().to_dict())
print("   never-a-bar and off the list:", sorted(never[never.list == "off_list"].index)[:40])
OUT["Q4"] = dict(names=len(nb), name_sessions=int(nb.no_bar_sessions.sum()), never=len(never), never_status=never.list.value_counts().to_dict(),
                 never_off=sorted(never[never.list == "off_list"].index))
json.dump(OUT, open(f"{RUN}/skeptic_meaning/q1_q4.json", "w"), indent=1, default=str)
