"""A10 T3: 2-year screen v Live on the same symbol-days (PREREG T3, AMENDMENTS rule 23, ADDENDUM A7).
Read-only; writes only results.json and per_setup.csv here (matched trades go to A10_PANEL). Educational only - not financial advice.
MCF_ROOT=.. A10_PANEL=.. python3 -B run.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE)
sys.path.insert(0, A + "/build")
import forward as F
from panel import END_SCREEN, PANEL, SC
from mcf.analytics.robust import day_t_daily, wo_top_days
LIVE = A + "/../2026-12-24-A-seat-use/data/"
MIN_N, MIN_SETUPS, DRAWS, ARENA = 15, 20, 4000, "2026-12-02"

# ---- 2-year screen: per-trade R of every pick on clean forward days
P_ = pd.read_csv(A + "/t1_census/per_setup.csv")
specs = pd.read_parquet(PANEL / "specs.parquet")
sp = specs[specs.picked]
assert len(sp) == len(P_) == 160 and set(sp.name) == set(P_.setup) and sp.name.is_unique
info = pd.read_csv(PANEL / "days.csv", dtype=str, keep_default_na=False).set_index("date")
_, objs = F.load_specs()
objs = [objs[i] for i in np.flatnonzero(specs.picked)]
F.setup(lambda d: d > END_SCREEN, objs)
P = F.P
syms = pd.read_csv(PANEL / "syms.csv", keep_default_na=False).symbol.to_numpy(str)
W = np.load(PANEL / "forward.npz"); Wd = W["days"]; pick = np.flatnonzero(specs.picked); WN, WS = W["N"][pick], W["S"][pick]
rows = []
for j, (nm, s) in enumerate(zip(sp.name, objs)):
    i = SC.spec_first_idx(P, s); r = P.lr8(s.side, s.geom, i); i, r = i[np.isfinite(r)], r[np.isfinite(r)]
    ctl = P.control(f"x:lr8_{s.side}_{s.geom}", i)
    d = pd.DataFrame(dict(setup=nm, date=P.days[P.day[i]].astype(str), symbol=syms[P.sym_codes[i]], tod=P.a["tod"][i].astype(int), scr=r.astype(float), base=ctl))
    g = d.groupby("date").scr.agg(["size", "sum"]).reindex(Wd).fillna(0)            # must equal forward.npz
    assert (g["size"].to_numpy() == WN[j]).all() and np.allclose(g["sum"], WS[j], atol=2e-3), nm
    rows.append(d)
scr = pd.concat(rows)
assert not scr.duplicated(["setup", "symbol", "date"]).any()
clean = {d for d in Wd if info.flag[d] == ""}; assert len(clean) == 49

# ---- Live: run 1, LR8; copies excluded by name; first trade per setup, symbol, date
tr = pd.read_csv(LIVE + "trades.csv.gz", keep_default_na=False, na_values=[""])
raw = len(tr[tr.setup.isin(P_.setup)])
lv = tr[tr.setup.isin(P_.setup)].sort_values("entry_time", kind="stable").drop_duplicates(["setup", "symbol", "date"])
assert lv.r.notna().all()
ss = pd.read_csv(LIVE + "setup_sessions.csv.gz"); ss = ss[ss.setup.isin(P_.setup)]
first = ss.groupby("setup").date.min()
assert (lv.date >= lv.setup.map(first)).all()
end = sp.set_index("name").screen_end_inferred
assert all(first[s] > end[s] for s in first.index), "a setup was seated inside its own screen window"
SIDE = sp.set_index("name").side
assert (lv.side.map({1: "long", -1: "short"}) == lv.setup.map(SIDE)).all()

scr = scr[scr.date.isin(clean) & scr.setup.isin(first.index)]
scr = scr[scr.date >= scr.setup.map(first)]
seat = set(map(tuple, ss[["setup", "date"]].to_numpy())); scr["seat_day"] = [x in seat for x in zip(scr.setup, scr.date)]
lc = lv[lv.date.isin(clean)]
m = lc[["setup", "date", "symbol", "entry_time", "exit_reason", "account", "r"]].merge(scr, how="outer", on=["setup", "date", "symbol"], indicator=True)
m["side"] = m.setup.map(SIDE); m["src"] = m._merge.astype(str); m = m.drop(columns="_merge")
b = m[m.src == "both"].copy()
t = pd.to_datetime(b.entry_time); b["gap_min"] = (t.dt.hour * 60 + t.dt.minute + t.dt.second / 60) - (b.tod // 100 * 60 + b.tod % 100)
b["diff"] = b.r - b.scr
b.drop(columns="src").to_csv(PANEL / "t3_matched.csv", index=False)


def rec(d, c):
    """group record: trades, avg R, w/o best day, w/o top 2 days, best-day share, day t"""
    g = {k: [len(v), float(v.sum())] for k, v in d.groupby("date")[c]}; tot = sum(v[1] for v in g.values()); n = len(d)
    f = lambda x: None if x is None else round(x, 4)
    return dict(n=n, days=len(g), avg=f(tot / n) if n else None, wo_best=f(wo_top_days(g, 1)), wo_top2=f(wo_top_days(g, 2)),
                best_day_share=f(max(v[1] for v in g.values()) / tot) if tot > 0 else None, day_t=f(day_t_daily(g)))


dm = lambda v, s: v - pd.Series(v).groupby(s).transform("mean").to_numpy()


def corr(x, y, side):
    """setup-level: side average removed; 95% range = resample setups, side averages recomputed inside each draw"""
    x, y, s = map(np.asarray, (x, y, side)); s = (s == "long").astype(int); n = len(x)
    c = lambda x, y, s: np.corrcoef(dm(x, s), dm(y, s))[0, 1]
    if n < 8: return dict(setups=n)
    rng = np.random.default_rng(1023); bs = []
    for _ in range(DRAWS):
        k = rng.integers(0, n, n)
        with np.errstate(all="ignore"): bs.append(c(x[k], y[k], s[k]))
    bs = np.array(bs); bs = bs[np.isfinite(bs)]
    return dict(setups=n, longs=int(s.sum()), corr=round(c(x, y, s), 3), lo=round(np.percentile(bs, 2.5), 3), hi=round(np.percentile(bs, 97.5), 3),
                corr_side_kept=round(np.corrcoef(x, y)[0, 1], 3), rank_corr=round(pd.Series(dm(x, s)).rank().corr(pd.Series(dm(y, s)).rank()), 3))


def level(d, k=MIN_N):
    g = d.groupby("setup").agg(n=("r", "size"), live=("r", "mean"), scr=("scr", "mean"), side=("side", "first")); return g[g.n >= k]


def block(d):
    """everything rule 23 asks for, on matched trades d"""
    g = level(d); q = d.groupby("setup")[["r", "scr"]].transform("mean")
    dd = d.groupby("date")["diff"].agg(["size", "sum"]); dc = d.groupby("date")["diff"].sum() - d["diff"].mean() * dd["size"]
    o = dict(trades=len(d), setups_any=int(d.setup.nunique()), live=rec(d, "r"), screen=rec(d, "scr"), bias_live_minus_screen=round(d["diff"].mean(), 4),
             bias_day_clustered_t=round(d["diff"].mean() / (np.sqrt((dc ** 2).sum()) / len(d)), 2), bias_median=round(d["diff"].median(), 4),
             bias_setup_average=round((g.live - g.scr).mean(), 4) if len(g) else None, setups_live_below_screen=int((g.live < g.scr).sum()),
             trade_corr=round(np.corrcoef(d.r, d.scr)[0, 1], 3), trade_corr_side_removed=round(np.corrcoef(dm(d.r.to_numpy(), d.side.to_numpy()), dm(d.scr.to_numpy(), d.side.to_numpy()))[0, 1], 3),
             trade_corr_inside_setup=round(np.corrcoef(d.r - q.r, d.scr - q.scr)[0, 1], 3), same_sign=round(((d.r > 0) == (d.scr > 0)).mean(), 3),
             setup_level=corr(g.scr, g.live, g.side))
    return o


def shares(x):
    s, l, k = x[x.src != "left_only"], x[x.src != "right_only"], (x.src == "both").sum(); ss_ = s[s.seat_day == True]
    return dict(screen_signals=len(s), live_trades=len(l), matched=int(k), screen_never_live=round(1 - k / len(s), 4),
                screen_signals_on_seated_days=len(ss_), screen_never_live_on_seated_days=round(1 - (ss_.src == "both").mean(), 4), live_not_in_screen=round(1 - k / len(l), 4))


main = block(b); s = main["setup_level"]
ok_n = s["setups"] >= MIN_SETUPS
passed = bool(ok_n and s["corr"] >= .5 and s["lo"] > 0)
pre, post = b.date < ARENA, b.date >= ARENA
near = b.gap_min.between(-1, 6)
R = dict(note="Educational only - not financial advice. Screen = 2-year screen, forward days 10-08..12-23, LR8; Live = run 1, LR8.",
         live_file=dict(rows_for_picks=raw, after_dedupe=len(lv), duplicates_removed=raw - len(lv), on_flagged_or_out_of_window_days=len(lv) - len(lc), copies_excluded=sorted(set(tr[tr.setup.str.startswith("GEN-")].setup) - set(P_.setup))),
         setups=dict(seated=len(first), with_live_trade_clean=int(lc.setup.nunique()), with_15_matched=s["setups"]),
         rule23=dict(passed=passed, enough_setups=ok_n, need="corr >= 0.5 and low end > 0, >= 20 setups", **s),
         shares=dict(all=shares(m), before_1202=shares(m[m.date < ARENA]), from_1202=shares(m[m.date >= ARENA]), long=shares(m[m.side == "long"]), short=shares(m[m.side == "short"])),
         matched=dict(all=main, before_1202=block(b[pre]), from_1202=block(b[post]), long=block(b[b.side == "long"]), short=block(b[b.side == "short"]), same_bar=block(b[near]), other_time=block(b[~near])),
         entry_gap_min=dict(quantiles={str(q): round(b.gap_min.quantile(q), 1) for q in (.05, .25, .5, .75, .95)}, share_minus1_to_6=round(near.mean(), 3)))
# same setups in both periods
n1, n2 = b[pre].groupby("setup").size(), b[post].groupby("setup").size(); both = [x for x in n1.index if n1[x] >= MIN_N and n2.get(x, 0) >= MIN_N]
R["split_same_setups"] = dict(setups=len(both), before=block(b[pre & b.setup.isin(both)])["setup_level"], after=block(b[post & b.setup.isin(both)])["setup_level"])
# what Live took and left (2-year screen R both), seated days only; and what the screen lacks (Live R)
sd = m[(m.src != "left_only") & (m.seat_day == True)]
R["selection"] = dict(screen_R_taken_live=rec(sd[sd.src == "both"], "scr"), screen_R_not_taken=rec(sd[sd.src != "both"], "scr"), live_R_not_in_screen=rec(m[m.src == "left_only"], "r"),
                      live_R_matched=rec(b, "r"))
# unmatched: all screen signals v all Live trades, same clean days since first seat (what T2 effectively leans on)
al = lc.groupby("setup").r.agg(["size", "mean"]); asx = scr[scr.seat_day].groupby("setup").scr.agg(["size", "mean"])
u = al.join(asx, lsuffix="_l", rsuffix="_s").dropna(); u = u[(u.size_l >= MIN_N) & (u.size_s >= MIN_N)]
R["unmatched_all_v_all"] = corr(u.mean_s, u.mean_l, SIDE[u.index])
# description: valid avg R at screen time v Live
v = pd.DataFrame(dict(side=SIDE, first=first, valid_logged=P_.set_index("setup").scr_valid_r, valid_1007=sp.set_index("name").valid_exp_r)).join(lv.groupby("setup").r.agg(live_n="size", live_avg="mean"))
f = {}
for k in (15, 30):
    w = v[(v.live_n >= k) & v.valid_logged.notna()]; x = dm(w.valid_logged.to_numpy(), w.side.to_numpy()); y = dm(w.live_avg.to_numpy(), w.side.to_numpy())
    rr = lv[lv.setup.isin(w.index)]; hi = set(w.index[x > np.median(x)])
    f[f"min_{k}_live_trades"] = dict(logged=corr(w.valid_logged, w.live_avg, w.side), as_of_1007=corr(w.valid_1007, w.live_avg, w.side), slope=round(float((x * y).sum() / (x * x).sum()), 2),
        mean_valid_logged=round(w.valid_logged.mean(), 4), mean_live=round(w.live_avg.mean(), 4), setups_live_positive=int((w.live_avg > 0).sum()),
        live_better_half=rec(rr[rr.setup.isin(hi)], "r"), live_other_half=rec(rr[~rr.setup.isin(hi)], "r"))
R["valid_v_live_description"] = f
# sensitivity (description): the one Live trade far outside its own exit rule (MP 11-18, +16.63R on a 1R target), and R clipped at +-3
big = b["diff"].abs().idxmax(); cl = b.assign(r=b.r.clip(-3, 3), scr=b.scr.clip(-3, 3)); cl["diff"] = cl.r - cl.scr
pickk = lambda x: {k: x[k] for k in ("trades", "live", "screen", "bias_live_minus_screen", "bias_day_clustered_t", "bias_setup_average", "trade_corr", "setup_level")}
R["sensitivity"] = dict(biggest_gap_trade=b.loc[big, ["setup", "date", "symbol", "r", "scr"]].to_dict(), without_it=pickk(block(b.drop(index=big))), clipped_3R=pickk(block(cl)))
capd = ~b.setup.str.contains("-hold"); R["bias_by_exit"] = {k: block(b[x])["bias_live_minus_screen"] for k, x in (("capped", capd), ("open", ~capd))}
# why the two lists differ
have = set(zip(P.days[P.day], syms[P.sym_codes])); xl = m[m.src == "left_only"]
R["why_live_not_in_screen"] = dict(n=len(xl), stock_day_not_in_screen_panel=int(sum(k not in have for k in zip(xl.date, xl.symbol))))
sg = pd.read_csv(LIVE + "signals_arena.csv.gz", keep_default_na=False); sk = set(zip(sg.setup, sg.date, sg.symbol)); acc = set(sg.account)
sa = ss[ss.account.isin(acc) & (ss.date >= ARENA)]; sa = set(zip(sa.setup, sa.date))
xs = m[(m.src != "left_only") & (m.date >= ARENA)]; xs = xs[[k in sa for k in zip(xs.setup, xs.date)]]; un = xs[xs.src != "both"]
R["why_screen_not_live_from_1202_all_accounts"] = dict(accounts=sorted(acc), screen_signals=len(xs), traded=int((xs.src == "both").sum()), not_traded=len(un), live_signal_logged_but_skipped=int(sum(k in sk for k in zip(un.setup, un.date, un.symbol))))
json.dump(R, open(HERE + "/results.json", "w"), indent=1, default=float)

g = b.groupby("setup").agg(matched=("r", "size"), live_matched_avg=("r", "mean"), scr_matched_avg=("scr", "mean"), trade_corr=("r", lambda z: z.corr(b.loc[z.index, "scr"]) if len(z) > 2 else np.nan))
o = v.join(g).join(scr.groupby("setup").size().rename("screen_signals")).join(scr[scr.seat_day].groupby("setup").size().rename("screen_signals_seated")).join(lc.groupby("setup").size().rename("live_clean_n"))
L = pd.DataFrame({k: rec(x, "r") for k, x in lv.groupby("setup")}).T[["wo_best", "wo_top2", "best_day_share", "day_t"]].add_prefix("live_")
S_ = pd.DataFrame({k: rec(x, "scr") for k, x in b.groupby("setup")}).T[["wo_best", "wo_top2", "best_day_share", "day_t"]].add_prefix("scr_matched_")
o = o[o["first"].notna()].join(L).join(S_); o["used"] = o.matched >= MIN_N
for c in o.columns:
    if c not in ("side", "first", "used"): o[c] = pd.to_numeric(o[c]).round(4)
o.sort_index().to_csv(HERE + "/per_setup.csv", index_label="setup")
print(json.dumps({k: R[k] for k in list(R)[-5:]}, indent=1, default=float))
