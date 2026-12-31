"""KQ-07 skeptic 1, check 4: are the real-record alarms a rulebook change, a gap, a move or a survivor effect?
Educational only - not financial advice.

Source: Live (paper run 1), R after LR8 costs, arena setup x active session (Graveyard rows only to mark moves),
2026-10-06..12-30. Everything after idx 39 is under the ARENA rulebook (2026-12-02: 1R halved to 0.125% of equity,
-2R per-setup stop on closed R, cost filter 0.15R; halt change 12-03). Descriptive counts of what was already scored;
no new statistic on the HOLDOUT, no setup verdict (rule 26).
Run: PYTHONDONTWRITEBYTECODE=1 python3 code/s1_regime.py -> results/s1_regime.json
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s1_engine as E  # noqa: E402
from kq07_load import load_setup_day, load_sessions  # noqa: E402

S = load_sessions()
P = E.panel(59)
G = load_setup_day(pool="graveyard")
I = load_setup_day(pool="all", idle=True); I = I[I.idle == 1]
out = {}

# ---------------------------------------------------------------- monitored setup-sessions and their attributes
P = P.sort_values(["series", "session_idx"]).reset_index(drop=True)
P["t"] = P.groupby("series").cumcount() + 1
P["cl"] = P.groupby("series").n_lots.cumsum()
P["prev_idx"] = P.groupby("series").session_idx.shift(1)
P["gap"] = P.session_idx - P.prev_idx - 1                       # calendar sessions without a lot since the last active one
P["prev_accts"] = P.groupby("series").accts.shift(1)
P["acct_move"] = ((P.accts != P.prev_accts) & P.prev_accts.notna()).astype(int)
P["acct_move3"] = P.groupby("series").acct_move.transform(lambda s: s.rolling(4, min_periods=1).max())
P["cfg3"] = P.groupby("series").cfg_change.transform(lambda s: s.rolling(4, min_periods=1).max())
gy = {s: g.session_idx.to_numpy() for s, g in G.groupby("series")}
P["gy_between"] = [int(s in gy and np.any((gy[s] > (p if p == p else -1)) & (gy[s] < d))) for s, p, d in zip(P.series, P.prev_idx, P.session_idx)]
P["gy_before"] = [int(s in gy and np.any(gy[s] < d)) for s, d in zip(P.series, P.session_idx)]
bench = I[(I.benched == 1)].groupby("setup").session_idx.apply(set).to_dict()
P["bench_between"] = [int(any((p if p == p else -1) < b < d for b in bench.get(s, ()))) for s, p, d in zip(P.series, P.prev_idx, P.session_idx)]
P["mon"] = ((P.t >= 16) & (P.cl >= 30)).astype(int)
P["first_mon"] = ((P.mon == 1) & (P.groupby("series").mon.cumsum() == 1)).astype(int)
M = P[P.mon == 1]
H = M[M.session_idx.between(43, 55)]
out["monitored"] = dict(DEV=[int((M.session_idx <= 39).sum()), int(M[M.session_idx <= 39].series.nunique())],
                        ARENA_band=[int(M.session_idx.between(40, 42).sum()), int(M[M.session_idx.between(40, 42)].series.nunique())],
                        HOLDOUT=[len(H), int(H.series.nunique())], per_date_min_max=[int(H.groupby("session_idx").size().min()), int(H.groupby("session_idx").size().max())])
attrs = ["first_mon", "acct_move", "acct_move3", "cfg_change", "cfg3", "gy_between", "gy_before", "bench_between", "half_day", "short_pack"]
base = {a: float(H[a].mean()) for a in attrs}
base["gap_ge3"] = float((H.gap >= 3).mean()); base["gap_mean"] = float(H.gap.mean())

# ---------------------------------------------------------------- the alarms that were scored / listed
al = pd.concat([pd.read_csv(E.RES / f"alarms_{a}.csv") for a in "ABC"])
al = al[(al.pool == "arena") & np.isclose(al.alpha, 0.10) & (al.series_type == "X1") & (al.repeat == 0)]
al = al.merge(P[["series", "session_idx", "gap", "t", "half_day", "short_pack"] + [a for a in attrs if a not in ("half_day", "short_pack")]],
              left_on=["setup", "fire_idx"], right_on=["series", "session_idx"], how="left")
assert al.t.notna().all() and (al.t == al.n_active_at_fire).all()
fam = lambda c: "level rule (ROLL / CUM / FOOT)" if c in ("B-ROLL5", "B-ROLL10", "B-ROLL20", "B-CUM", "B-FOOT") else ("rolling vs early level (ROLLZ)" if "ROLLZ" in c else "outside (CUSUM / PH / BOCPD / SR)")
al["fam"] = al.config.map(fam)
ho = al[al.band == "HOLDOUT"]
tab = {}
for f, g in list(ho.groupby("fam")) + [("ALL 20", ho)]:
    r = dict(alarms=len(g), setups=int(g.setup.nunique()), dates=int(g.fire_idx.nunique()))
    for a in attrs:
        r[a] = int(g[a].sum())
    r["gap_ge3"] = int((g.gap >= 3).sum())
    tab[f] = r
out["holdout_alarm_attributes_counts"] = tab
out["holdout_base_rate_over_267_monitored"] = base
out["holdout_alarms_expected_by_base_rate_ALL20"] = {a: round(base[a] * len(ho), 2) for a in base if a != "gap_mean"}
bd = al[al.band == "ARENA"]
out["arena_band_alarms"] = dict(n=len(bd), by_date=bd.fire_session.value_counts().sort_index().to_dict(), by_family=bd.fam.value_counts().to_dict())

# alarms per date against ledger entries, monitored series, half-days
d = S[S.session_idx.between(40, 55)][["date", "session_idx", "ledger_entries_effective", "half_day", "arena_setup_mean_r"]].copy()
d["monitored"] = d.session_idx.map(M.groupby("session_idx").size()).fillna(0).astype(int)
for f in ("level rule (ROLL / CUM / FOOT)", "rolling vs early level (ROLLZ)", "outside (CUSUM / PH / BOCPD / SR)"):
    d[f[:7]] = d.session_idx.map(al[al.fam == f].groupby("fire_idx").size()).fillna(0).astype(int)
d["all20"] = d[["level r", "rolling", "outside"]].sum(1)
hd = d[d.session_idx >= 43]
out["alarms_by_date_idx40_55"] = d.to_dict("records")
out["holdout_corr_alarms_per_date"] = dict(with_ledger_entries=float(np.corrcoef(hd.all20, hd.ledger_entries_effective)[0, 1]),
                                           with_arena_day_mean_r=float(np.corrcoef(hd.all20, hd.arena_setup_mean_r)[0, 1]),
                                           with_monitored_count=float(np.corrcoef(hd.all20, hd.monitored)[0, 1]))

# ---------------------------------------------------------------- the ARENA step as the detectors saw it (frozen z)
rows = []
for s, g in P.groupby("series"):
    if len(g) < 16:
        continue
    x = g.mean_r.to_numpy(float)[None, :]
    W = E.clip(x)[0]
    mu0 = W[:15].mean(); s0 = max(W[:15].std(ddof=1), 0.10)
    z = (W - mu0) / s0
    idx = g.session_idx.to_numpy(); t = np.arange(1, len(g) + 1)
    era = "pre" if idx[:15].max() < 40 else ("post" if idx[:15].min() >= 40 else "straddle")
    for k in np.nonzero((t >= 16))[0]:
        rows.append((s, int(idx[k]), float(z[k]), era, float(mu0), float(s0)))
Z = pd.DataFrame(rows, columns=["series", "idx", "z", "era", "mu0", "s0"])
zs = lambda q: dict(setup_sessions=len(q), series=int(q.series.nunique()), mean_z=float(q.z.mean()),
                    mean_of_series_mean_z=float(q.groupby("series").z.mean().mean()), sd_z=float(q.z.std()),
                    share_z_below_minus1=float((q.z < -1).mean()))
out["frozen_z_after_warmup"] = {"DEV (idx 16th session..39)": zs(Z[Z.idx <= 39]), "ARENA band + HOLDOUT + tail (idx 40..59), all": zs(Z[Z.idx >= 40]),
                                "idx 40..59, reference all before ARENA": zs(Z[(Z.idx >= 40) & (Z.era == "pre")]),
                                "idx 40..59, reference straddles ARENA": zs(Z[(Z.idx >= 40) & (Z.era == "straddle")])}
both = []
for s, g in P.groupby("series"):
    a, b = g[g.session_idx <= 39].mean_r, g[g.session_idx >= 40].mean_r
    if len(a) >= 8 and len(b) >= 8:
        both.append((s, a.mean(), b.mean(), a.std(), b.std()))
B = pd.DataFrame(both, columns=["series", "m_pre", "m_post", "sd_pre", "sd_post"])
dd = B.m_post - B.m_pre
out["arena_step_series_with_8_sessions_each_side"] = dict(n=len(B), mean_pre=float(B.m_pre.mean()), mean_post=float(B.m_post.mean()),
                                                          mean_diff=float(dd.mean()), t_over_series=float(dd.mean() / (dd.std() / np.sqrt(len(dd)))),
                                                          n_up=int((dd > 0).sum()), median_sd_ratio_post_over_pre=float((B.sd_post / B.sd_pre).median()),
                                                          n_sd_smaller_after=int((B.sd_post < B.sd_pre).sum()))

# ---------------------------------------------------------------- survivorship: who gets monitored
A0 = P.groupby("series").agg(first=("session_idx", "min"), last=("session_idx", "max"), n=("date", "size"),
                             n_dev=("session_idx", lambda v: int((v <= 39).sum())), lots=("n_lots", "sum")).reset_index()
early = {s: g.sort_values("session_idx").head(10) for s, g in P.groupby("series")}
A0["mean_first10"] = A0.series.map({s: float(g.mean_r.mean()) for s, g in early.items()})
A0["gy_after"] = [int(s in gy and gy[s].max() > l) for s, l in zip(A0.series, A0["last"])]
A0["gy_ever"] = A0.series.isin(list(gy)).astype(int)
st = A0[A0["first"] <= 24]                                # had at least 15 calendar sessions of DEV left
mon_dev = st[st.n_dev >= 15]; not_mon = st[st.n_dev < 15]
sv = lambda q: dict(series=len(q), mean_of_mean_R_first10_sessions=float(q.mean_first10.mean()), median_first10=float(q.mean_first10.median()),
                    moved_to_graveyard_later=int(q.gy_after.sum()), median_active_sessions=float(q.n.median()))
out["survivorship_arena_series_started_by_idx24"] = dict(reached_15_dev_sessions=sv(mon_dev), did_not=sv(not_mon),
                                                         did_not_and_in_graveyard_after=sv(not_mon[not_mon.gy_after == 1]))
hs = A0[A0.series.isin(H.series.unique())]
out["holdout_monitored_50"] = dict(series=len(hs), graveyard_time_before_or_after=int(hs.gy_ever.sum()), left_for_graveyard_after_last_arena_session=int(hs.gy_after.sum()),
                                   last_arena_session_before_idx55=int((hs["last"] < 55).sum()))
out["arena_series_total"] = dict(all=len(A0), reach_16_sessions_30_lots=int(P[P.mon == 1].series.nunique()))
fw = P[P.session_idx.between(44, 59)]
out["forward_window_sessions_idx44_59"] = dict(setup_sessions=len(fw), share_in_thin_year_end_idx53_59=float((fw.session_idx >= 53).mean()),
                                               share_half_day_1224=float((fw.half_day == 1).mean()))
(E.RES / "s1_regime.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
