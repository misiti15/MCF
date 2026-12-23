# (b), (c): seat-session lost decision bars and projected lost entries / active sessions. Educational only - not financial advice.
import pandas as pd, numpy as np, json, bisect
D = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r3/livelost/"
T = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth/"
rng = np.random.default_rng(20261223)
po = pd.read_csv(D + "polls.csv.gz"); po = po[po.lm.notna() & (po.lm != "") & (po.stale != True)]
po["lmm"] = po.lm.str[:2].astype(int) * 60 + po.lm.str[3:5].astype(int)
EV = {k: set(g.lmm) for k, g in po.groupby(["account", "day"])}
def hhmm(m): return (m // 60) * 100 + m % 60
sn = pd.read_csv(D + "snaps.csv.gz").drop_duplicates(["account", "day", "setup"])
SN = {(r.account, r.day, r.setup): r for r in sn.itertuples()}
sg = pd.read_csv(D + "sigs.csv.gz", usecols=["run_id", "strategy", "min", "status"])
sg = sg[(sg.status != "shadow_session") & sg["min"].between(570, 960)]
EMP = {s: (int(x["min"].min()), int(x["min"].max()), len(x)) for s, x in sg.groupby("strategy")}
seats = pd.read_csv(T + "seats.csv"); seats = seats[seats.seated == 1]
ss = pd.read_csv(T + "setup_sessions.csv")[["setup", "account", "date", "active", "trades", "signals", "sig_submitted", "r"]]
x = seats.merge(ss, on=["setup", "account", "date"], how="left").fillna({"active": 0, "trades": 0, "signals": 0, "sig_submitted": 0, "r": 0})
x = x[[(a, d) in EV for a, d in zip(x.account, x.date)]].copy()
nb, nl, kind = [], [], []
for r in x.itertuples():
    s = SN.get((r.account, r.date, r.setup)); ev = EV[(r.account, r.date)]
    if s is not None and s.type == "lab":
        lo = 950 if pd.isna(s.lo) else max(950, int(s.lo)); hi = 1500 if pd.isna(s.hi) else min(1500, int(s.hi))
        if r.date == "2026-11-27": hi = min(hi, 1300)   # A1: early close
        bars = [m for m in range(589, 900) if m % 5 == 4 and lo <= hhmm(m + 1) <= hi]; kind.append("lab")
    else:
        e = EMP.get(r.setup)
        lo, hi = (e[0], e[1]) if e and e[2] >= 5 else (590, 955)
        bars = list(range(lo, hi + 1)); kind.append("nonlab" if s is not None else "nosnap")
    nb.append(len(bars)); nl.append(sum(b not in ev for b in bars))
x["kind"], x["bars"], x["lost"] = kind, nb, nl
x["set"] = np.where(x.date < "2026-12-08", "design", "holdout"); x["era"] = np.where(x.date < "2026-12-02", "pre", "arena")
x["gy"] = x.account == "graveyard"
x.to_csv(D + "seat_sessions_lost.csv.gz", index=False)
NONLAB = x[x.kind != "lab"].copy(); x = x[x.kind == "lab"].copy()   # A1: primary is lab-only
res = {"seat_sessions_lab": len(x), "nonlab_seat_sessions": len(NONLAB), "nonlab_minute_coverage_lost_share_EXPOSURE_ONLY": round(float(NONLAB.lost.sum() / NONLAB.bars.sum()), 4)}
def boot_days(df, f, n=1000):
    g = {d: v for d, v in df.groupby("date")}; days = list(g); est = []
    for _ in range(n):
        est.append(f(pd.concat([g[d] for d in rng.choice(days, len(days))], ignore_index=True)))
    return [round(float(np.quantile(est, .025)), 4), round(float(np.quantile(est, .975)), 4)]
out = {}
for st in ["design", "holdout", "all"]:
    for gy in [False, True]:
        y = x[(x.gy == gy) & ((x.set == st) if st != "all" else True)]
        if not len(y): continue
        sil = y[y.trades == 0]
        f_share = lambda z: z.lost.sum() / max(1, z.bars.sum())
        f_sil = lambda z: float((z[z.trades == 0].lost > 0).mean())
        # (c) cell rates within this day set
        c = y.groupby(["setup", "account"]).agg(E=("trades", "sum"), Sg=("signals", "sum"), B=("bars", "sum"), L=("lost", "sum")).reset_index()
        c["re"] = c.E / (c.B - c.L).clip(lower=1); c["rs"] = c.Sg / (c.B - c.L).clip(lower=1)
        z = y.merge(c[["setup", "account", "re", "rs"]], on=["setup", "account"])
        z["lam_lo"] = z.re * z.lost; z["lam_hi"] = z.rs * z.lost
        def proj(zz, col):
            seats_n = len(zz); act = (zz.trades > 0).sum()
            gain = (1 - np.exp(-zz.loc[zz.trades == 0, col])).sum()
            return act / seats_n, (act + gain) / seats_n
        a0, alo = proj(z, "lam_lo"); _, ahi = proj(z, "lam_hi")
        out[f"{st}|{'graveyard' if gy else 'testing'}"] = dict(
            seat_sessions=len(y), days=int(y.date.nunique()), silent_share=round(float((y.trades == 0).mean()), 4),
            lost_bar_share_seatweighted=round(float(f_share(y)), 4), ci=boot_days(y, f_share),
            lab_lost_bar_share=round(float(f_share(y[y.kind == "lab"])), 4),
            nonlab_lost_bar_share=round(float(f_share(y[y.kind != "lab"])), 4),
            b_silent_with_lost_bar=round(f_sil(y), 4), b_ci=boot_days(y, f_sil),
            b_silent_with_lost_bar_lab=round(f_sil(y[y.kind == "lab"]), 4),
            entries_obs=int(y.trades.sum()), lost_entries_lower=round(float(z.lam_lo.sum()), 1), lost_entries_upper=round(float(z.lam_hi.sum()), 1),
            lost_entries_lower_ci=boot_days(z, lambda q: q.lam_lo.sum()), lost_entries_upper_ci=boot_days(z, lambda q: q.lam_hi.sum()),
            active_rate_obs=round(float(a0), 4), active_rate_proj_lower=round(float(alo), 4), active_rate_proj_upper=round(float(ahi), 4),
            rel_gain_lower=round(float(alo / a0 - 1), 4), rel_gain_upper=round(float(ahi / a0 - 1), 4),
            PROJECTION_reps_per_week_lower=round(19.3 * alo / a0, 2), PROJECTION_reps_per_week_upper=round(19.3 * ahi / a0, 2),
            avg_R_per_trade_cells_with_lost=round(float(y[y.lost > 0].r.sum() / max(1, y[y.lost > 0].trades.sum())), 4))
res["by_set"] = out
# concentration
h = x[(x.set == "holdout") & ~x.gy]
tr = pd.read_csv(T + "trades.csv", usecols=["account", "date"]); tr = tr[(tr.date >= "2026-12-08") & (tr.account != "graveyard")]
vc = tr.date.value_counts(); res["holdout_top2_days_trade_share"] = round(float(vc.iloc[:2].sum() / vc.sum()), 4); res["holdout_top2_days"] = vc.index[:2].tolist()
lb = h.groupby("date").lost.sum().sort_values(ascending=False)
res["holdout_top2_days_lostbar_share"] = round(float(lb.iloc[:2].sum() / max(1, lb.sum())), 4); res["holdout_top2_lost_days"] = lb.index[:2].tolist()
res["holdout_lost_by_day"] = lb.to_dict()
print(json.dumps(res, indent=1)); json.dump(res, open(D + "res_bc.json", "w"), indent=1)
