"""LOCKIN-1130 Part 1 live anatomy (PREREG): per account-day open+closed R curve per minute from the journals (closed
lots at their exit minute, LR8 R) and the runner's poll marks (open lots; before 11-12 less the account's average lot cost
per open lot). Peak time, give-back, P(regain the running max | fell D below it) vs a within-day shuffle null, 5-minute
autocorrelation, peak->close decomposition (open-at-peak lots / entries after the peak / costs / exit reasons / side
share), SPY move after the peak, exposure ramp. Usage: python live_anatomy.py LIVE_DIR OUTDIR.
Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathstats import BUCKETS, bucket, recover_events, shuffle_null, ac5, day_summary  # noqa: E402

LIVE, OUT = sys.argv[1], sys.argv[2]
os.environ["LOCKIN_LIVE"] = LIVE
from live_common import NAMES, J, GRID, curves  # noqa: E402
rng = np.random.default_rng(1130)


def decompose(dd, pk_m):
    """peak->close split: lots open at the peak (final R - mark at the peak), entries after the peak."""
    j = dd["j"]; pos = dd["pos"]
    tms = np.sort(pos.tm.unique()) if len(pos) else np.array([])
    res = dict(open_win=0.0, open_lose=0.0, after=0.0, after_cost=0.0, n_after=0, n_open=0, maj_share=np.nan,
               open_cost=0.0, by_exit={})
    aft = j[j.em > pk_m + 1.5]
    res["after"] = aft.r.sum(); res["after_cost"] = aft.cost.sum(); res["n_after"] = len(aft)
    if dd.get("lotmark") is not None:
        i = int(pk_m) - 570; used = []
        for kx, mk in dd["lotmark"].items():
            if np.isfinite(mk[i]):
                q = j.loc[kx]; ch = float(q.r) - mk[i]; used.append(q.side)
                res["open_win" if mk[i] > 0 else "open_lose"] += ch
                res["open_cost"] += float(q.cost) * 0.5
                er = str(q.exit_reason); res["by_exit"][er] = res["by_exit"].get(er, 0.0) + ch
        res["n_open"] = len(used)
        if used:
            res["maj_share"] = max(sum(1 for u in used if u > 0), sum(1 for u in used if u < 0)) / len(used)
        return res
    if len(tms):
        t0 = tms[np.argmin(np.abs(tms - (pk_m + 0.5)))]
        if abs(t0 - pk_m) <= 3:
            pp = pos[pos.tm == t0]; used = set()
            res["n_open"] = len(pp)
            if len(pp):
                sd = pp.side.value_counts(); res["maj_share"] = sd.max() / len(pp)
            for q in pp.itertuples():
                m = j[(j.symbol == q.symbol) & (j.strategy == q.strategy) & (j.side == q.side) & (j.em <= t0 + 1.5) & (j.xm >= t0 - 1.5)
                      & ~j.index.isin(used)]
                if not len(m):
                    continue
                m = m.iloc[(m.entry - q.entry).abs().argsort()[:1]]; used.add(m.index[0])
                ur = q.ur - dd.get("cbar", 0.0)
                ch = float(m.r.iloc[0]) - ur
                if ur > 0:
                    res["open_win"] += ch
                else:
                    res["open_lose"] += ch
                res["open_cost"] += float(m.cost.iloc[0]) * 0.5
                er = str(m.exit_reason.iloc[0])
                res["by_exit"][er] = res["by_exit"].get(er, 0.0) + ch
    return res


rows, rec, decs, ramp, acr, drift = [], [], [], [], [], []
import json as _json, subprocess as _sp
EQ = {}
try:
    _eh = _json.loads(_sp.run(["git", "-C", "/home/user/MCF", "show", "origin/mcf-data:status.json"], capture_output=True).stdout)["equity_history"]
    _ks = sorted(_eh)
    for i, kk in enumerate(_ks[1:], 1):
        EQ[kk] = _eh[_ks[i - 1]]["equity_close"]  # previous close
except Exception:
    pass
for a, nm in NAMES.items():
    if not os.path.exists(f"{LIVE}/polls_{a}.parquet"):
        continue
    CV = curves(a)
    if not CV:
        continue
    dayR = pd.Series({d: v["cu"][-1] for d, v in CV.items()})
    sd = dayR.std()
    for d, v in CV.items():
        cu = v["cu"]; s = day_summary(cu)
        k = s["peak_m"] - 570
        spy = v["spy"]; s0 = spy[k] if np.isfinite(spy[k]) else np.nan
        spy_after = (spy[-1] / s0 - 1) * 100 if np.isfinite(s0) and np.isfinite(spy[-1]) else np.nan
        netpk = v["net"][k]
        signed = -np.sign(netpk) * spy_after if np.isfinite(spy_after) and netpk != 0 else np.nan  # >0 = market moved against the book
        sp = spy[np.isfinite(spy)]
        spy_low_m = 570 + int(np.nanargmin(spy)) if len(sp) else np.nan
        spy_high_m = 570 + int(np.nanargmax(spy)) if len(sp) else np.nan
        dec = decompose(v, s["peak_m"])
        jd = v["j"]
        em_, xm_, sd_ = jd.em.to_numpy(), jd.xm.to_numpy(), jd.side.to_numpy()
        nop = np.array([((em_ <= m + 0.999) & (xm_ > m + 0.999)).sum() for m in GRID])
        nsh = np.array([((em_ <= m + 0.999) & (xm_ > m + 0.999) & (sd_ < 0)).sum() for m in GRID])
        okm = nop >= 3
        maj = np.maximum(nsh, nop - nsh)[okm] / nop[okm] if okm.any() else np.array([])
        thr = 0.25 * sd
        hit = np.flatnonzero(cu >= thr)
        eq = EQ.get(d) if a == "primary" else None
        thr01 = 0.001 * eq / jd.risk_usd.mean() if eq else np.nan
        hit01 = np.flatnonzero(cu >= thr01) if eq else np.array([])
        for a0, b0, lab in BUCKETS:
            i0, i1 = a0 - 570, b0 - 570
            seg = cu[i0:min(i1 + 1, len(cu))]
            drift.append(dict(acct=nm, bucket=lab, dR=float(seg[-1] - seg[0]) if len(seg) > 1 else 0.0, lotmin=float(nop[i0:i1].sum())))
        rows.append(dict(acct=nm, date=d, sd=sd, src=v['src'], **s, peak_bucket=bucket(s["peak_m"]), spy_after_pk=spy_after,
                         net_at_peak=netpk, mkt_against=signed, spy_low_m=spy_low_m, spy_high_m=spy_high_m,
                         short_share=(jd.side < 0).mean(), lots=len(jd), first_hour_share=(jd.em < 630).mean(), maj_base=float(maj.mean()) if len(maj) else np.nan, open_at_peak=int(nop[k]), open_max_after=int(nop[k:].max()), lotmin_before=float(nop[:k].sum()), lotmin_after=float(nop[k:].sum()), hit_m=(570 + int(hit[0])) if len(hit) else np.nan, thr01=thr01, hit01_m=(570 + int(hit01[0])) if len(hit01) else np.nan,
                         cost_day=jd.cost.sum(), **{k2: v2 for k2, v2 in dec.items() if k2 != "by_exit"}))
        for er, val in dec["by_exit"].items():
            decs.append(dict(acct=nm, date=d, exit_reason=er, change=val))
        for D in (0.5, 1.0, 2.0):
            h, r = recover_events(cu, D * sd)
            hn, rn = shuffle_null(cu, D * sd, rng, n=100)
            rec.append(dict(acct=nm, date=d, D=D, hit=h, rec=r, null_hit=hn, null_rec=rn))
        c, n = ac5(cu); acr.append(dict(acct=nm, date=d, ac5=c, n=n))
        for a0, b0, lab in BUCKETS:
            ramp.append(dict(acct=nm, bucket=lab, entries=int(((jd.em >= a0) & (jd.em < b0)).sum()),
                             open_avg=float(np.mean([((jd.em <= m) & (jd.xm > m)).sum() for m in range(a0, b0, 5)]))))
    print(nm, len(CV), flush=True)

R = pd.DataFrame(rows); RC = pd.DataFrame(rec); DE = pd.DataFrame(decs); RA = pd.DataFrame(ramp); AC = pd.DataFrame(acr)
os.makedirs(OUT, exist_ok=True)
R.to_csv(f"{OUT}/live_days.csv", index=False); RC.to_csv(f"{OUT}/live_recover.csv", index=False)
DE.to_csv(f"{OUT}/live_exit_reasons.csv", index=False)
order = list(NAMES.values())
T = []
for nm in order:
    x = R[R.acct == nm]
    if not len(x):
        continue
    up = x[x.peak >= 0.25 * x.sd]
    T.append(dict(acct=nm, days=len(x), sd=x.sd.iloc[0], R=x.close.sum(), red=int((x.close <= 0).sum()),
                  peak_med=x.peak.median(), giveback_mean=x.giveback.mean(), giveback_tot=x.giveback.sum(),
                  pk_before_1030=(x.peak_m < 630).mean(), pk_before_1100=(x.peak_m < 660).mean(),
                  up_days=len(up), up_closed_red=int((up.close <= 0).sum()), up_kept_half=int((up.close >= 0.5 * up.peak).sum()),
                  open_win=x.open_win.sum(), open_lose=x.open_lose.sum(), after=x.after.sum(), after_cost=x.after_cost.sum(),
                  maj_share_pk=x.maj_share.mean(), short_share=x.short_share.mean(), first_hour=x.first_hour_share.mean(),
                  ac5=AC[AC.acct == nm].ac5.mean()))
T = pd.DataFrame(T)
DR = pd.DataFrame(drift).groupby(["acct", "bucket"]).sum()
DR["R_per_lot_hour"] = DR.dR / DR.lotmin * 60
up2 = R[R.peak >= 0.25 * R.sd]
PB2 = up2.groupby(["acct", "peak_bucket"]).size().unstack(fill_value=0).reindex(order).dropna(how="all")
HB = R[R.hit_m.notna()].assign(hb=lambda x: x.hit_m.map(bucket)).groupby("acct").agg(
    hit_days=("date", "size"), hit_before_1100=("hit_m", lambda m: (m < 660).sum()),
    then_green=("close", lambda c: (c > 0).sum())).reindex(order).dropna(how="all")
P01 = R[(R.acct == "Primary")].copy()
P01 = dict(days=len(P01), thr01_med=P01.thr01.median(), hit01=int(P01.hit01_m.notna().sum()),
           hit01_before_1030=int((P01.hit01_m < 630).sum()), hit01_before_1100=int((P01.hit01_m < 660).sum()),
           hit01_then_green=int(((P01.hit01_m.notna()) & (P01.close > 0)).sum()),
           hit01_early_then_green=int(((P01.hit01_m < 660) & (P01.close > 0)).sum()),
           hit01_early_then_red=int(((P01.hit01_m < 660) & (P01.close <= 0)).sum()))
G = RC.groupby(["acct", "D"]).agg(events=("hit", "sum"), recovered=("rec", "sum"), nh=("null_hit", "sum"), nr=("null_rec", "sum")).reset_index()
G["P_obs"] = G.recovered / G.events; G["P_null"] = G.nr / G.nh
G["acct"] = pd.Categorical(G.acct, order); G = G.sort_values(["acct", "D"])
PB = R.groupby(["acct", "peak_bucket"]).size().unstack(fill_value=0).reindex(order).dropna(how="all")
pooled = RC.groupby("D").agg(events=("hit", "sum"), recovered=("rec", "sum"), nh=("null_hit", "sum"), nr=("null_rec", "sum"))
pooled["P_obs"] = pooled.recovered / pooled.events; pooled["P_null"] = pooled.nr / pooled.nh
# give-back regression on market move against the book (days with peak >= 0.25 sd)
up = R[(R.peak >= 0.25 * R.sd) & R.mkt_against.notna()].copy(); up["gb_sd"] = up.giveback / up.sd
reg = []
for nm, x in list(up.groupby("acct")) + [("ALL", up)]:
    if len(x) > 4:
        b = np.polyfit(x.mkt_against, x.gb_sd, 1); rr = np.corrcoef(x.mkt_against, x.gb_sd)[0, 1]
        reg.append(dict(acct=nm, n=len(x), slope_sd_per_pct=b[0], r=rr, against_share=(x.mkt_against > 0).mean(),
                        gb_sd_against=x[x.mkt_against > 0].gb_sd.mean(), gb_sd_with=x[x.mkt_against <= 0].gb_sd.mean()))
REG = pd.DataFrame(reg)
# peak time vs SPY extreme time for net-short / net-long books
R["spy_ext_m"] = np.where(R.net_at_peak < 0, R.spy_low_m, R.spy_high_m)
R["pk_vs_spy"] = (R.peak_m - R.spy_ext_m).abs()
EX = DE.groupby(["acct", "exit_reason"]).change.sum().unstack(fill_value=0).reindex(order).dropna(how="all").round(1)
RAMP = RA.groupby(["acct", "bucket"]).agg(entries=("entries", "sum"), open_avg=("open_avg", "mean")).reset_index()
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
txt = "PER ACCOUNT (R after LR8 costs; peak/give-back from the open+closed curve)\n" + T.round(2).to_string(index=False)
txt += "\n\nPEAK TIME BUCKETS (account-days)\n" + PB.to_string()
txt += "\n\nPEAK TIME BUCKETS, days with peak >= 0.25 daily sd\n" + PB2.to_string()
txt += "\n\nDays whose curve reached +0.25 sd: how many reached it before 11:00 and how many closed green\n" + HB.to_string()
txt += "\n\nPrimary, +0.1% of the account (prior equity close / mean risk per lot):\n" + str({k2: (round(v2, 2) if isinstance(v2, float) else v2) for k2, v2 in P01.items()})
txt += "\n\nCURVE DRIFT PER LOT-HOUR BY TIME OF DAY (R change of the open+closed curve / open lot-hours)\n" + DR.R_per_lot_hour.unstack().reindex(order).dropna(how="all").round(3).to_string()
txt += "\n\nOPEN LOTS: at the peak vs the most open later in the day, mean; majority-side share at the peak vs at all minutes with >= 3 lots\n" + R.groupby("acct")[["open_at_peak", "open_max_after", "lotmin_before", "lotmin_after", "maj_share", "maj_base"]].mean().reindex(order).dropna(how="all").round(2).to_string()
txt += "\n\nP(regain running max | fell D x daily sd below it, while up) vs within-day shuffle null\n" + G.round(3).to_string(index=False)
txt += "\n\npooled\n" + pooled.round(3).to_string()
txt += "\n\nGIVE-BACK (in daily sd) vs SPY move from peak to close signed against the book's net side (days with peak >= 0.25 sd)\n" + REG.round(3).to_string(index=False)
txt += "\n\n|book peak minute - SPY extreme minute| median by account: " + R.groupby("acct").pk_vs_spy.median().reindex(order).dropna().round(0).to_string()
txt += "\n\nCHANGE OF LOTS OPEN AT THE PEAK, by exit reason (R)\n" + EX.to_string()
txt += "\n\nEXPOSURE RAMP (entries per bucket, total; avg open lots)\n" + RAMP.pivot(index="acct", columns="bucket", values="entries").reindex(order).dropna(how="all").to_string()
txt += "\n" + RAMP.pivot(index="acct", columns="bucket", values="open_avg").reindex(order).dropna(how="all").round(1).to_string()
open(f"{OUT}/live_anatomy_out.txt", "w").write(txt + "\n\nEducational only - not financial advice.\n"); print(txt)
