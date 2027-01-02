"""KH-20 skeptic (meaning lens), script 3. POST-HOC, descriptive. BAR STUDY on Live session bars only.
Educational only - not financial advice.
Wider universe ($5M ADV20 floor instead of $95M; price >= $5, ATR >= 1%): is the dead names' higher mover rate (script 2, Q3)
explained by their size / volatility? Matched control: kept names in the same session, same ADV20 and ATR% bucket.
"""
import json
import numpy as np
import pandas as pd

S = "/home/user/kh20-scratch/build"
RUN = "/home/user/MCF-research/research/kestrel/runs/2027-01-01-KH-survivorship-bend"
ses = pd.read_csv(f"{S}/sessions.csv")
live = ses[(ses.good == True) & (ses.session >= "2026-10-06")].session.tolist()
ent = pd.read_csv(f"{S}/entities.csv")
dead = set(ent[ent.drop_slist == True].symbol)


def day_t(d):
    d = np.asarray(d, float); sd = d.std(ddof=1)
    return float(d.mean() / (sd / np.sqrt(len(d))))


def wo(d, k):
    d = np.asarray(d, float); s = 1 if d.mean() >= 0 else -1
    return float(d[np.argsort(-s * d)[k:]].mean())


allr = []
for s_ in live:
    d1 = pd.read_parquet(f"{S}/d1/{s_}.parquet")
    d1 = d1[d1.date.astype(str) < s_].sort_values(["symbol", "date"])
    d1["pc"] = d1.groupby("symbol").close.shift(1)
    d1["tr"] = np.maximum(d1.high - d1.low, np.maximum((d1.high - d1.pc).abs(), (d1.low - d1.pc).abs())).fillna(d1.high - d1.low)
    d1["dv"] = d1.close * d1.volume
    d1["brk"] = np.log(d1.open / d1.pc).abs() >= np.log(1.5)
    d1["rk"] = d1.groupby("symbol").cumcount(ascending=False)
    f = d1.groupby("symbol").agg(n=("close", "size"), prev_close=("close", "last"))
    f["atr14"] = d1[d1.rk < 14].groupby("symbol").tr.mean()
    f["adv20"] = d1[d1.rk < 20].groupby("symbol").dv.mean()
    f["brk14"] = d1[d1.rk < 14].groupby("symbol").brk.max()
    f = f.join(pd.read_parquet(f"{S}/daily/{s_}.parquet", columns=["symbol", "o930", "n20"]).set_index("symbol"), how="inner")
    f = f.join(pd.read_parquet(f"{S}/catraw/{s_}.parquet", columns=["symbol", "mv_u", "mv_d"]).set_index("symbol"), how="inner")
    ok = (f.n >= 20) & (f.prev_close >= 5) & (f.atr14 / f.prev_close >= 0.01) & ~f.brk14.astype(bool) & \
         (np.log(f.o930 / f.prev_close).abs() < np.log(1.5)) & (f.n20 >= 15) & (f.adv20 >= 5e6)
    u = f[ok].copy()
    u["up"], u["dn"] = u.mv_u / u.atr14, u.mv_d / u.atr14
    mv = set(u.up.nlargest(25).index) | set(u.dn.nlargest(25).index)
    u["y"] = u.index.isin(mv).astype(int)
    u["dead"] = u.index.isin(dead)
    u["session"] = s_
    u["atrp"] = u.atr14 / u.prev_close
    allr.append(u.reset_index()[["session", "symbol", "y", "dead", "adv20", "atrp", "prev_close"]])
a = pd.concat(allr)
a["adv_b"] = pd.cut(a.adv20, [5e6, 2e7, 5e7, 9.5e7, 3e8, 1e13], labels=False, include_lowest=True)
a["atr_b"] = pd.cut(a.atrp, [0, .015, .025, .04, .07, 10], labels=False)
import os
os.makedirs("/home/user/kh20-scratch/skeptic_meaning", exist_ok=True)
a.to_parquet("/home/user/kh20-scratch/skeptic_meaning/wide_rows.parquet")  # scratch, not in git
print("kept names, mover rate %% by ADV20 bucket ($5-20M, 20-50M, 50-95M, 95-300M, 300M+):",
      (100 * a[~a.dead].groupby("adv_b").y.mean()).round(2).tolist(), "rows", a[~a.dead].groupby("adv_b").size().tolist())
print("kept names, mover rate %% by ATR%% bucket (1-1.5, 1.5-2.5, 2.5-4, 4-7, 7+):", (100 * a[~a.dead].groupby("atr_b").y.mean()).round(2).tolist())
cell = a[~a.dead].groupby(["adv_b", "atr_b"]).y.mean().rename("exp_pool")
cs = a[~a.dead].groupby(["session", "adv_b", "atr_b"]).y.agg(["mean", "size"]).rename(columns={"mean": "exp_ses", "size": "n_ctrl"})
d = a[a.dead].join(cell, on=["adv_b", "atr_b"]).join(cs, on=["session", "adv_b", "atr_b"])
print("dead rows %d, names %d, movers %d (%.2f%%); expected from pooled ADV x ATR cells %.2f%%; from same-session cells %.2f%% (median controls a row %d)"
      % (len(d), d.symbol.nunique(), d.y.sum(), 100 * d.y.mean(), 100 * d.exp_pool.mean(), 100 * d.exp_ses.mean(), d.n_ctrl.median()))
ps = d.groupby("session").apply(lambda z: 100 * (z.y.mean() - z.exp_ses.mean()))
print("per-session dead minus matched kept (same session, ADV and ATR bucket): %+.2f pts, sessions %d, day t %.2f, w/o best %+.2f, w/o top 2 %+.2f, best-day share %.0f%%"
      % (ps.mean(), len(ps), day_t(ps), wo(ps, 1), wo(ps, 2), 100 * ps.max() / ps.sum()))
pn = d.groupby("symbol").apply(lambda z: pd.Series(dict(ns=len(z), movers=z.y.sum(), expected=z.exp_ses.sum())))
pn["excess"] = pn.movers - pn.expected
print(pn.round(2).sort_values("excess", ascending=False).to_string())
en = (pn.movers / pn.ns - pn.expected / pn.ns)
print("entity level: names %d, above matched expectation %d, mean excess %+.2f pts, entity t %.2f; without BIPC / BEPC (possible undetected renames): movers %d of %d"
      % (len(pn), (en > 0).sum(), 100 * en.mean(), day_t(en), pn.drop(["BIPC", "BEPC"], errors="ignore").movers.sum(), pn.drop(["BIPC", "BEPC"], errors="ignore").ns.sum()))
# share of the wide catalogue and of wide names
print("dead share of wide-universe names %.3f%%, of wide-universe movers %.3f%% (%d of %d); in the $5-95M band only: names %.3f%%, movers %.3f%% (%d of %d)"
      % (100 * a.dead.mean(), 100 * a[a.y == 1].dead.mean(), a[a.y == 1].dead.sum(), a.y.sum(),
         100 * a[a.adv20 < 9.5e7].dead.mean(), 100 * a[(a.y == 1) & (a.adv20 < 9.5e7)].dead.mean(), a[(a.y == 1) & (a.adv20 < 9.5e7)].dead.sum(), a[(a.adv20 < 9.5e7)].y.sum()))
json.dump(dict(rows=len(d), names=int(d.symbol.nunique()), movers=int(d.y.sum()), rate=float(100 * d.y.mean()), exp_pool=float(100 * d.exp_pool.mean()),
               exp_ses=float(100 * d.exp_ses.mean()), diff=float(ps.mean()), sessions=len(ps), t=day_t(ps), wo1=wo(ps, 1), wo2=wo(ps, 2),
               entity_t=day_t(en), names_above=int((en > 0).sum()), dead_share_names=float(100 * a.dead.mean()),
               dead_share_movers=float(100 * a[a.y == 1].dead.mean())), open(f"{RUN}/skeptic_meaning/q3_matched.json", "w"), indent=1)
