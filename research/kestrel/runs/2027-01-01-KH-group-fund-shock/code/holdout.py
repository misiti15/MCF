# Educational only — not financial advice
"""KH-15 holdout scorer (PREREG section 10, FROZEN.md).  ONE script for every frozen cell of lanes A, B and C.

  --block dev      DEV-score files, M0 = frozen/m0_devfit.json.  A reproduction check of the analysts' numbers, run
                   BEFORE the freeze.  Opens no locked file.  Output: holdout/devcheck/.
  --block holdout  locked/*_holdout files, M0 = frozen/m0_alldev.json.  Runs ONCE: refuses unless
                   frozen/freeze_sha256.json names this file's sha256, and refuses a second run (holdout/RUN_ONCE.json)
                   unless --bugfix "<declared reason>" is given (the reason is written to the log).  Output: holdout/.

Bar study: 2-year history bars (sessions to 2026-10-05) and Live session bars (from 2026-10-06).  Hit rates in
percentage points; lane C's one trade form in R after LR8 (engine "KH-04 bar-return event study with costs", the
builder's tf_* columns: no simulator here).  Not Live trades.  No order, no config, no network.
"""
from __future__ import annotations
import argparse, datetime as dt, hashlib, json, math, os, sys
import numpy as np, pandas as pd
from scipy import stats as sst

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, "/home/user/kwt")
import stage2_kh15 as S2  # noqa: E402
from mcf.analytics.robust import day_t  # noqa: E402

O = "/home/user/kh15-scratch"
KEPT = ["SEMI", "BIO", "GOLD", "ENER", "BANK", "HOME", "SOFT"]       # CHINA dropped (group floor); HOME kept (FROZEN 2)
GROW = dict(zip(KEPT, [12, 13, 14, 15, 16, 18, 19]))
TIER_SEAM = "2026-10-06"
PR16 = S2.PR16
TF = ["y_up", "y_dn", "m_ext_u", "m_ext_d", "shr2_u", "shr2_d", "shr6_u", "shr6_d", "c_ref", "atr_pct", "hs_x_bp", "etb", "one_r",
      "cost_lr8_R_ref", "cost_quote_R_ref", "tf_side", "tf_side_src", "tf_valid", "tf_stopped", "tf_gross_R", "tf_R_lr8",
      "tf_R_strict", "tf_R_quote", "up_atr", "dn_atr", "adv20"]
ROWS: list[dict] = []
PER: dict[str, pd.Series] = {}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------ statistics
def nw_t(x, L=5):
    x = np.asarray(x, float); n = len(x)
    if n <= L + 2:
        return float("nan")
    e = x - x.mean(); v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else float("nan")


def sstat(per: pd.Series, lane, part, cell, unit="pts", n=None, events=None, save=False, **kw) -> dict:
    """ONE value a session.  mean of session values; wo_best / wo_top2 = the mean without the 1 / 2 HIGHEST sessions
    (PREREG H2 reading); best_share = highest session / sum (n/a when the sum <= 0); wo_helper1 / 2 = the mean without
    the 1 / 2 sessions that help the SIGN of the mean most (equal to wo_best / wo_top2 when the mean is >= 0);
    day_t = mcf.analytics.robust.day_t; carry_t = Newey-West, 5 session lags, date order."""
    x = per.dropna().astype(float).sort_index(); k = len(x)
    r = dict(lane=lane, part=part, cell=cell, unit=unit, n=None if n is None else int(n),
             events=None if events is None else int(events), sessions=int(k))
    if k == 0:
        ROWS.append(r); return r
    hi = x.sort_values(ascending=False); tot = x.sum(); m = x.mean()
    sg = 1.0 if m >= 0 else -1.0
    hp = (x * sg).sort_values(ascending=False)
    r.update(avg=float(m), wo_best=float(hi.iloc[1:].mean()) if k > 1 else np.nan, wo_top2=float(hi.iloc[2:].mean()) if k > 2 else np.nan,
             best_day=str(hi.index[0]), best_share=float(hi.iloc[0] / tot) if tot > 0 else np.nan,
             wo_helper1=float(sg * hp.iloc[1:].mean()) if k > 1 else np.nan, wo_helper2=float(sg * hp.iloc[2:].mean()) if k > 2 else np.nan,
             day_t=float(day_t(x.tolist())), carry_t=nw_t(x.to_numpy()), sd=float(x.std(ddof=1)) if k > 1 else np.nan,
             pos_days=float((x > 0).mean()), median=float(x.median()))
    r.update(kw)
    ROWS.append(r)
    if save:
        PER[f"{lane}|{part}|{cell}"] = x
    return r


def tstat(df: pd.DataFrame, col: str, lane, part, cell, **kw) -> dict:
    """Per-trade R, house form: avg per trade; without the best session by total R; without the top 2; best-day
    share of total R; day t of the per-session means; carry t."""
    d = df[["session", col]].dropna()
    r = dict(lane=lane, part=part, cell=cell, unit="R per trade", n=int(len(d)), sessions=int(d.session.nunique()))
    if len(d):
        g = d.groupby("session")[col].agg(["size", "sum", "mean"]).sort_index()
        o = g.sort_values("sum", ascending=False); tot, n = g["sum"].sum(), g["size"].sum()
        wo = lambda k: float((tot - o["sum"].iloc[:k].sum()) / (n - o["size"].iloc[:k].sum())) if len(o) > k else np.nan  # noqa: E731
        r.update(avg=float(tot / n), wo_best=wo(1), wo_top2=wo(2), best_day=str(o.index[0]),
                 best_share=float(o["sum"].iloc[0] / tot) if tot > 0 else np.nan, day_t=float(day_t(g["mean"].tolist())),
                 carry_t=nw_t(g["mean"].to_numpy()), sd=float(g["mean"].std(ddof=1)) if len(g) > 1 else np.nan,
                 pos_days=float((g["mean"] > 0).mean()))
    r.update(kw); ROWS.append(r); return r


# ------------------------------------------------------------------------------------------------ loading
def load(block: str):
    if block == "dev":
        f = lambda n: f"{O}/{n}_dev.parquet"  # noqa: E731
        lo, hi, m0f = "2025-09-09", "2026-05-21", "m0_devfit.json"
    else:
        f = lambda n: f"{O}/locked/{n}_holdout.parquet"  # noqa: E731
        lo, hi, m0f = "2026-06-01", "2026-12-23", "m0_alldev.json"
    m0 = json.load(open(f"{RUN}/frozen/{m0f}"))
    assert m0["features"] == PR16
    ucols = ["session", "t", "event_id", "group", "src_group", "joint", "fund_z", "tag_kind", "rot_excl", "symbol", "y", "m0", "bin",
             "z1", "is_event", "n_ranked", "n_y1", "n_tagged", "block"] + PR16 + TF
    pcols = ["session", "t", "symbol", "group", "y", "m0", "bin", "pool_ok", "n_ranked", "n_y1", "block"] + PR16 + TF
    U = pd.read_parquet(f("units15"), columns=ucols)
    P = pd.read_parquet(f("pool15"), columns=pcols)
    sh = pd.read_parquet(f("shocks15")); cm = pd.read_parquet(f("ctrlmin15")); dc = pd.read_parquet(f("daycat15"))
    for d in (U, P, sh, cm, dc):
        assert d.session.min() >= lo and d.session.max() <= hi, (d.session.min(), d.session.max())
    assert set(U.block) == {block} and set(P.block) == {block}
    for d in (U, P):
        sc = S2.m0_score(d[PR16].to_numpy(float), m0["coef"], m0["intercept"])
        if block == "dev":
            print("dev check: M0 recomputed against the stored column, max abs difference %.2e" % float(np.nanmax(np.abs(sc - d.m0.to_numpy(float)))))
        else:
            assert d.m0.isna().all(), "holdout m0 column should be empty before the freeze"
        d["m0"] = sc
        d.drop(columns=[c for c in PR16 if c != "rng_30_pr"], inplace=True)
    return U, P, sh, cm, dc, m0


def matched(units: pd.DataFrame, P: pd.DataFrame) -> pd.DataFrame:
    """stage2_kh15.match_units (pool_ok, M0) -> one row per (unit, control) with the control's outcome columns."""
    key = ["session", "t", "event_id", "tag_kind", "group", "symbol"]
    assert not units.duplicated(key).any()
    _, pr = S2.match_units(units.reset_index(drop=True), P, ok_col="pool_ok", score="m0")
    pr = pr.merge(units[key + ["uid"]], on=key, validate="many_to_one")
    c = P[["session", "t", "symbol", "y", "m0"] + TF].rename(columns={"symbol": "ctl_symbol", "y": "ctl_y", "m0": "ctl_m0"})
    pr = pr[["uid", "session", "t", "ctl_rank", "ctl_symbol", "d_m0"]].merge(c, on=["session", "t", "ctl_symbol"], validate="many_to_one")
    return pr


def lift(units: pd.DataFrame, pairs: pd.DataFrame) -> pd.DataFrame:
    g = pairs.groupby("uid").agg(cy=("ctl_y", "mean"), nc=("ctl_y", "size"))
    u = units.merge(g, left_on="uid", right_index=True, how="inner")
    u["d"] = u.y.astype(float) - u.cy
    return u


def lrow(u, part, cell, col="d", save=False, **kw):
    hr, cr = u.y.astype(float).mean(), u.cy.mean()
    return sstat(100 * u.groupby("session")[col].mean(), "B", part, cell, n=len(u), events=u.event_id.nunique(), save=save,
                 tagged_hit_pct=100 * hr, control_hit_pct=100 * cr, ratio=hr / cr if cr > 0 else np.nan,
                 pooled_unit_mean=100 * u[col].mean(), **kw)


# ------------------------------------------------------------------------------------------------ lane B
def lane_b(part, L, pairs, Lx, n_p0_all):
    kept = L.group.isin(KEPT)
    P0 = L[(L.tag_kind == "fund_only") & kept]
    r0 = lrow(P0, part, "1 P0 = B1 matched lift (7 groups, fund-only) PRIMARY", save=True,
              units_without_control_pct=100 * (1 - len(P0) / n_p0_all) if n_p0_all else np.nan)
    per0 = 100 * P0.groupby("session").d.mean()
    lrow(P0[(P0.z1 < 1.0) & (P0.rng_30_pr < 0.5)], part, "3 B2 quiet members (z1 < 1 and rng_30 below the minute median)", save=True)
    pp = pairs[pairs.uid.isin(P0.uid)]
    first = pp[pp.ctl_rank == 1].set_index("uid").ctl_y.astype(float)
    oth = pp[pp.ctl_rank > 1].groupby("uid").ctl_y.mean()
    pb = pd.DataFrame({"y": first, "cy": oth}).dropna()
    pb["d"] = pb.y - pb.cy
    pb = pb.join(P0.set_index("uid")[["session", "event_id"]])
    lrow(pb, part, "4 PB1 matcher placebo (first control against its other controls)", save=True)
    per1 = 100 * pb.groupby("session").d.mean()
    rn = sstat((per0 - per1).dropna(), "B", part, "1-4 P0 net of PB1 (paired by session; the H1 / H3 size)", n=len(P0), save=True)
    R = L[(L.tag_kind == "rot") & (~L.rot_excl) & kept & L.src_group.isin(KEPT)]
    lrow(R, part, "5 PB2 rotated-map placebo (INFRA cell: floor missed, information only)")
    lrow(L[(L.tag_kind == "joint") & kept], part, "6 J1 joint SPY-jolt minutes")
    lrow(P0[P0.fund_z.abs() >= 4.0], part, "7 D1 dose, fund |z| >= 4")
    npos = 0
    for g in KEPT:
        r = lrow(P0[P0.group == g], part, f"{GROW[g]} G {g}")
        npos += int(r.get("avg", -1) > 0)
    best_g, loo = None, {}
    for g in KEPT:
        r = lrow(P0[P0.group != g], part, f"H7 arithmetic: P0 without {g}")
        loo[g] = r.get("avg", np.nan)
    gavg = {g: next(x["avg"] for x in ROWS if x["part"] == part and x["cell"] == f"{GROW[g]} G {g}" and "avg" in x) for g in KEPT
            if any(x["part"] == part and x["cell"] == f"{GROW[g]} G {g}" and "avg" in x for x in ROWS)}
    if gavg:
        best_g = max(gavg, key=gavg.get)
    bt = L[(L.tag_kind == "btc") & (~L.joint)]
    lrow(bt, part, "20 BT bitcoin apart (fund-only IBIT shocks; both blocks already read by KH-03)")
    # frozen post-hoc descriptive rows (no verdict weight)
    if len(Lx):
        lrow(Lx, part, "X11 POST-HOC: members of the 7 groups at fund-only event minutes, own fund quiet +-30 min")
        sstat((per0 - 100 * Lx.groupby("session").d.mean()).dropna(), "B", part, "X11 POST-HOC: P0 minus X11 (paired by session)", n=len(P0))
    b = P0.n_y1 / P0.n_ranked
    lrow(P0.assign(db=P0.y.astype(float) - b, cy=b), part, "X15 POST-HOC: tagged members minus the minute's base rate", col="db")
    lrow(P0.assign(db=P0.cy - b, y=P0.cy, cy=b), part, "X16 POST-HOC: matched controls minus the minute's base rate", col="db")
    return dict(p0=r0, net=rn, groups_positive=npos, best_group=best_g, p0_without_best_group=loo.get(best_g), group_avg=gavg)


# ------------------------------------------------------------------------------------------------ lane A
def events_a(sh, cm, U):
    c = cm[cm.n_members > 0].copy()
    c["hr"] = 100.0 * c.n_hits / c.n_members
    c["base"] = 100.0 * c.n_y1_ctl / c.n_ranked_ctl
    c["before"] = c.t_ctl < c.t
    g = c.groupby("event_id")
    ev = sh[sh.is_event].set_index("event_id").copy()
    ev["hr_t"] = 100.0 * ev.n_hits_t / ev.n_tagged
    ev["hr_ctl"] = g.hr.mean(); ev["base_ctl"] = g.base.mean(); ev["n_ctl"] = g.size()
    ev["ctl_members"] = g.n_members.sum(); ev["ctl_hits"] = g.n_hits.sum()
    ev["hr_ctl_before"] = c[c.before].groupby("event_id").hr.mean()
    ev["hr_ctl_after"] = c[~c.before].groupby("event_id").hr.mean()
    ev["d"] = ev.hr_t - ev.hr_ctl
    b = U.groupby("event_id").agg(n_ranked=("n_ranked", "first"), n_y1=("n_y1", "first"))
    ev = ev.join(b)
    ev["base_t"] = 100.0 * ev.n_y1 / ev.n_ranked
    ev["d_before"] = ev.hr_t - ev.hr_ctl_before; ev["d_after"] = ev.hr_t - ev.hr_ctl_after
    return ev.reset_index()


def arow(e, part, cell, col="d", save=False, **kw):
    e = e[e[col].notna()]
    if not len(e):
        return sstat(pd.Series(dtype=float), "A", part, cell)
    lv = e.groupby("session").agg(hr_t=("hr_t", "mean"), hr_ctl=("hr_ctl", "mean"), base_t=("base_t", "mean"), ev=("d", "size"),
                                  names=("n_tagged", "sum"), hits=("n_hits_t", "sum"))
    return sstat(e.groupby("session")[col].mean(), "A", part, cell, n=int(e.n_tagged.sum()), events=len(e), save=save,
                 tagged_hit_pct=float(lv.hr_t.mean()), control_hit_pct=float(lv.hr_ctl.mean()), base_pct=float(lv.base_t.mean()),
                 ratio=float(lv.hr_t.mean() / lv.hr_ctl.mean()), ratio_base=float(lv.hr_t.mean() / lv.base_t.mean()),
                 events_per_session=float(lv.ev.mean()), names_per_session=float(lv.names.mean()),
                 names_per_session_median=float(lv.names.median()), hits_per_session=float(lv.hits.mean()),
                 unit_hit_pct=float(100.0 * e.n_hits_t.sum() / e.n_tagged.sum()), events_zero_hits_pct=float(100 * (e.n_hits_t == 0).mean()), **kw)


def lane_a(part, ev):
    fo_all = ev[(ev.tag_kind == "fund_only") & ev.group.isin(KEPT)]
    fo = fo_all[fo_all.n_ctl.fillna(0) > 0]
    r = arow(fo, part, "2 A1 fund-only tag minute against random same-session minutes (VERDICT CELL)", save=True,
             events_dropped_no_control=int(len(fo_all) - len(fo)))
    for k, (a, z) in {"09:50-11:21": (20, 111), "11:22-12:53": (112, 203), "12:54-14:24": (204, 294)}.items():
        arow(fo[(fo.t >= a) & (fo.t <= z)], part, f"A1 clock third {k} (description)")
    for g in KEPT:
        arow(fo[fo.group == g], part, f"A1 group {g} (description)")
    for g in KEPT:
        arow(fo[fo.group != g], part, f"A1 pooled without {g} (arithmetic)" + (" = labelled sensitivity for the HOME ruling" if g == "HOME" else ""))
    arow(ev[(ev.tag_kind == "joint") & ev.group.isin(KEPT) & (ev.n_ctl.fillna(0) > 0)], part, "A1 levels, joint SPY-jolt minutes (beside row 6)")
    arow(ev[(ev.tag_kind == "btc") & (~ev.joint) & (ev.n_ctl.fillna(0) > 0)], part, "A1 levels, bitcoin fund-only IBIT (beside row 20)")
    arow(fo, part, "A1 SENSITIVITY (post-hoc, not the verdict): control minutes BEFORE the shock only", col="d_before")
    arow(fo, part, "A1 SENSITIVITY (post-hoc, not the verdict): control minutes AFTER the shock only", col="d_after")
    return r


# ------------------------------------------------------------------------------------------------ lane C
def lane_c(part, u, c, dc, cm):
    sess = sorted(dc.session.unique())
    dc = dc.copy(); dc["row"] = np.arange(len(dc)); dc["is_member"] = dc.group.isin(KEPT)
    den = dc.groupby("session").size()
    j = dc.merge(u[["session", "symbol", "t", "event_id"]], on=["session", "symbol"])
    j["before"] = (j.t >= j.m_dec - 90) & (j.t <= j.m_dec)
    j["inside"] = (j.t > j.m_dec) & (j.t < j.m_ext)
    cnt = lambda m: j[m].groupby("session").row.nunique().reindex(sess).fillna(0)  # noqa: E731
    for k, cc in (("(i) members of the 7 groups (ceiling)", dc.groupby("session").is_member.sum().reindex(sess).fillna(0)),
                  ("level: any tag that session", cnt(np.ones(len(j), bool))),
                  ("(ii) tagged before the move (m_dec - 90 <= t <= m_dec)", cnt(j.before)),
                  ("(iii) tagged inside the move (m_dec < t < m_ext)", cnt(j.inside))):
        sstat(cc / den * 100, "C", part, "8 C1 " + k, unit="% of the day's 50", n=int(cc.sum()), rows_per_session=float(cc.mean()))
    cmk = cm[(cm.tag_kind == "fund_only") & cm.is_event & cm.group.isin(KEPT)]
    ev_ok = set(cmk.event_id)
    ja = j[j.event_id.isin(ev_ok)]
    act = ja[ja.before].groupby("session").size().reindex(sess).fillna(0)
    jc = ja[["session", "row", "event_id", "m_dec", "m_ext"]].merge(cmk[["event_id", "t_ctl"]], on="event_id")
    jc["w"] = 1.0 / jc.event_id.map(cmk.groupby("event_id").size())
    jc["before"] = (jc.t_ctl >= jc.m_dec - 90) & (jc.t_ctl <= jc.m_dec)
    ex = (jc.w * jc.before).groupby(jc.session).sum().reindex(sess).fillna(0)
    sstat((act - ex) / 50 * 100, "C", part, "8 C1 (ii) actual minus expected at the lane-A control minutes (tag instances / 50)",
          unit="pts of the day's 50", n=int(act.sum()), actual_per_session=float(act.mean()), expected_per_session=float(ex.mean()),
          ratio=float(act.sum() / ex.sum()) if ex.sum() > 0 else np.nan, events=u.event_id.nunique())
    e = u.groupby(["session", "event_id"]).agg(hits=("y", "sum"), n=("y", "size"), n_y1=("n_y1", "first"), n_ranked=("n_ranked", "first"))
    e["share"] = e.hits / e.n_y1 * 100; e["width"] = e.n / e.n_ranked * 100
    ps = e.groupby("session")[["share", "width"]].mean()
    sstat(ps.share, "C", part, "8 C1 (iv) share of the ~50 next-90-minute movers at a shock minute that are tagged members", unit="%",
          n=int(e.hits.sum()), events=len(e), tagged_share_of_ranked=float(ps.width.mean()), hits_per_event=float(e.hits.mean()),
          events_zero_hits_pct=float(100 * (e.hits == 0).mean()))
    sstat(ps.share - ps.width, "C", part, "8 C1 (iv) minus the tagged share of ranked names", n=int(e.hits.sum()), events=len(e))
    w = u.groupby("session").agg(ev=("event_id", "nunique"), rows=("y", "size"), names=("symbol", "nunique"), hits=("y", "sum"))
    ROWS.append(dict(lane="C", part=part, cell="8 C1 list width a session (levels)", unit="count", sessions=len(w), events=int(w.ev.sum()),
                     n=int(w.rows.sum()), events_per_session=float(w.ev.mean()), rows_per_session=float(w.rows.mean()),
                     names_per_session=float(w.names.mean()), hits_per_session=float(w.hits.mean()),
                     rows_per_hit=float(w.rows.sum() / max(w.hits.sum(), 1))))

    # C2 lead time
    def hits_long(d):
        a = []
        for s in ("u", "d"):
            h = d[d["y_up" if s == "u" else "y_dn"]]
            a.append(pd.DataFrame({"session": h.session, "lead": h[f"m_ext_{s}"] - (h.t + 1), "shr2": h[f"shr2_{s}"],
                                   "shr6": h[f"shr6_{s}"], "move_atr": h["up_atr" if s == "u" else "dn_atr"]}))
        return pd.concat(a, ignore_index=True)
    hu, hc = hits_long(u), hits_long(c)
    for k, unit in (("lead", "minutes from t+1 to the extreme"), ("shr2", "share of the move made at the open of t+2"),
                    ("shr6", "share made at the open of t+6"), ("move_atr", "move in ATR")):
        for nm, h in (("tagged hit sides", hu), ("matched-control hit sides", hc)):
            sstat(h.groupby("session")[k].mean(), "C", part, f"9 C2 {k}: {nm}", unit=unit, n=len(h), pooled_median=float(h[k].median()))
        sstat((hu.groupby("session")[k].mean() - hc.groupby("session")[k].mean()).dropna(), "C", part,
              f"9 C2 {k}: tagged minus control hit sides", unit=unit, n=len(hu))

    # C3 tradability (hs_x proxy only)
    def trad(d, cell):
        gate = (2 * d.hs_x_bp <= 30) & (2 * d.hs_x_bp * d.c_ref / 1e4 <= 0.25 * d.one_r)
        ROWS.append(dict(lane="C", part=part, cell=cell, unit="levels (proxy only)", n=len(d), sessions=d.session.nunique(),
                         lr8_le_015R_pct=float((d.cost_lr8_R_ref <= 0.15).mean() * 100), quote_le_015R_pct=float((d.cost_quote_R_ref <= 0.15).mean() * 100),
                         median_lr8_R=float(d.cost_lr8_R_ref.median()), median_quote_R=float(d.cost_quote_R_ref.median()),
                         median_price=float(d.c_ref.median()), median_atr_pct=float(d.atr_pct.median()), median_hs_bp=float(d.hs_x_bp.median()),
                         spread_gate_pass_pct=float(gate.mean() * 100), etb_pct=float(d.etb.mean() * 100), median_adv20_musd=float(d.adv20.median() / 1e6)))
    trad(u, "10 C3 tagged names"); trad(u[u.y], "10 C3 tagged hits"); trad(c, "10 C3 matched controls (beside)"); trad(c[c.ctl_y], "10 C3 matched-control hits (beside)")

    # C4 the one trade form, registered strict side reading
    us, cs = u[u.tf_side_src == "c_t30"], c[c.tf_side_src == "c_t30"]

    def c4(label, rcol="tf_R_lr8", short_etb=True, sides=((1, "long"), (-1, "short"))):
        for side, nm in sides:
            a = us[us.tf_valid & (us.tf_side == side)]; b = cs[cs.tf_valid & (cs.tf_side == side)]
            if side == -1 and short_etb:
                a, b = a[a.etb], b[b.etb]
            a = a.assign(ctl=a.uid.map(b.groupby("uid")[rcol].mean()))
            m = a.dropna(subset=["ctl"]).assign(d=lambda x: x[rcol] - x.ctl)
            tstat(a, rcol, "C", part, f"11 C4 {label} {nm}: tagged", stopped_pct=float(a.tf_stopped.mean() * 100) if len(a) else np.nan,
                  gross_R=float(a.tf_gross_R.mean()) if len(a) else np.nan)
            tstat(b, rcol, "C", part, f"11 C4 {label} {nm}: matched controls, same side", gross_R=float(b.tf_gross_R.mean()) if len(b) else np.nan)
            sstat(m.groupby("session").d.mean(), "C", part, f"11 C4 {label} {nm}: tagged minus matched controls", unit="R", n=len(m))
    c4("after LR8"); c4("after LR8-strict", "tf_R_strict"); c4("at the quote (LR8 + 2 x hs_x)", "tf_R_quote")
    c4("after LR8, all shorts beside (no etb cut)", short_etb=False, sides=((-1, "short"),))
    a = us[us.tf_valid & ((us.tf_side == 1) | ((us.tf_side == -1) & us.etb))]
    for rcol, nm in (("tf_gross_R", "gross"), ("tf_R_lr8", "after LR8"), ("tf_R_strict", "after LR8-strict"), ("tf_R_quote", "at the quote")):
        tstat(a, rcol, "C", part, f"11 C4 long + borrowable short pooled, {nm}: tagged")


# ------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--block", required=True, choices=["dev", "holdout"])
    ap.add_argument("--bugfix", default="")
    a = ap.parse_args()
    out = f"{RUN}/holdout" + ("/devcheck" if a.block == "dev" else "")
    os.makedirs(out, exist_ok=True)
    if a.block == "holdout":
        fz = json.load(open(f"{RUN}/frozen/freeze_sha256.json"))
        assert fz["code/holdout.py"] == sha(os.path.abspath(__file__)), "holdout.py differs from the frozen hash"
        assert fz["frozen/m0_alldev.json"] == sha(f"{RUN}/frozen/m0_alldev.json")
        assert os.path.exists(f"{RUN}/FROZEN.md")
        marker = f"{out}/RUN_ONCE.json"
        runs = json.load(open(marker)) if os.path.exists(marker) else []
        if runs and not a.bugfix:
            sys.exit("holdout already run once; a re-run needs --bugfix '<declared reason>'")
        runs.append({"started_utc": dt.datetime.utcnow().isoformat(), "bugfix": a.bugfix, "holdout_py_sha256": fz["code/holdout.py"]})
        json.dump(runs, open(marker, "w"), indent=1)
    U, P, sh, cm, dc, m0 = load(a.block)
    U = U[U.is_event].reset_index(drop=True)
    U["uid"] = np.arange(len(U))
    n_good = dc.session.nunique()
    print(f"block {a.block}: good sessions (day list) {n_good}, event units {len(U)}, pool rows {len(P)}, shocks {len(sh)}")
    pairs = matched(U, P)
    L = lift(U, pairs)
    n_p0_all = int(((U.tag_kind == "fund_only") & U.group.isin(KEPT)).sum())
    # X11 units: members of the 7 groups at fund-only event minutes, own group not an event group there, own fund without a
    # shock within 30 minutes either side (block's shocks file); matched by the same call.
    p0u = U[(U.tag_kind == "fund_only") & U.group.isin(KEPT)]
    evmin = p0u[["session", "t", "group"]].drop_duplicates().groupby(["session", "t"]).group.apply(set)
    shd = {k: v.to_numpy() for k, v in sh.groupby(["session", "group"]).t}
    cand = P[P.group.isin(KEPT)].merge(evmin.rename("evg").reset_index(), on=["session", "t"])
    keep = np.zeros(len(cand), bool)
    for i, (s, t, g, eg) in enumerate(zip(cand.session, cand.t, cand.group, cand.evg)):
        if g in eg:
            continue
        m = shd.get((s, g))
        keep[i] = m is None or not bool((np.abs(m - t) <= 30).any())
    X = cand[keep].drop(columns="evg").reset_index(drop=True)
    X["event_id"] = X.session + "_" + X.t.astype(str); X["tag_kind"] = "x11"; X["uid"] = np.arange(len(X))
    Lx = lift(X, matched(X, P))
    ev = events_a(sh, cm, U)
    uc = U[(U.tag_kind == "fund_only") & U.group.isin(KEPT)]
    cc = pairs[pairs.uid.isin(uc.uid)]

    def parts():
        yield "ALL", (lambda d: d)
        if a.block == "holdout":
            yield "TIER 2-year history bars (to 2026-10-05)", (lambda d: d[d.session < TIER_SEAM])
            yield "TIER Live session bars (from 2026-10-06)", (lambda d: d[d.session >= TIER_SEAM])
    summ = {}
    for part, f in parts():
        nall = int(f(U[(U.tag_kind == "fund_only") & U.group.isin(KEPT)]).shape[0])
        b = lane_b(part, f(L), f(pairs), f(Lx), nall)
        ra = lane_a(part, f(ev))
        lane_c(part, f(uc), f(cc), f(dc), f(cm))
        summ[part] = dict(b=b, a1=ra)

    # ---------------- bars, power, conditions
    s = summ["ALL"]; p0, net, a1 = s["b"]["p0"], s["b"]["net"], s["a1"]
    row = lambda cell: next(r for r in ROWS if r["part"] == "ALL" and r["cell"].startswith(cell))  # noqa: E731
    b2 = row("3 B2")
    k = p0["sessions"]
    bar = float(sst.t.ppf(1 - 0.05 / 3, k - 1)); lead = float(sst.t.ppf(0.95, k - 1)); surprise = float(sst.t.ppf(1 - 0.025 / 20, k - 1))
    bar_a1 = float(sst.t.ppf(1 - 0.05 / 3, a1["sessions"] - 1))
    H = {"H1": bool(net["avg"] >= 1.0 and p0["ratio"] >= 1.20 and p0["day_t"] >= bar and p0["carry_t"] >= bar),
         "H2": bool(p0["wo_best"] > 0 and p0["wo_top2"] > 0 and (p0["best_share"] < 0.5)),
         "H4": "INFRA (PB2 floor missed: no verdict)",
         "H5": bool(a1["avg"] > 0 and a1["day_t"] >= bar_a1 and a1["carry_t"] >= bar_a1),
         "H6_this_block": bool(b2["avg"] > 0),
         "H7": bool(s["b"]["groups_positive"] >= 5 and (s["b"]["p0_without_best_group"] or -1) > 0)}
    res = dict(note="Educational only - not financial advice. KH-15 bar study (2-year history bars / Live session bars); not Live trades.",
               block=a.block, bugfix=a.bugfix, good_sessions=int(n_good), m0=m0.get("fit_window"),
               verdict_bar=bar, verdict_bar_a1=bar_a1, lead_bar=lead, surprise_bar=surprise,
               mde_pts=float((bar + 0.84) * p0["sd"] / math.sqrt(k)), sd_p0=p0["sd"], conditions=H,
               groups_positive=s["b"]["groups_positive"], best_group=s["b"]["best_group"],
               p0_without_best_group=s["b"]["p0_without_best_group"], group_avg=s["b"]["group_avg"],
               p0={x: p0.get(x) for x in ("n", "events", "sessions", "avg", "wo_best", "wo_top2", "best_day", "best_share", "wo_helper1", "wo_helper2",
                                           "day_t", "carry_t", "tagged_hit_pct", "control_hit_pct", "ratio", "units_without_control_pct")},
               p0_net_of_pb1={x: net.get(x) for x in ("avg", "wo_best", "wo_top2", "day_t", "carry_t")},
               a1={x: a1.get(x) for x in ("n", "events", "sessions", "avg", "wo_best", "wo_top2", "best_day", "best_share", "day_t", "carry_t",
                                           "tagged_hit_pct", "control_hit_pct", "base_pct", "events_dropped_no_control")},
               rows=len(ROWS))
    T = pd.DataFrame(ROWS)
    for ln in "ABC":
        T[T.lane == ln].dropna(axis=1, how="all").to_csv(f"{out}/rows_{ln}.csv", index=False)
    pd.DataFrame(PER).to_csv(f"{out}/per_session.csv")
    json.dump(res, open(f"{out}/results.json", "w"), indent=1, default=str)
    pd.set_option("display.width", 320); pd.set_option("display.max_colwidth", 100); pd.set_option("display.max_rows", 2000)
    print(json.dumps(res, indent=1, default=str))
    cols = ["part", "cell", "n", "events", "sessions", "avg", "wo_best", "wo_top2", "best_share", "wo_helper1", "wo_helper2", "day_t", "carry_t",
            "tagged_hit_pct", "control_hit_pct", "ratio"]
    T["part"] = T.part.str.slice(0, 9)
    for ln in "BAC":
        print(f"\n===== lane {ln} =====")
        print(T[T.lane == ln][[c for c in cols if c in T.columns]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
