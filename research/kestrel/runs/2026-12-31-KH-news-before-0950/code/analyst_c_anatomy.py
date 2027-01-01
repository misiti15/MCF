# Educational only — not financial advice
"""KH-10 analyst C — lane C (anatomy and usability) on DEV, plus an independent rebuild of the DEV A1.

Opens ONLY universe10_dev.parquet (DEV, 16 sessions). Never opens anything under locked/, the purge file, the
pre-live fit or news_all. Bar study on Live session bars with live-ingested news stamps: no trade, no R.
Target = y (KH-04's label, PREREG Amendment 1); y1530 printed as a side check for C1 only.

B1 form (PREREG section 6): unit = a flagged name-session; control pool = same-session eligible names with
hl_any = 0 in the same or20 quintile x gap tercile x rvol20 tercile; the 5 nearest by |s9 difference| (ties A-Z);
fewer than 5 -> all; none -> unit dropped and counted. Per-session value = P(y | units) - mean over units of
P(y | the unit's controls), in points.

Usage: python analyst_c_anatomy.py --data /home/user/kh10-scratch --out <run>/analyst_c
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

RUN = Path(__file__).resolve().parents[1]
KINDS = ["EARN", "MNA", "OFFER", "FDA", "LEGAL", "ANALYST", "DEAL", "OTHER"]
NW_LAGS = 3            # PREREG section 7: carry t = Newey-West, 3 session lags
N_CONFIG = {"registered": 0, "posthoc": 0}


# ------------------------------------------------------------------ statistics
def day_t(x):  # same formula as mcf/analytics/robust.py day_t
    x = np.asarray(x, float); n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x, L=NW_LAGS):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; n = len(x)
    if n <= 2:
        return 0.0
    e = x - x.mean(); v = (e @ e) / n
    for l in range(1, min(L, n - 1) + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def stats(v: pd.Series, n=None) -> dict:
    v = v.dropna().astype(float).sort_index()
    out = dict(n=None if n is None else int(n), sessions=int(len(v)), avg=float(v.mean()) if len(v) else np.nan)
    if len(v) < 3:
        return out
    s = v.sort_values(ascending=False); tot = v.sum()
    out.update(wo_best=float(s.iloc[1:].mean()), wo_top2=float(s.iloc[2:].mean()), best_day=str(s.index[0]),
               best_share=float(s.iloc[0] / tot) if tot > 0 else np.nan, day_t=day_t(v.values),
               carry_t=nw_t(v.values), pos_days=int((v > 0).sum()), sd=float(v.std(ddof=1)),
               worst=float(v.min()))
    return out


# ------------------------------------------------------------------ matcher
def match_pairs(u: pd.DataFrame, unit: np.ndarray, pool_mask: np.ndarray) -> pd.DataFrame:
    """Pair table (i = unit row position, ctrl_rank 1..5, j = control row position)."""
    n = len(u)
    s9 = u.s9.to_numpy(float)
    sym = u.symbol.to_numpy().astype(str)
    cell = (u.gidx.to_numpy().astype(np.int64) * 1000 + u.or20_q5.to_numpy().astype(np.int64) * 100
            + u.gap_t3.to_numpy().astype(np.int64) * 10 + u.rvol_t3.to_numpy().astype(np.int64))
    rows = []
    for _, ix in pd.Series(np.arange(n)).groupby(cell).indices.items():
        ev = ix[unit[ix]]
        pool = ix[pool_mask[ix]]
        if not len(ev) or not len(pool):
            continue
        pool = pool[np.argsort(sym[pool], kind="stable")]          # A-Z, stable sort breaks ties A-Z
        D = np.abs(s9[ev][:, None] - s9[pool][None, :])
        order = np.argsort(D, axis=1, kind="stable")[:, :5]
        a, b = np.nonzero(np.isfinite(np.take_along_axis(D, order, axis=1)))
        rows.append(pd.DataFrame({"i": ev[a], "ctrl_rank": b + 1, "j": pool[order[a, b]]}))
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(columns=["i", "ctrl_rank", "j"])


def b1_form(u: pd.DataFrame, unit: np.ndarray, ycol: str = "y", pairs: pd.DataFrame | None = None):
    """Returns (per-session diff in points, per-session unit rate, per-session control rate, n units matched,
    n units dropped, pairs). Controls always come from hl_any = 0 names."""
    unit = np.asarray(unit, bool)
    if pairs is None:
        pairs = match_pairs(u, unit, ~u.hl_any.to_numpy(bool))
    y = u[ycol].to_numpy(float)
    ses = u.session.to_numpy()
    cm = pairs.assign(yc=y[pairs.j.to_numpy()]).groupby("i").yc.mean()
    d = pd.DataFrame({"session": ses[cm.index.to_numpy()], "yu": y[cm.index.to_numpy()], "yc": cm.to_numpy()})
    g = d.groupby("session").agg(yu=("yu", "mean"), yc=("yc", "mean"))
    return (100 * (g.yu - g.yc), 100 * g.yu, 100 * g.yc, int(len(cm)), int(unit.sum() - len(cm)), pairs)


def pb1_form(u: pd.DataFrame, pairs: pd.DataFrame, ycol: str = "y"):
    """Control-against-control: each unit's first control against its other controls."""
    y = u[ycol].to_numpy(float)
    ses = u.session.to_numpy()
    p = pairs.assign(yc=y[pairs.j.to_numpy()])
    first = p[p.ctrl_rank == 1].set_index("i").yc
    rest = p[p.ctrl_rank > 1].groupby("i").yc.mean()
    k = first.index.intersection(rest.index)
    d = pd.DataFrame({"session": ses[k.to_numpy()], "a": first.loc[k].to_numpy(), "b": rest.loc[k].to_numpy()})
    g = d.groupby("session").agg(a=("a", "mean"), b=("b", "mean"))
    return 100 * (g.a - g.b), int(len(k))


def row(name, role, u, unit, ycol="y", extra=None):
    v, yu, yc, n, dropped, pairs = b1_form(u, unit, ycol)
    r = dict(cell=name, role=role, block="DEV", target=ycol, **stats(v, n), unit_rate=float(yu.mean()),
             ctrl_rate=float(yc.mean()), ratio=float(yu.mean() / yc.mean()) if yc.mean() > 0 else np.nan,
             dropped=dropped, units_per_session=n / max(1, v.notna().sum()))
    if extra:
        r.update(extra)
    return r, v, pairs


# ------------------------------------------------------------------ A1 rebuild (independent)
def recall_at(u, score, k=50):
    """Per-session recall@k (%), ties A-Z."""
    d = u[["session", "symbol", "y"]].copy(); d["sc"] = np.asarray(score, float)
    d = d.sort_values(["session", "sc", "symbol"], ascending=[True, False, True])
    d["rk"] = d.groupby("session").cumcount() + 1
    return 100 * d[d.rk <= k].groupby("session").y.sum() / d.groupby("session").y.sum(), d


def a1_loso(u):
    ses = sorted(u.session.unique())
    S1 = np.full(len(u), np.nan)
    ratios = {}
    X = np.column_stack([u.s9.to_numpy(float), u.hl_any.to_numpy(float)])
    y = u.y.to_numpy(int)
    sarr = u.session.to_numpy()
    for s in ses:
        tr = sarr != s
        m = LogisticRegression(C=1.0, max_iter=5000, tol=1e-8).fit(X[tr], y[tr])
        b, c = m.coef_[0]
        ratios[s] = (float(b), float(c))
        S1[~tr] = b * X[~tr, 0] + c * X[~tr, 1]
    mall = LogisticRegression(C=1.0, max_iter=5000, tol=1e-8).fit(X, y)
    return S1, ratios, (float(mall.coef_[0][0]), float(mall.coef_[0][1]), float(mall.intercept_[0]))


def fmt(x, d=2):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    return f"{x:+.{d}f}" if d else f"{x:,.0f}"


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/home/user/kh10-scratch")
    ap.add_argument("--out", default=str(RUN / "analyst_c"))
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    u = pd.read_parquet(Path(a.data) / "universe10_dev.parquet")      # DEV only
    assert set(u.block10) == {"dev"} and u.session.min() >= "2026-10-20" and u.session.max() <= "2026-11-10"
    assert u.session.nunique() == 16 and len(u) == 18607
    u = u.sort_values(["session", "symbol"]).reset_index(drop=True)
    L = []
    P = lambda *x: (print(*x), L.append(" ".join(str(i) for i in x)))
    hl = u.hl_any.to_numpy(bool)
    P(f"DEV rows {len(u):,}, sessions {u.session.nunique()}, movers y {int(u.y.sum())}, base rate {100 * u.y.mean():.2f}%")

    # ---------------- MDE line first (shuffle sd and real sd of C1), before any cell mean is read
    c1_unit = u.hl_other.to_numpy(bool)
    v_c1, _, _, _, _, _ = b1_form(u, c1_unit)
    rng = np.random.default_rng(1010)
    sh_sd, sh_mean = [], []
    cols = ["hl_any", "hl_other"]
    for seed in range(20):
        w = u.copy()
        perm = np.concatenate([ix[rng.permutation(len(ix))] for ix in
                               pd.Series(np.arange(len(u))).groupby(u.session.to_numpy()).indices.values()])
        base = np.concatenate(list(pd.Series(np.arange(len(u))).groupby(u.session.to_numpy()).indices.values()))
        for c in cols:
            x = w[c].to_numpy().copy(); x[base] = u[c].to_numpy()[perm]; w[c] = x
        vs = b1_form(w, w.hl_other.to_numpy(bool))[0]
        sh_sd.append(vs.std(ddof=1)); sh_mean.append(vs.mean())
    sd_real, sd_sh = float(v_c1.std(ddof=1)), float(np.mean(sh_sd))
    mde = {}
    for lab, sd in (("real", sd_real), ("shuffle", sd_sh)):
        mde[lab] = dict(sd=sd,
                        dev16_t240=(2.40 + 0.86) * sd / 4, dev16_t171=(1.71 + 0.86) * sd / 4,
                        hold24_t240=(2.40 + 0.86) * sd / math.sqrt(24), hold24_t171=(1.71 + 0.86) * sd / math.sqrt(24))
    mde["shuffle_mean_of_means"] = float(np.mean(sh_mean)); mde["shuffle_sd_of_means"] = float(np.std(sh_mean, ddof=1))
    P("MDE line (C1, per-session matched difference, points):")
    for lab in ("real", "shuffle"):
        m = mde[lab]
        P(f"  sd {lab} {m['sd']:.2f}: MDE 80% power  16 DEV: {m['dev16_t240']:.2f} (t 2.40) / {m['dev16_t171']:.2f} (t 1.71);"
          f"  24 HOLDOUT: {m['hold24_t240']:.2f} (t 2.40) / {m['hold24_t171']:.2f} (t 1.71)")
    P(f"  shuffled flag, 20 seeds: mean of C1 {mde['shuffle_mean_of_means']:+.3f}, sd of the 20 means {mde['shuffle_sd_of_means']:.3f}")

    rows, per = [], {}

    def add(name, role, unit, ycol="y", kind="registered", extra=None):
        r, v, pairs = row(name, role, u, unit, ycol, extra)
        r["count_as"] = kind
        if kind in N_CONFIG:
            N_CONFIG[kind] += 1
        rows.append(r); per[name] = v
        return r, v, pairs

    # ---------------- rebuilds of lane B's cells (needed for the net-of-placebo reading; not lane C configs)
    rB1, vB1, pB1 = add("B1 (rebuild) hl_any", "rebuild", hl, kind="rebuild")
    vPB1, nPB1 = pb1_form(u, pB1)
    rows.append(dict(cell="PB1 (rebuild) control vs control, hl_any units", role="placebo rebuild", block="DEV", target="y",
                     **stats(vPB1, nPB1), count_as="rebuild")); per["PB1"] = vPB1
    pb1 = float(vPB1.mean())

    # ---------------- C1 gated
    rC1, vC1, pC1 = add("C1 hl_other", "GATED", c1_unit)
    net = vC1 - vPB1
    rows.append(dict(cell="C1 net of PB1 (per-session C1 - PB1)", role="GATED (net)", block="DEV", target="y",
                     **stats(net, rC1["n"]), count_as="derived")); per["C1_net"] = net
    rside, _, _ = add("C1 side check, y1530", "side check", c1_unit, ycol="y1530", kind="side")

    # ---------------- DC1 by time
    for c in ("hl_on", "hl_pm", "hl_open"):
        add(f"DC1 {c}", "descriptive", u[c].to_numpy(bool))
    # ---------------- DC2 by count
    ni = u.n_items.to_numpy()
    add("DC2 exactly 1 item", "descriptive", ni == 1)
    add("DC2 exactly 2 items", "descriptive", ni == 2)
    add("DC2 3+ items", "descriptive", ni >= 3)
    # ---------------- DC3 results
    add("DC3 hl_res", "descriptive", u.hl_res.to_numpy(bool))
    # ---------------- DC4 fresh and complement (sessions from 2026-10-27)
    fd = u.fresh_defined.to_numpy(bool)
    uf = u[fd].reset_index(drop=True)
    for nm, unit in (("DC4 hl_fresh", uf.hl_fresh.to_numpy(bool)),
                     ("DC4 hl_any, not fresh", uf.hl_any.to_numpy(bool) & ~uf.hl_fresh.to_numpy(bool))):
        r, v, _ = row(nm, "descriptive", uf, unit)
        r["count_as"] = "registered"; N_CONFIG["registered"] += 1
        rows.append(r); per[nm] = v
    # ---------------- DC5 by kind of the first item
    for k in KINDS:
        add(f"DC5 first item {k}", "descriptive", hl & (u.hl_kind.to_numpy() == k))

    # ---------------- post-hoc (exploratory, counted, cannot be finalists)
    vPB1o, nPB1o = pb1_form(u, pC1)
    rows.append(dict(cell="X1 post-hoc: PB1 on C1's own units (hl_other)", role="exploratory, post-hoc", block="DEV",
                     target="y", **stats(vPB1o, nPB1o), count_as="posthoc")); N_CONFIG["posthoc"] += 1; per["X1"] = vPB1o
    add("X2 post-hoc: hl_other and hl_strict (09:30 batch-only names out)", "exploratory, post-hoc",
        c1_unit & u.hl_strict.to_numpy(bool), kind="posthoc")
    add("X3 post-hoc: hl_other and first item not EARN kind", "exploratory, post-hoc",
        c1_unit & (u.hl_kind.to_numpy() != "EARN"), kind="posthoc")
    add("X4 post-hoc: hl_other, only item(s) in the 09:30 batch", "exploratory, post-hoc",
        c1_unit & ~u.hl_strict.to_numpy(bool), kind="posthoc")

    uc = u[u.common.to_numpy(bool)].reset_index(drop=True)          # X5: units and controls both common stocks
    r, v, _ = row("X5 post-hoc: hl_other, common stocks only (units and controls)", "exploratory, post-hoc", uc,
                  uc.hl_other.to_numpy(bool))
    r["count_as"] = "posthoc"; N_CONFIG["posthoc"] += 1; rows.append(r); per["X5"] = v

    T = pd.DataFrame(rows)
    T.to_csv(out / "dev_cells.csv", index=False)
    pd.DataFrame(per).to_csv(out / "dev_per_session.csv")
    P("\n== B1-form cells on DEV (points of P(mover); unit rate vs matched-control rate) ==")
    P("cell | n | ses | avg | w/o best | w/o top2 | best share | day t | carry t | unit% | ctrl% | ratio | dropped | best day")
    for r in rows:
        P(f"{r['cell']} | {r.get('n')} | {r.get('sessions')} | {fmt(r.get('avg'))} | {fmt(r.get('wo_best'))} | {fmt(r.get('wo_top2'))} | "
          f"{fmt(100 * r['best_share'], 0) if r.get('best_share') is not None and np.isfinite(r.get('best_share', np.nan)) else '—'}% | "
          f"{fmt(r.get('day_t'))} | {fmt(r.get('carry_t'))} | {fmt(r.get('unit_rate'))} | {fmt(r.get('ctrl_rate'))} | "
          f"{fmt(r.get('ratio'))} | {r.get('dropped', '')} | {r.get('best_day', '')} [{r['count_as']}]")

    # ---------------- matching fairness for C1 (description; no outcome)
    ii, jj = pC1.i.to_numpy(), pC1.j.to_numpy()
    fair = {}
    for c in ("s9", "gap_pr", "or20_pr", "rvol20_pr", "ladv_pr", "atr_pct_pr", "prev_close"):
        x = u[c].to_numpy(float)
        cm = pd.Series(x[jj]).groupby(ii).mean()
        fair[c] = dict(units=float(np.mean(x[cm.index.to_numpy()])) if c != "prev_close" else float(np.median(x[cm.index.to_numpy()])),
                       controls=float(cm.mean()) if c != "prev_close" else float(cm.median()))
    ncs = pC1.groupby("i").size()
    fair["controls_per_unit"] = dict(mean=float(ncs.mean()), share_under_5=float((ncs < 5).mean()))
    fair["distinct_controls"] = int(pC1.j.nunique()); fair["pairs"] = int(len(pC1))
    fair["common_share"] = dict(units=float(u.common.to_numpy()[ncs.index.to_numpy()].mean()),
                                controls=float(u.common.to_numpy()[jj].mean()))
    P("\n== C1 matching fairness (units vs their controls; no outcome) ==")
    P(json.dumps(fair, indent=1))

    # ---------------- U1 width
    g = u.groupby("session")
    U1 = pd.DataFrame({"n_E": g.size(), "hl_any": g.hl_any.sum(), "hl_res": g.hl_res.sum(), "hl_other": g.hl_other.sum(),
                       "hl_strict": g.hl_strict.sum(), "movers": g.y.sum(),
                       "movers_hl_any": g.apply(lambda d: int((d.y & d.hl_any).sum()), include_groups=False),
                       "movers_hl_res": g.apply(lambda d: int((d.y & d.hl_res).sum()), include_groups=False),
                       "movers_hl_other": g.apply(lambda d: int((d.y & d.hl_other).sum()), include_groups=False)})
    U1["share_any"] = 100 * U1.hl_any / U1.n_E
    U1["share_res_of_flag"] = 100 * U1.hl_res / U1.hl_any
    U1.to_csv(out / "U1_width_by_session.csv")
    N_CONFIG["registered"] += 1
    P("\n== U1 width, DEV ==")
    P(f"headline names a session: median {U1.hl_any.median():.0f}, min {U1.hl_any.min()}, max {U1.hl_any.max()};"
      f" share of E(s) mean {U1.share_any.mean():.1f}% (min {U1.share_any.min():.1f}, max {U1.share_any.max():.1f});"
      f" with a results headline: {U1.hl_res.sum()} of {U1.hl_any.sum()} = {100 * U1.hl_res.sum() / U1.hl_any.sum():.1f}%"
      f" (per session {U1.hl_res.min()}..{U1.hl_res.max()}, median {U1.hl_res.median():.0f})")
    P(U1.to_string())

    # ---------------- U2 overlap with the earnings mark (no precision at short lists: KH-29 fence)
    N_CONFIG["registered"] += 1
    mv = u[u.y]
    U2 = dict(movers=int(len(mv)), movers_flagged=int(mv.hl_any.sum()), movers_hl_res=int(mv.hl_res.sum()),
              movers_hl_other_only=int(mv.hl_other.sum()),
              share_flagged_movers_with_res=float(100 * mv.hl_res.sum() / mv.hl_any.sum()),
              share_of_all_movers_flagged=float(100 * mv.hl_any.mean()),
              share_of_all_movers_res=float(100 * mv.hl_res.mean()),
              share_of_all_movers_other_only=float(100 * mv.hl_other.mean()),
              rate_res=float(100 * u[u.hl_res].y.mean()), rate_other=float(100 * u[u.hl_other].y.mean()),
              rate_none=float(100 * u[~u.hl_any].y.mean()), base=float(100 * u.y.mean()))
    ps = (100 * g.apply(lambda d: (d.y & d.hl_res).sum() / max(1, (d.y & d.hl_any).sum()), include_groups=False))
    U2["share_flagged_movers_with_res_per_session"] = stats(ps)
    # kind x results cross-tab of flagged rows (counts) and of flagged movers
    xt = pd.crosstab(u[hl].hl_kind, u[hl].hl_res); xt.columns = ["not_res", "res"]
    xm = pd.crosstab(u[hl & u.y.to_numpy()].hl_kind, u[hl & u.y.to_numpy()].hl_res)
    xm.columns = [f"movers_{'res' if c else 'not_res'}" for c in xm.columns]
    XT = xt.join(xm, how="left").fillna(0).astype(int)
    XT.to_csv(out / "U2_kind_by_results.csv")
    P("\n== U2 overlap with the results mark, DEV ==")
    P(json.dumps({k: v for k, v in U2.items()}, indent=1, default=str))
    P(XT.to_string())

    # ---------------- A1 rebuild (leave-one-session-out) and U3 / U4 / U5
    S1, ratios, full = a1_loso(u)
    r9, d9 = recall_at(u, u.s9.to_numpy())
    r1, d1 = recall_at(u, S1)
    vA1 = (r1 - r9)
    A1 = stats(vA1, int(u.y.sum()))
    cb = np.array([c / b for b, c in ratios.values()])
    A1.update(recall_s9=float(r9.mean()), recall_S1=float(r1.mean()), b_full=full[0], c_full=full[1],
              ratio_c_over_b_full=full[1] / full[0], ratio_loso_min=float(cb.min()), ratio_loso_max=float(cb.max()))
    P("\n== A1 rebuild on DEV, leave-one-session-out (analyst C's independent code) ==")
    P(json.dumps(A1, indent=1))
    pd.DataFrame({"recall50_s9": r9, "recall50_S1": r1, "A1": vA1}).to_csv(out / "A1_rebuild_per_session.csv")

    # U3 where flagged movers sit by s9 rank
    N_CONFIG["registered"] += 1
    rk = u.s9_rank.to_numpy()
    band = np.where(rk <= 50, "top 50", np.where(rk <= 100, "51-100", "beyond 100"))
    u["band"] = band
    U3 = []
    for nm, m in (("all movers", u.y), ("flagged movers (hl_any)", u.y & u.hl_any), ("movers hl_res", u.y & u.hl_res),
                  ("movers hl_other", u.y & u.hl_other), ("movers, no headline", u.y & ~u.hl_any),
                  ("all flagged names", u.hl_any), ("all names", pd.Series(True, index=u.index))):
        d = u[m.to_numpy(bool)]
        vc = d.band.value_counts()
        U3.append(dict(group=nm, n=len(d), **{b: int(vc.get(b, 0)) for b in ("top 50", "51-100", "beyond 100")},
                       **{f"{b} %": 100 * vc.get(b, 0) / len(d) for b in ("top 50", "51-100", "beyond 100")}))
    U3 = pd.DataFrame(U3); U3.to_csv(out / "U3_rank_bands.csv", index=False)
    P("\n== U3 where movers sit by s9 rank, DEV =="); P(U3.round(1).to_string(index=False))
    # mover rate by band x flag (description of where the flag could add)
    bt = u.groupby(["band", "hl_any"]).y.agg(["size", "sum", "mean"]); bt["mean"] *= 100
    P(bt.round(2).to_string())
    bt.to_csv(out / "U3_rate_by_band_flag.csv")

    # U4 swap table
    N_CONFIG["registered"] += 1
    d1 = d1.rename(columns={"rk": "rk1"})[["session", "symbol", "rk1"]]
    w = u.merge(d1, on=["session", "symbol"])
    w["in9"], w["in1"] = w.s9_rank <= 50, w.rk1 <= 50
    assert (w.groupby("session").in9.sum() == 50).all() and (w.groupby("session").in1.sum() == 50).all()
    sin, sout = w[w.in1 & ~w.in9], w[w.in9 & ~w.in1]
    sw = pd.DataFrame({"swapped_in": sin.groupby("session").size(), "in_hits": sin.groupby("session").y.sum(),
                       "swapped_out": sout.groupby("session").size(), "out_hits": sout.groupby("session").y.sum()}).fillna(0)
    sw["net_movers"] = sw.in_hits - sw.out_hits
    sw.to_csv(out / "U4_swaps_by_session.csv")
    hr_in = 100 * sin.groupby("session").y.mean(); hr_out = 100 * sout.groupby("session").y.mean()
    U4 = dict(swaps_per_session_mean=float(sw.swapped_in.mean()), swaps_min=int(sw.swapped_in.min()),
              swaps_max=int(sw.swapped_in.max()), swapped_in_n=int(len(sin)), swapped_out_n=int(len(sout)),
              in_hits=int(sin.y.sum()), out_hits=int(sout.y.sum()),
              hit_rate_in=float(100 * sin.y.mean()), hit_rate_out=float(100 * sout.y.mean()),
              in_all_flagged=bool(sin.hl_any.all()), out_none_flagged=bool((~sout.hl_any).all()),
              in_res_share=float(100 * sin.hl_res.mean()), in_hits_res=int((sin.y & sin.hl_res).sum()),
              in_hits_other=int((sin.y & sin.hl_other).sum()),
              hit_rate_diff_per_session=stats(hr_in - hr_out, len(sin) + len(sout)),
              net_movers_per_session=stats(sw.net_movers.astype(float), len(sin) + len(sout)))
    P("\n== U4 swap table of A1 (LOSO S1 vs s9, top 50), DEV =="); P(json.dumps(U4, indent=1, default=str)); P(sw.to_string())

    # U5 cost profile
    N_CONFIG["registered"] += 1
    hs = pd.read_csv(RUN.parent / "2026-12-30-KH-repeat-movers" / "skeptic_costs" / "04_half_spread_table_holdout.csv", comment="#")
    hb = hs.groupby("px_bucket").apply(lambda t: np.average(t.hs_x, weights=t.n), include_groups=False)
    labs = ["$5-10", "$10-20", "$20-50", "$50-100", "$100-250", "$250+"]

    def prof(d):
        pb = pd.cut(d.prev_close, [0, 10, 20, 50, 100, 250, 1e9], labels=labs).astype(str)
        return dict(n=int(len(d)), price_median=float(d.prev_close.median()), price_under_20_share=float(100 * (d.prev_close < 20).mean()),
                    atr_pct_median=float(100 * d.atr_pct.median()), adv20_median_musd=float(d.adv20.median() / 1e6),
                    hs_x_bp_mean=float(pb.map(hb).astype(float).mean()), common_share=float(100 * d.common.mean()),
                    lev_inv_share=float(100 * d.lev_inv.mean()), etb_share=float(100 * d.etb.mean()),
                    or20_pr_mean=float(d.or20_pr.mean()), gap_pr_mean=float(d.gap_pr.mean()), ladv_pr_mean=float(d.ladv_pr.mean()))
    U5 = pd.DataFrame({"swapped in": prof(sin), "swapped out": prof(sout), "s9 top 50 (all)": prof(w[w.in9]),
                       "swapped-in hits": prof(sin[sin.y]), "swapped-out hits": prof(sout[sout.y])})
    U5.to_csv(out / "U5_cost_profile.csv")
    P("\n== U5 cost profile (hs_x = KH-04 11:21 half-spread table by price bucket, bp; understates 09:51) =="); P(U5.round(2).to_string())
    P("\nU6 spread gate at 09:51: NOT DONE (no stored quote sample; costs skeptic only).")

    P(f"\nConfigurations scored by analyst C on DEV: registered lane C {N_CONFIG['registered']} of 24 (U6 not done),"
      f" post-hoc exploratory {N_CONFIG['posthoc']}; rebuilds of B1 / PB1 / A1 and the y1530 side check are not new configurations.")
    summary = dict(mde=mde, n_config=N_CONFIG, pb1=pb1, C1=rC1, C1_net=stats(net, rC1["n"]), C1_y1530=rside, B1=rB1,
                   PB1=stats(vPB1, nPB1), A1=A1, U2=U2, U4=U4, fair=fair,
                   U1=dict(median=float(U1.hl_any.median()), min=int(U1.hl_any.min()), max=int(U1.hl_any.max()),
                           share_mean=float(U1.share_any.mean()), res_share=float(100 * U1.hl_res.sum() / U1.hl_any.sum())))
    json.dump(summary, open(out / "dev_summary.json", "w"), indent=1, default=str)
    open(out / "dev_out.txt", "w").write("Educational only — not financial advice\n" + "\n".join(L) + "\n")


if __name__ == "__main__":
    main()
