"""swing1201-L21: within-setup same-name STACK lots vs a matched random null on the two-year lab lists (the lab leg of the
consultant's STACK-NULL config SN-A). ONE pre-registered config (research/bdi/swings/hypotheses.jsonl row swing1201-L21,
pushed in 74fd2436a9 before this ran); lineage 16, bar t_required(16) = 2.35.

Stack lot: same (setup, symbol, date), entry tod strictly after an earlier lot's entry tod and strictly before that lot's
exit xtod. SN-A drops them: dR(day) = - sum r(stack). NULL: per setup-day with k stack lots, drop k random lots of that
setup-day (200 draws, seed 1201). SV(day) = dR(day) - mean null dR(day). r = bt_lab1104 production-cost R (uncapped lists).
Locked block 2024-11-01..2025-02-28 never read (lib.months() excludes it; asserted).
Usage: python l21_bt.py -> l21_bt_out.txt next to this file. Educational only - not financial advice."""
import re, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT / "research" / "history2y"))
import lib  # noqa: E402  (read-only loader; data lives in the main checkout's git-ignored folder)
BT = ROOT / "research/history2y/data/bt_lab1104"; HERE = Path(__file__).resolve().parent
LK = ("2024-11-01", "2025-02-28"); BAR = 2.35; NDRAW = 200
fam = lambda s: re.sub(r"\d.*", "", s).split("-")[0]
PRIM = ("L3-gap-slope-fromopen-FD", "RW3-gapdn-rsi5pop-flowsell-short-FD", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD")
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)
tt = lambda x: x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std() > 0 else np.nan

T = []
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    f = BT / f"sig_{m}.parquet"
    if f.exists():
        x = pd.read_parquet(f); x["date"] = x.date.astype(str); x["symbol"] = x.symbol.astype(str); T.append(x)
T = pd.concat(T, ignore_index=True).dropna(subset=["r"])
assert not T.date.between(*LK).any()
T = T.sort_values(["setup", "symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
# stack flag: running max of earlier lots' exit xtod within (setup, symbol, date)
g = T.groupby(["setup", "symbol", "date"], sort=False)
cm = g.xtod.cummax()
prev_x = cm.groupby([T.setup, T.symbol, T.date], sort=False).shift(1)        # max exit of the earlier lots
prev_t = g.tod.shift(1)
T["stk"] = (prev_x.notna() & (T.tod > prev_t) & (T.tod < prev_x)).to_numpy()
T["split"] = np.where(T.date <= "2025-12-31", "TRAIN", np.where(T.date <= "2026-10-05", "VALID", "LATE"))
T["fam"] = T.setup.map(fam)
p(f"swing1201-L21 stack lots vs matched random null | configs 1 (lineage 16) | bar t {BAR} | lab lots {len(T)}, setups {T.setup.nunique()}, "
  f"stack lots {int(T.stk.sum())} ({T.stk.mean():.1%}); stack avg r {T[T.stk].r.mean():+.3f} vs non-stack {T[~T.stk].r.mean():+.3f}")

# matched random null per setup-day
rng = np.random.default_rng(1201)
T["sd"] = T.groupby(["setup", "date"], sort=False).ngroup()
k = T.groupby("sd").stk.sum(); sds = k[k > 0].index
sub = T[T.sd.isin(sds)]
sub = sub.copy(); draws_by_sd = np.zeros((NDRAW, len(sds)))
kmap = k.reindex(sub.sd).to_numpy()
for d in range(NDRAW):            # vectorised: a random rank per lot within its setup-day; drop ranks <= k
    u = rng.random(len(sub)); rk = pd.Series(u, index=sub.index).groupby(sub.sd.to_numpy()).rank(method="first").to_numpy()
    sel = rk <= kmap
    draws_by_sd[d] = -pd.Series(np.where(sel, sub.r.to_numpy(), 0.0)).groupby(sub.sd.to_numpy()).sum().reindex(sds).to_numpy()
null_mean = dict(zip(sds, draws_by_sd.mean(0))); null_draws = {sd: draws_by_sd[:, i] for i, sd in enumerate(sds)}
SD = sub.groupby("sd").agg(setup=("setup", "first"), date=("date", "first"), split=("split", "first"), fam=("fam", "first"),
                           dR=("r", lambda s: 0.0)).copy()
SD["dR"] = -sub[sub.stk].groupby("sd").r.sum()
SD["null"] = pd.Series(null_mean); SD["SV"] = SD.dR - SD.null
SD["nstack"] = sub.groupby("sd").stk.sum(); SD["nlots"] = sub.groupby("sd").size()
res = {}
for sp in ("TRAIN", "VALID", "LATE"):
    x = SD[SD.split == sp]; dd = x.groupby("date").SV.sum()
    draws = np.sum([null_draws[i] for i in x.index], axis=0) if len(x) else np.zeros(NDRAW)
    pct = (draws < x.dR.sum()).mean() * 100
    wo = dd.sum() - dd.max() if len(dd) else np.nan
    lots = T[T.split == sp]
    p(f"  {sp}: lots {len(lots)}, stack {int(lots.stk.sum())} ({lots.stk.mean():.1%}; avg r {lots[lots.stk].r.mean():+.3f} vs first/other "
      f"{lots[~lots.stk].r.mean():+.3f}) | dR {x.dR.sum():+.1f}R, null mean {x.null.sum():+.1f}R (p95 {np.percentile(draws, 95):+.1f}; config at "
      f"{pct:.0f}th pct) | SV {x.SV.sum():+.1f}R ({x.SV.sum() / max(1, x.nstack.sum()):+.3f} per stack lot), day-t {tt(dd):.2f}, "
      f"{100 * (dd > 0).mean():.0f}% days > 0, best day {dd.idxmax()} {dd.max():+.1f}R ({dd.max() / dd.sum() * 100 if dd.sum() > 0 else float('nan'):.0f}% of SV), w/o best {wo:+.1f}R")
    res[sp] = dict(SV=x.SV.sum(), t=tt(dd), wo=wo, pct=pct, dR=x.dR.sum(), p95=np.percentile(draws, 95))
V = SD[SD.split == "VALID"]
fv = V.groupby("fam").agg(n=("nstack", "sum"), SV=("SV", "sum")); fv = fv[fv.n >= 30]
p(f"VALID families (>= 30 stack lots): {int((fv.SV > 0).sum())} better / {int((fv.SV <= 0).sum())} worse: " +
  ", ".join(f"{k} {v.SV:+.1f} ({int(v.n)})" for k, v in fv.sort_values("SV", ascending=False).iterrows()))
sv = V.groupby("setup").agg(n=("nstack", "sum"), SV=("SV", "sum")); sv = sv[sv.n >= 20]
p(f"VALID setups (>= 20 stack lots): {int((sv.SV > 0).sum())} better ({sv.SV[sv.SV > 0].sum():+.1f}R) / {int((sv.SV <= 0).sum())} worse "
  f"({sv.SV[sv.SV <= 0].sum():+.1f}R); best " + ", ".join(f"{k} {v:+.1f}" for k, v in sv.SV.nlargest(3).items()) +
  "; worst " + ", ".join(f"{k} {v:+.1f}" for k, v in sv.SV.nsmallest(3).items()))
for s in PRIM:
    x = SD[SD.setup == s]; l = T[T.setup == s]
    p(f"Primary {s}: " + "; ".join(f"{sp} stack {int(l[l.split == sp].stk.sum())}/{len(l[l.split == sp])} lots, avg r stack "
                                     f"{l[(l.split == sp) & l.stk].r.mean():+.3f} vs other {l[(l.split == sp) & ~l.stk].r.mean():+.3f}, SV "
                                     f"{x[x.split == sp].SV.sum():+.1f}R" for sp in ("TRAIN", "VALID", "LATE")))
fam_ok = len(fv) > 0 and (fv.SV > 0).mean() >= 0.60
ok = res["VALID"]["t"] >= BAR and res["VALID"]["dR"] >= res["VALID"]["p95"] and res["TRAIN"]["SV"] > 0 and res["VALID"]["wo"] > 0 and fam_ok
p(f"PASS {bool(ok)} (VALID t {res['VALID']['t']:.2f} >= {BAR}; VALID dR {res['VALID']['dR']:+.1f} vs null p95 {res['VALID']['p95']:+.1f}; "
  f"TRAIN SV {res['TRAIN']['SV']:+.1f}; VALID SV w/o best {res['VALID']['wo']:+.1f}; families >= 60% better {fam_ok})")
p("Educational only - not financial advice.")
(HERE / "l21_bt_out.txt").write_text("\n".join(out) + "\n")
