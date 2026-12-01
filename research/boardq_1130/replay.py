"""BOARDQ-1130 parts B and C: replay the live journals (drop lots only, never add) under Primary's rules in every
non-Graveyard account, and the SHOCK-V failsafe on the live poll marks.
Inputs: lots.parquet (lots.py) and the poll extracts (polls.py: <acct>_accounts.parquet, <acct>_pos.parquet).
B variants (per account, per setup, per day; R after costs for closed lots, live poll marks for open lots):
  i   -2R per-setup latch on closed R; starts 2 min after the exit that crosses (latch_review_1117 calibration)
  ii  -2R per-setup latch on closed + open R (LATCH-OPEN), checked at every live poll (~1 min) with the poll's per-lot
      marks (unrealized R before exit costs); account-days with no polls fall back to i
  iii i + account halt at closed + open R <= -20 (Primary's LR3 halt: costs-in closed + open marks), checked every poll
  iiic i + account halt on closed R only (2 min lag)
  iv  ii + the same -20R halt
C SHOCK-V: account closed + open R (poll rr + ur) falls >= 16R within 2 min or >= 24R within 10 min, on 2 consecutive polls
  -> no new entries for the rest of the session. Also the scaled thresholds max(8, .5X) / max(12, .75X) with X = 8 x N
  (N = setups the account traded that day; config sigma_r null -> cap x N).
Usage: python replay.py LOTS.parquet POLLDIR OUTDIR. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

L = pd.read_parquet(sys.argv[1]); PD = Path(sys.argv[2]); OUT = Path(sys.argv[3])
LAG = pd.Timedelta(minutes=2)
ACCTS = sorted(L.account.unique())
PA = pd.concat([pd.read_parquet(PD / f"{a}_accounts.parquet") for a in ACCTS])
PP = pd.concat([pd.read_parquet(PD / f"{a}_pos.parquet") for a in ACCTS])
for X in (PA, PP):
    X["ts"] = pd.to_datetime(X.date + " " + X.t)
PA = PA.sort_values("ts").drop_duplicates(["account", "ts"], keep="last")
PP = PP.drop_duplicates(["account", "ts", "symbol", "setup", "side", "entry"], keep="last")
# match poll positions to journal lots: same account/day/symbol/setup/side, open at the poll (poll entry = order price,
# journal entry = fill, so the nearest entry price breaks ties); one lot per position per poll
L = L.reset_index(drop=True); L["lid"] = L.index
PP = PP.reset_index(drop=True); PP["pid"] = PP.index
M = PP.merge(L[["account", "date", "symbol", "strategy", "side", "entry", "et", "xt", "lid"]].rename(columns={"strategy": "setup", "entry": "fill"}),
             on=["account", "date", "symbol", "setup", "side"], how="inner")
M = M[(M.et <= M.ts + pd.Timedelta(seconds=90)) & (M.xt >= M.ts - pd.Timedelta(minutes=3))]
M["dist"] = (M.entry - M.fill).abs() / M.fill
M = M.sort_values("dist").drop_duplicates("pid").drop_duplicates(["ts", "account", "lid"])
PP = PP.merge(M[["pid", "lid"]], on="pid", how="left")
M = PP
match_rate = float(M.lid.notna().mean())
M["ur"] = M.ur.fillna(0.0)
print("poll positions", len(M), "matched to a lot", round(match_rate, 3))


def latch_closed(g):
    """g = one setup-day; return latch start time (or NaT)."""
    h = g.sort_values("xt"); c = h.r.cumsum()
    hit = h.xt[c <= -2.0]
    return hit.iloc[0] + LAG if len(hit) else pd.NaT


res_lots = []
halt_rows = []
for (a, d), g in L.groupby(["account", "date"]):
    pa = PA[(PA.account == a) & (PA.date == d)]
    pp = M[(M.account == a) & (M.date == d)]
    has_polls = len(pa) > 0
    times = pa.ts.sort_values().to_numpy()
    T_i, T_ii = {}, {}
    for s, gs in g.groupby("strategy"):
        T_i[s] = latch_closed(gs)
        if not has_polls:
            T_ii[s] = T_i[s]; continue
        ur = pp[pp.setup == s].groupby("ts").ur.sum().reindex(times, fill_value=0.0).to_numpy()
        xs = np.sort(gs.xt.to_numpy()); rs = gs.sort_values("xt").r.cumsum().to_numpy()
        idx = np.searchsorted(xs, times, side="right")
        closed = np.where(idx > 0, rs[np.maximum(idx - 1, 0)], 0.0)
        tot = closed + ur
        hit = np.nonzero(tot <= -2.0)[0]
        T_ii[s] = pd.Timestamp(times[hit[0]]) if len(hit) else pd.NaT
    g = g.copy()
    for v, T in (("i", T_i), ("ii", T_ii)):
        tt = g.strategy.map(T)
        g[f"k_{v}"] = tt.isna() | (g.et <= tt)
    # account halts on top of i / ii
    for v, base in (("iii", "k_i"), ("iv", "k_ii"), ("iiic", "k_i")):
        kept = g[g[base]]
        H = pd.NaT
        if v == "iiic" or not has_polls:
            h = kept.sort_values("xt"); c = h.r.cumsum(); hit = h.xt[c <= -20.0]
            H = hit.iloc[0] + LAG if len(hit) else pd.NaT
        else:
            keep_ids = set(kept.lid)
            q = pp[pp.lid.isna() | pp.lid.isin(keep_ids)]
            ur = q.groupby("ts").ur.sum().reindex(times, fill_value=0.0).to_numpy()
            xs = np.sort(kept.xt.to_numpy()); rs = kept.sort_values("xt").r.cumsum().to_numpy()
            idx = np.searchsorted(xs, times, side="right")
            closed = np.where(idx > 0, rs[np.maximum(idx - 1, 0)], 0.0)
            hit = np.nonzero(closed + ur <= -20.0)[0]
            H = pd.Timestamp(times[hit[0]]) if len(hit) else pd.NaT
        g[f"k_{v}"] = g[base] & (pd.isna(H) | (g.et <= H))
        if pd.notna(H):
            halt_rows.append(dict(variant=v, account=a, date=d, halt_at=H.strftime("%H:%M"),
                                  lots_blocked=int((g[base] & ~g[f"k_{v}"]).sum()),
                                  R_blocked=round(float(g.loc[g[base] & ~g[f"k_{v}"], "r"].sum()), 2)))
    g["polls"] = has_polls
    res_lots.append(g)
K = pd.concat(res_lots)
halts = pd.DataFrame(halt_rows)
VARS = ["i", "ii", "iii", "iiic", "iv"]

# top 30 setups (board score A = R / (lots + 20), window, >= 20 lots)
S = K.groupby("strategy").agg(n=("r", "size"), R=("r", "sum"))
S["A"] = S.R / (S.n + 20)
top30 = S[S.n >= 20].sort_values("A", ascending=False).head(30).index
summ, per_setup = [], {}
for v in VARS:
    kk = K[K[f"k_{v}"]]
    b = K.groupby("strategy").r.sum(); k = kk.groupby("strategy").r.sum().reindex(b.index, fill_value=0.0)
    dlt = k - b; per_setup[v] = dlt
    bn = K.groupby("strategy").size(); kn = kk.groupby("strategy").size().reindex(bn.index, fill_value=0)
    dd = (kk.groupby("date").r.sum().reindex(K.date.unique(), fill_value=0.0) - K.groupby("date").r.sum())
    rem = 1 - kn / bn
    acc = {}
    for a in ACCTS:
        ka, ba = kk[kk.account == a], K[K.account == a]
        acc[a] = dict(R_actual=round(float(ba.r.sum()), 1), R_rule=round(float(ka.r.sum()), 1),
                      removed_pct=round(100 * (1 - len(ka) / len(ba)), 1),
                      halt_days=int(((halts.variant == v) & (halts.account == a)).sum()) if len(halts) else 0)
    summ.append(dict(variant=v, R_actual=round(float(K.r.sum()), 1), R_rule=round(float(kk.r.sum()), 1),
                     dR=round(float(dlt.sum()), 1), dR_wo_1125=round(float(dd.drop("2026-11-25", errors="ignore").sum()), 1),
                     dR_1125=round(float(dd.get("2026-11-25", 0.0)), 1),
                     lots_removed=int(len(K) - len(kk)), removed_pct=round(100 * (1 - len(kk) / len(K)), 1),
                     removed_avg_r=round(float((K.r.sum() - kk.r.sum()) / max(1, len(K) - len(kk))), 3),
                     setups_better=int((dlt > 0.05).sum()), setups_worse=int((dlt < -0.05).sum()), setups_same=int((dlt.abs() <= 0.05).sum()),
                     sum_gain_better=round(float(dlt[dlt > 0.05].sum()), 1), sum_loss_worse=round(float(dlt[dlt < -0.05].sum()), 1),
                     worst_setup=[dlt.idxmin(), round(float(dlt.min()), 1)], best_setup=[dlt.idxmax(), round(float(dlt.max()), 1)],
                     days_better=int((dd > 0.05).sum()), days_worse=int((dd < -0.05).sum()),
                     top30_lots_actual=int(bn[top30].sum()), top30_lots_rule=int(kn[top30].sum()),
                     top30_median_removed_pct=round(100 * float(rem[top30].median()), 1),
                     top30_losing_gt20pct=int((rem[top30] > 0.2).sum()),
                     top30_dR=round(float(dlt[top30].sum()), 1), top30_better=int((dlt[top30] > 0.05).sum()), top30_worse=int((dlt[top30] < -0.05).sum()),
                     setups_losing_gt20pct=int((rem > 0.2).sum()),
                     accounts=acc))
pd.DataFrame(per_setup).assign(lots=K.groupby("strategy").size(), R_actual=K.groupby("strategy").r.sum()).round(2).to_csv(OUT / "B_per_setup_dR.csv")
halts.to_csv(OUT / "B_halt_days.csv", index=False)
res = {"note": "Educational only - not financial advice. BOARDQ-1130 replay.py", "lots": int(len(K)),
       "acct_days": int(K.groupby(["account", "date"]).ngroups), "acct_days_without_polls": int((~K.groupby(["account", "date"]).polls.first()).sum()),
       "poll_position_match_rate": round(match_rate, 3), "B": summ}

# ---------------- C: SHOCK-V on live poll marks (actual books)
def drops(s, mins):
    v, ti = s.to_numpy(), s.index.to_numpy(); out = np.zeros(len(v))
    for i in range(len(v)):
        j = np.searchsorted(ti, ti[i] - np.timedelta64(mins * 60 + 30, "s"))
        if j < i:
            out[i] = v[i] - v[j:i].max()
    return out


crow = []
for (a, d), p in PA.groupby(["account", "date"]):
    p = p[(p.ts.dt.hour * 60 + p.ts.dt.minute >= 570) & (p.ts.dt.hour * 60 + p.ts.dt.minute <= 960)].sort_values("ts")
    if len(p) < 3:
        continue
    s = pd.Series((p.rr + p.ur).to_numpy(), index=p.ts.to_numpy())
    d2, d10 = drops(s, 2), drops(s, 10)
    lots = L[(L.account == a) & (L.date == d)]
    N = max(1, lots.strategy.nunique()); X = 8.0 * N
    for tag, t1, t2 in (("fixed16_24", 16.0, 24.0), ("scaledX8N", max(8, .5 * X), max(12, .75 * X))):
        cond = (d2 <= -t1) | (d10 <= -t2)
        two = cond & np.r_[False, cond[:-1]]
        if two.any():
            i = int(np.argmax(two)); ft = s.index[i]
            bl = lots[lots.et > ft]
            crow.append(dict(rule=tag, account=a, date=d, fire_at=str(pd.Timestamp(ft).time())[:5], thr=f"{t1:.0f}/{t2:.0f}",
                             drop2=round(float(d2[i]), 1), drop10=round(float(d10[i]), 1), mark_at_fire=round(float(s.iloc[i]), 1),
                             lots_blocked=len(bl), R_blocked=round(float(bl.r.sum()), 2), day_R=round(float(lots.r.sum()), 1)))
C = pd.DataFrame(crow)
C.to_csv(OUT / "C_shockv_fires.csv", index=False)
cs = {}
for tag, g in C.groupby("rule"):
    cs[tag] = dict(fires=len(g), per_account=g.groupby("account").size().to_dict(), lots_blocked=int(g.lots_blocked.sum()),
                   R_blocked=round(float(g.R_blocked.sum()), 1), good_fires=int((g.R_blocked < 0).sum()), harmful_fires=int((g.R_blocked > 0).sum()),
                   R_blocked_wo_1125=round(float(g[g.date != "2026-11-25"].R_blocked.sum()), 1))
res["C"] = cs
res["C_account_days_with_polls"] = int(PA.groupby(["account", "date"]).ngroups)
(OUT / "BC_results.json").write_text(json.dumps(res, indent=1, default=str))
pd.set_option("display.width", 250)
print(pd.DataFrame([{k: v for k, v in x.items() if k != "accounts"} for x in summ]).to_string())
for x in summ:
    print(x["variant"], pd.DataFrame(x["accounts"]).T.to_string())
print(halts.to_string())
print(json.dumps(cs, indent=1))
print(C.to_string())
