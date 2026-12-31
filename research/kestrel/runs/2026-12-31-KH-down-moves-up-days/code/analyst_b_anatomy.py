# Educational only — not financial advice
"""KH-06 analyst B (ANATOMY / catalysts) — PREREG lane B, one script for both blocks.

    python analyst_b_anatomy.py dev     --data /home/user/kh06-scratch --out <run>/analyst_b
    python analyst_b_anatomy.py holdout --data /home/user/kh06-scratch --out <run>/holdout/analyst_b   (ONCE, after the freeze)

`dev`     reads ONLY universe06_dev.parquet (rows with dev_part == "score", 175 sessions) and build/sessions.csv
          (DEV ex-post types). Scores the DEV legs of the price / sector facts F4-F15:
          BA 24, BB 24, BC 12, BD 12, BT 4, P2 1  = 77 registered configurations (+ post-hoc rows with --posthoc).
`holdout` reads universe06_holdout.parquet, catalyst06_holdout.parquet, build/daytype_holdout.csv, and the frozen
          DEV tables in <run>/analyst_b (DEV sign beside every row). Scores all 100 lane-B configurations:
          F1-F15 x (BA, BB at both anchors; BC, BD at 09:50), BT, B1 (gated, two-sided), B1m, B1 by state,
          B1 by ex-post type, P1, P2.  Must be run once only.
`--dry-catalyst` (dev only) fabricates RANDOM catalyst columns on DEV rows to exercise the holdout-only code paths
          (F1-F3, B1, B1m, P1); its numbers are noise by construction and are written to --out, never reported.

Everything is fixed by PREREG.md sections 6-8 (facts, thresholds and matcher) and by analyst_b/frozen_spec.json.
Nothing is fitted: lane B has no weights. Bar study (2-year history bars / Live session bars): not Live trades, not
a 2-year backtest, no trade form, no simulator, no costs needed (no R is computed in this lane).

Units: every share and difference is in PERCENTAGE POINTS. Per-session value first, then statistics over sessions
(date order): mean, w/o best day, w/o top 2 days, best-day share ('best' = the session that helps the SIGN of the
mean most), day-clustered t (mcf.analytics.robust.day_t), carry t (Newey-West, 5 session lags).
Two-group rows (BC, BD): difference of the two groups' session means; day t = Welch t; carry t = Newey-West t of
the group-dummy slope on the date-ordered session series; w/o best day = the favoured group without its most
helpful session.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from mcf.analytics.robust import day_t  # noqa: E402

HEAD = "Educational only — not financial advice"
DEV_BAR = 3.14       # sqrt(2 ln 139)
HOLD_BAR = 2.54      # Bonferroni over the 9 gated holdout tests (B1 counted twice)
ROW_BAR = 3.03       # sqrt(2 ln 100): a BA / BB / BC / BD row may be called "marked" only above it on the HOLDOUT
B1_FLOOR = 5.0       # points
B1_MIN_MARKED = 3
P1_BAND = 2.0        # points
LOCK_LO, LOCK_HI = "2024-11-01", "2025-02-28"

FACT_NAMES = {
    "F1": "own earnings", "F2": "peer earnings", "F3": "headline", "F4": "gap down", "F5": "gap up",
    "F6": "heavy drop yesterday", "F7": "run-up", "F8": "sector down, SPY up", "F9": "weaker than sector",
    "F10": "under VWAP", "F11": "at the low", "F12": "not a common stock", "F13": "leveraged / inverse fund",
    "F14": "restricted", "F15": "not easy to borrow",
}
PRICE_FACTS = [f"F{i}" for i in range(4, 16)]
CAT_FACTS = ["F1", "F2", "F3"]
SECTOR_FACTS = {"F2", "F8", "F9"}          # INFRA label if sector coverage < 60% (it is 76-78%: pass)
ANCH = {
    "950": dict(elig=None, ydn="y_dn950", yup="y_up950", q="or20_q5", a="atr_t3", l="ladv_t3", nE="n_E950",
                left="dn950_left_atr"),
    "1030": dict(elig="in_e1030", ydn="y_dn1030", yup="y_up1030", q="or20_q5_1030", a="atr_t3_1030",
                 l="ladv_t3_1030", nE="n_E1030", left="dn1030_left_atr"),
}
CONFIGS: list[dict] = []


def count(cid: str, kind: str, n: int = 1):
    CONFIGS.append({"id": cid, "kind": kind, "configs": n})


# ---------------------------------------------------------------- statistics
def nw_t(x, L=5):
    x = np.asarray(x, float)
    n = len(x)
    if n < 3:
        return 0.0
    e = x - x.mean()
    v = (e @ e) / n
    for l in range(1, min(L, n - 1) + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def series_stats(s: pd.Series) -> dict:
    """s = per-session values indexed by session (date order)."""
    s = s.dropna().sort_index()
    m = s.to_numpy(float)
    out = {"sessions": int(len(m))}
    if len(m) < 3:
        return out
    avg = float(m.mean())
    sgn = 1.0 if avg >= 0 else -1.0
    o = np.sort(sgn * m)[::-1]
    best = s.index[int(np.argmax(sgn * m))]
    out.update(mean=avg, wo_best=float(sgn * o[1:].mean()), wo_top2=float(sgn * o[2:].mean()),
               best_share=float(o[0] / o.sum()) if o.sum() > 0 else float("nan"), best_day=str(best),
               day_t=float(day_t(m)), carry_t=nw_t(m, 5), sd=float(m.std(ddof=1)),
               mde=float(2.49 * m.std(ddof=1) / math.sqrt(len(m))), pos_days=float((m > 0).mean()))
    return out


def two_group(s: pd.Series, g: pd.Series, a, b=None) -> dict:
    """Session series s; g = group label per session. Difference mean(g == a) − mean(g == b) (b None = the rest)."""
    s = s.dropna().sort_index()
    g = g.reindex(s.index)
    ia = (g == a).to_numpy()
    ib = (~ia if b is None else (g == b).to_numpy())
    keep = ia | ib
    x, d = s.to_numpy(float)[keep], ia[keep].astype(float)
    xa, xb = x[d == 1], x[d == 0]
    out = {"sessions_a": int(len(xa)), "sessions_b": int(len(xb)), "sessions": int(len(x))}
    if len(xa) < 3 or len(xb) < 3:
        return out
    diff = float(xa.mean() - xb.mean())
    se = math.sqrt(xa.var(ddof=1) / len(xa) + xb.var(ddof=1) / len(xb))
    sgn = 1.0 if diff >= 0 else -1.0
    o = np.sort(sgn * xa)[::-1]
    # Newey-West t of the dummy slope on the date-ordered series (5 session lags)
    dc = d - d.mean()
    e = x - np.where(d == 1, xa.mean(), xb.mean())
    sc = dc * e
    n = len(x)
    v = sc @ sc
    for l in range(1, min(5, n - 1) + 1):
        v += 2 * (1 - l / 6) * (sc[l:] @ sc[:-l])
    carry = float(diff / (math.sqrt(v) / (dc @ dc))) if v > 0 else 0.0
    out.update(mean_a=float(xa.mean()), mean_b=float(xb.mean()), mean=diff,
               wo_best=float(sgn * o[1:].mean() - xb.mean()), wo_top2=float(sgn * o[2:].mean() - xb.mean()),
               best_share=float("nan"), day_t=float(diff / se) if se > 0 else 0.0, carry_t=carry,
               mde=float(2.49 * se))
    return out


# ---------------------------------------------------------------- matcher (PREREG section 6, lane B)
def match_controls(u: pd.DataFrame, anchor: str, extra_cell: np.ndarray | None = None,
                   restrict: np.ndarray | None = None) -> pd.DataFrame:
    """For each D25 name of `anchor`: same-session eligible names on NEITHER 25-list of that anchor, same
    per-session or20 quintile, atr_pct tercile and ladv tercile; the 5 nearest by |or20 difference| (ties A-Z);
    fewer than 5 -> all; none -> the mover is dropped (counted by the caller). Logic of KH-04 match_controls.
    Returns the pair table (i = mover row position, ctrl_rank 1..5, j = control row position)."""
    A = ANCH[anchor]
    n = len(u)
    elig = np.ones(n, bool) if A["elig"] is None else u[A["elig"]].to_numpy(bool)
    if restrict is not None:
        elig = elig & restrict
    ydn, yup = u[A["ydn"]].to_numpy(bool), u[A["yup"]].to_numpy(bool)
    or20 = u.or20.to_numpy(float)
    sym = u.symbol.to_numpy().astype(str)
    cell = (u.gidx.to_numpy().astype(np.int64) * 1000 + u[A["q"]].to_numpy().astype(np.int64) * 100
            + u[A["a"]].to_numpy().astype(np.int64) * 10 + u[A["l"]].to_numpy().astype(np.int64))
    if extra_cell is not None:
        cell = cell * 10 + extra_cell.astype(np.int64)
    rows = []
    for _, ix in pd.Series(np.arange(n)).groupby(cell).indices.items():
        ev = ix[elig[ix] & ydn[ix]]
        pool = ix[elig[ix] & ~ydn[ix] & ~yup[ix]]
        if not len(ev) or not len(pool):
            continue
        pool = pool[np.argsort(sym[pool], kind="stable")]
        D = np.abs(or20[ev][:, None] - or20[pool][None, :])
        order = np.argsort(D, axis=1, kind="stable")[:, :5]
        a, b = np.nonzero(np.isfinite(np.take_along_axis(D, order, axis=1)))
        rows.append(pd.DataFrame({"i": ev[a], "ctrl_rank": b + 1, "j": pool[order[a, b]]}))
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(columns=["i", "ctrl_rank", "j"])


# ---------------------------------------------------------------- loading
def load(split: str, data: Path, dry: bool):
    cols = ["session", "symbol", "gidx", "split", "dev_part", "tier", "common", "sec_mapped", "or20", "or20_pr", "in_e1030",
            "n_E950", "n_E1030", "or20_q5", "atr_t3", "ladv_t3", "or20_q5_1030", "atr_t3_1030", "ladv_t3_1030",
            "gap_s_pr", "y_dn950", "y_up950", "y_dn1030", "y_up1030", "y_daydn", "dd_made950", "dd_made1030",
            "dn950_left_atr", "dn1030_left_atr"] + [f"{f}_{a}" for f in PRICE_FACTS for a in ANCH]
    sess = pd.read_csv(RUN / "build" / "sessions.csv", dtype={"session": str})
    if split == "dev":
        u = pd.read_parquet(data / "universe06_dev.parquet", columns=cols)
        u = u[u.dev_part == "score"].reset_index(drop=True)
        day = sess.set_index("session")[["S950", "S1030", "expost_type"]]
        facts = list(PRICE_FACTS)
        if dry:
            rng = np.random.default_rng(606)
            k = len(u)
            f1 = rng.random(k) < 0.012
            side = rng.random(k) < 0.5
            u["F1_950"], u["F1_1030"] = f1, f1
            u["earn_bad_950"], u["earn_good_950"] = f1 & side, f1 & ~side
            u["earn_bad_950_shift5"] = np.roll(f1 & side, 5000)
            u["F2_950"] = u["F2_1030"] = (rng.random(k) < 0.1) & ~f1
            u["F2pm_950"] = (rng.random(k) < 0.08) & ~f1
            u["F3_950"] = u["F3_1030"] = rng.random(k) < 0.25
            u["news_live"] = u.session >= "2026-02-01"
            u["tier"] = np.where(u.session >= "2026-03-10", "live", "2y")     # fake tiers: code-path test only
            facts = CAT_FACTS + facts
    elif split == "holdout":
        u = pd.read_parquet(data / "universe06_holdout.parquet", columns=cols)
        c = pd.read_parquet(data / "catalyst06_holdout.parquet")
        keep = ["session", "symbol", "F1_950", "F1_1030", "F2_950", "F2_1030", "F2pm_950", "F3_950", "F3_1030",
                "earn_bad_950", "earn_good_950", "earn_bad_950_shift5", "news_live"]
        n0 = len(u)
        u = u.merge(c[keep], on=["session", "symbol"], how="left", validate="one_to_one")
        assert len(u) == n0 and u.F1_950.notna().all(), "catalyst file does not cover every holdout row"
        for k in keep[2:]:
            u[k] = u[k].astype(bool)
        dt = pd.read_csv(RUN / "build" / "daytype_holdout.csv", dtype={"session": str}).set_index("session")
        day = sess.set_index("session")[["S950", "S1030"]].join(dt[["expost_type"]], how="inner")
        facts = CAT_FACTS + list(PRICE_FACTS)
    else:
        raise SystemExit("split must be dev or holdout")
    assert u.session.min() >= "2025-03-01" and not ((u.session >= LOCK_LO) & (u.session <= LOCK_HI)).any(), \
        "locked block 2024-11-01..2025-02-28 must never be read"
    assert not u.duplicated(["session", "symbol"]).any()
    u = u.sort_values(["session", "symbol"], kind="stable").reset_index(drop=True)
    for a, A in ANCH.items():
        e = u if A["elig"] is None else u[u[A["elig"]]]
        assert (e.groupby("session")[A["ydn"]].sum() == 25).all() and (e.groupby("session")[A["yup"]].sum() == 25).all()
    return u, day, facts


# ---------------------------------------------------------------- rows
def fact_tables(u: pd.DataFrame, day: pd.DataFrame, facts: list[str], split: str, tag: str = "",
                anchors=("950", "1030"), restrict: np.ndarray | None = None, extra_cell=None,
                families=("BA", "BB", "BC", "BD", "P2")) -> dict[str, list[dict]]:
    """All fact rows. Returns {family: rows}. `tag` labels post-hoc variants."""
    out: dict[str, list[dict]] = {k: [] for k in ("BA", "BB", "BC", "BD", "P2", "match")}
    tiers = ["all"] + (["2y", "live"] if u.tier.nunique() > 1 else [])
    sess_tier = u.groupby("session").tier.first()
    sess_arr = u.session.to_numpy()
    for anchor in anchors:
        A = ANCH[anchor]
        elig = np.ones(len(u), bool) if A["elig"] is None else u[A["elig"]].to_numpy(bool)
        if restrict is not None:
            elig = elig & restrict
        ydn = u[A["ydn"]].to_numpy(bool) & elig
        yup = u[A["yup"]].to_numpy(bool) & elig
        pairs = match_controls(u, anchor, extra_cell=extra_cell, restrict=restrict)
        n_mov = int(ydn.sum())
        matched = np.zeros(len(u), bool)
        matched[pairs.i.unique()] = True
        nctrl = pairs.groupby("i").size()
        out["match"].append({"variant": tag or "registered", "anchor": anchor, "movers": n_mov,
                             "movers_matched": int(matched.sum()), "dropped_no_control": n_mov - int(matched.sum()),
                             "share_dropped": 1 - matched.sum() / max(n_mov, 1),
                             "with_5_controls": int((nctrl == 5).sum()), "pairs": int(len(pairs)),
                             "sessions": int(pd.Series(sess_arr[ydn]).nunique())})
        opr = u.or20_pr.to_numpy(float)
        out["match"][-1].update(
            or20_pctl_movers=float(opr[ydn & matched].mean()),
            or20_pctl_ctrl1=float(opr[pairs.j[pairs.ctrl_rank == 1].to_numpy()].mean()),
            or20_pctl_ctrl2to5=float(opr[pairs.j[pairs.ctrl_rank > 1].to_numpy()].mean()),
            movers_in_top_or20_quintile=float((u[A["q"]].to_numpy()[ydn] == 4).mean()))
        nE = pd.Series(elig).groupby(sess_arr).sum()
        for f in facts:
            col = f"{f}_{anchor}"
            if col not in u.columns:
                continue
            F = u[col].to_numpy(bool)
            base = {"variant": tag or "registered", "fact": f, "name": FACT_NAMES[f], "anchor": anchor}
            live_only = (f == "F3")           # registered F3 row = live-ingested sessions; back-filled shown apart
            subsets = [("", None)]
            if live_only:
                nl = u.groupby("session").news_live.first()
                subsets = [("live-ingested", nl[nl].index), ("back-filled (not a substitute)", nl[~nl].index)]
            # --- per-session pieces
            mv_share = pd.Series(F[ydn & matched]).groupby(sess_arr[ydn & matched]).mean() * 100
            pm = pd.DataFrame({"i": pairs.i.to_numpy(), "fc": F[pairs.j.to_numpy()].astype(float)})
            per_mover = pm.groupby("i").fc.mean()
            ct_share = per_mover.groupby(sess_arr[per_mover.index.to_numpy()]).mean() * 100
            ba = (mv_share - ct_share)
            d_all = pd.Series(F[ydn]).groupby(sess_arr[ydn]).mean() * 100
            u_all = pd.Series(F[yup]).groupby(sess_arr[yup]).mean() * 100
            nF = pd.Series(F & elig).groupby(sess_arr).sum()
            nFD = pd.Series(F & ydn).groupby(sess_arr).sum()
            nFU = pd.Series(F & yup).groupby(sess_arr).sum()
            nD = pd.Series(ydn).groupby(sess_arr).sum()
            has = nF > 0
            lift = (nFD[has] / nF[has] - nD[has] / nE[has]) * 100
            # control-against-control placebo P2: first control minus the mean of the other four
            p5 = pairs[pairs.i.isin(nctrl.index[nctrl == 5])]
            c1 = p5[p5.ctrl_rank == 1].set_index("i").j
            rest = p5[p5.ctrl_rank > 1]
            cr = pd.Series(F[rest.j.to_numpy()].astype(float)).groupby(rest.i.to_numpy()).mean()
            pv = pd.Series(F[c1.to_numpy()].astype(float), index=c1.index) - cr.reindex(c1.index)
            p2 = pv.groupby(sess_arr[pv.index.to_numpy()]).mean() * 100
            for sub, idx in subsets:
                for tier in tiers:
                    def cut(s):
                        if idx is not None:
                            s = s[s.index.isin(idx)]
                        if tier != "all":
                            s = s[sess_tier.reindex(s.index) == tier]
                        return s
                    b = {**base, "subset": sub, "tier": tier}
                    if tier != "all" and not len(cut(ba)):
                        continue
                    ss = cut(ba).index
                    if "BA" in families:
                        r = {**b, "row": f"BA-{f}-{anchor}", "n_movers": int((ydn & matched & np.isin(sess_arr, ss)).sum()),
                             "share_D25": float(cut(mv_share).mean()), "share_ctrl": float(cut(ct_share).mean()),
                             **series_stats(cut(ba))}
                        # precision vs base, recall (count of D25 names with the fact)
                        sF, sFD, sE = cut(nF).sum(), cut(nFD).sum(), cut(nE).sum()
                        r.update(D25_with_fact=int(sFD), D25_with_fact_per_session=float(cut(nFD).mean()),
                                 recall_of_D25=float(sFD / cut(nD).sum() * 100), fact_names=int(sF),
                                 precision=float(sFD / sF * 100) if sF else float("nan"),
                                 base_rate=float(cut(nD).sum() / sE * 100),
                                 **{f"lift_{k}": v for k, v in series_stats(cut(lift)).items()
                                    if k in ("sessions", "mean", "wo_best", "wo_top2", "best_share", "day_t", "carry_t")})
                        out["BA"].append(r)
                    if "BB" in families:
                        out["BB"].append({**b, "row": f"BB-{f}-{anchor}", "n_D25": int(cut(nD).sum()),
                                          "share_D25": float(cut(d_all).mean()), "share_U25": float(cut(u_all).mean()),
                                          "D25_with_fact": int(cut(nFD).sum()), "U25_with_fact": int(cut(nFU).sum()),
                                          **series_stats(cut(d_all - u_all))})
                    if "P2" in families:
                        out["P2"].append({**b, "row": f"P2-{f}-{anchor}", "n_movers": int(len(pv)),
                                          **series_stats(cut(p2))})
                    if anchor == "950" and tier == "all":
                        if "BC" in families:
                            g = day.S950.reindex(cut(ba).index)
                            out["BC"].append({**b, "row": f"BC-{f}", "a": "S950 up-state", "b": "other sessions",
                                              **two_group(cut(ba), g, "up")})
                        if "BD" in families:
                            g = day.expost_type.reindex(cut(d_all).index)
                            out["BD"].append({**b, "row": f"BD-{f}", "a": "ex-post up day", "b": "ex-post down day",
                                              **two_group(cut(d_all), g, "up", "down"),
                                              "share_D25_flat": float(cut(d_all)[(g == "flat").to_numpy()].mean())})
    return out


def timing_rows(u: pd.DataFrame, day: pd.DataFrame, split: str) -> list[dict]:
    rows = []
    dd = u[u.y_daydn]
    specs = [
        ("BT1", "DAYDN names: median share of the open-to-low fall made by the 09:49 close (%)",
         dd.groupby("session").dd_made950.median() * 100, len(dd)),
        ("BT2", "DAYDN names: median share of the open-to-low fall made by the 10:29 close (%)",
         dd.groupby("session").dd_made1030.median() * 100, len(dd)),
        ("BT3", "D25_950 names with >= 1 ATR14 of fall left after the 09:51 entry open (%)",
         (u[u.y_dn950].assign(v=lambda d: (d.dn950_left_atr >= 1.0).where(d.dn950_left_atr.notna()))
          .groupby("session").v.mean() * 100), int(u.y_dn950.sum())),
        ("BT4", "D25_1030 names with >= 1 ATR14 of fall left after the 10:31 entry open (%)",
         (u[u.y_dn1030 & u.in_e1030].assign(v=lambda d: (d.dn1030_left_atr >= 1.0).where(d.dn1030_left_atr.notna()))
          .groupby("session").v.mean() * 100), int((u.y_dn1030 & u.in_e1030).sum())),
    ]
    tier = u.groupby("session").tier.first()
    for rid, what, s, n in specs:
        s = s.astype(float)
        for grp in ["all", "up", "flat", "down"] + (["tier 2y", "tier live"] if u.tier.nunique() > 1 else []):
            if grp == "all":
                x = s
            elif grp.startswith("tier"):
                x = s[tier.reindex(s.index) == grp.split()[1]]
            else:
                x = s[day.expost_type.reindex(s.index) == grp]
            rows.append({"row": rid, "what": what, "expost_type": grp, "n": n if grp == "all" else None,
                         **{k: v for k, v in series_stats(x).items() if k in ("sessions", "mean", "sd")},
                         "median_session": float(x.median()) if len(x) else float("nan")})
        rows.append({"row": rid, "what": what + " — up minus down days", "expost_type": "up − down",
                     **two_group(s, day.expost_type, "up", "down")})
    return rows


def b1_rows(u: pd.DataFrame, day: pd.DataFrame, split: str) -> tuple[list[dict], dict]:
    """B1 = P0-WAY and its mirror / placebo / splits. HOLDOUT only (or the dry run)."""
    rows = []
    tier = u.groupby("session").tier.first()

    def cell(mark_col, plus, minus, label, rid):
        m = u[u[mark_col]]
        g = m.groupby("session")
        k = g.size()
        v = ((g[plus].sum() - g[minus].sum()) / k * 100)[k >= B1_MIN_MARKED]
        lv = {"marked_all": int(len(m)), "marked_in_scored_sessions": int(k[k >= B1_MIN_MARKED].sum()),
              "sessions_with_3": int((k >= B1_MIN_MARKED).sum()),
              "P_plus_given_mark": float(m[m.session.isin(v.index)][plus].mean() * 100),
              "P_minus_given_mark": float(m[m.session.isin(v.index)][minus].mean() * 100),
              "base_rate": float(25 / u[u.session.isin(v.index)].groupby("session").n_E950.first().mean() * 100)}
        return v, {"row": rid, "what": label, **lv}

    v, lv = cell("earn_bad_950", "y_dn950", "y_up950", "B1 bad-earnings mark: (in D25_950 − in U25_950) / marked", "B1")
    b1 = {**lv, "subset": "all", **series_stats(v)}
    rows.append(b1)
    for t in ("2y", "live"):
        rows.append({"row": "B1", "subset": f"tier {t}", **series_stats(v[tier.reindex(v.index) == t])})
    for st in ("up", "flat", "down"):
        rows.append({"row": "B1-state", "subset": f"S950 {st}-state", **series_stats(v[day.S950.reindex(v.index) == st])})
    for st in ("up", "flat", "down"):
        rows.append({"row": "B1-expost", "subset": f"ex-post {st} day (description)",
                     **series_stats(v[day.expost_type.reindex(v.index) == st])})
    vm, lm = cell("earn_good_950", "y_up950", "y_dn950", "B1m good-earnings mark: (in U25_950 − in D25_950) / marked", "B1m")
    b1m = {**lm, "subset": "all", **series_stats(vm)}
    rows.append(b1m)
    vp, lp = cell("earn_bad_950_shift5", "y_dn950", "y_up950", "P1 placebo: B1 with the calendar shifted 5 good sessions", "P1")
    p1 = {**lp, "subset": "all", **series_stats(vp)}
    rows.append(p1)
    t2 = series_stats(v[tier.reindex(v.index) == "2y"])
    tl = series_stats(v[tier.reindex(v.index) == "live"])
    sg = lambda x: (x > 0) - (x < 0)  # noqa: E731
    ok = "mean" in b1
    Y = {
        "infra_ok": bool(lv["sessions_with_3"] >= 60 and lv["marked_all"] >= 600),
        "Y1_t": bool(ok and abs(b1["day_t"]) >= HOLD_BAR and abs(b1["carry_t"]) >= HOLD_BAR
                     and sg(b1["day_t"]) == sg(b1["carry_t"])),
        "Y2_robust": bool(ok and sg(b1["wo_best"]) == sg(b1["mean"]) == sg(b1["wo_top2"]) and b1["best_share"] < 0.5),
        "Y3_tiers": bool(ok and "mean" in t2 and "mean" in tl and sg(t2["mean"]) == sg(tl["mean"]) == sg(b1["mean"])),
        "Y4_size": bool(ok and abs(b1["mean"]) >= B1_FLOOR),
        "Y5_mirror": bool(ok and "mean" in b1m and sg(b1m["mean"]) == sg(b1["mean"]) and b1m["mean"] != 0),
        "Y6_placebo": bool("mean" in p1 and abs(p1["mean"]) <= P1_BAND),
    }
    ys = [Y[k] for k in ("Y1_t", "Y2_robust", "Y3_tiers", "Y4_size", "Y5_mirror", "Y6_placebo")]
    if not Y["infra_ok"]:
        Y["verdict"] = "INFRA"
    elif all(ys):
        Y["verdict"] = "PROMISING (" + ("continuation" if b1["mean"] > 0 else "bounce") + "; no DEV leg)"
    elif Y["Y1_t"] and Y["Y2_robust"] and Y["Y3_tiers"] and not Y["Y4_size"]:
        Y["verdict"] = "FAIL — a lean, too small to choose a side"
    else:
        Y["verdict"] = "FAIL"
    return rows, Y


def save(rows: list[dict], out: Path, name: str, show: list[str] | None = None) -> pd.DataFrame:
    t = pd.DataFrame(rows)
    with open(out / name, "w") as f:
        f.write("# " + HEAD + "\n")
        t.to_csv(f, index=False, float_format="%.4f")
    with pd.option_context("display.width", 280, "display.max_columns", 60, "display.max_colwidth", 60,
                           "display.float_format", "{:.2f}".format):
        print(f"\n=== {name} ===")
        print((t[[c for c in show if c in t.columns]] if show else t).to_string(index=False))
    return t


STAT = ["sessions", "mean", "wo_best", "wo_top2", "best_share", "day_t", "carry_t"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("split", choices=["dev", "holdout"])
    ap.add_argument("--data", default="/home/user/kh06-scratch")
    ap.add_argument("--out", required=True)
    ap.add_argument("--frozen", default=str(RUN / "analyst_b"))
    ap.add_argument("--dry-catalyst", action="store_true")
    ap.add_argument("--posthoc", action="store_true", help="also print the post-hoc exploratory rows (counted)")
    a = ap.parse_args()
    if a.dry_catalyst and a.split != "dev":
        raise SystemExit("--dry-catalyst is a DEV-only code-path test")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    data = Path(a.data)
    u, day, facts = load(a.split, data, a.dry_catalyst)
    hold_like = a.split == "holdout" or a.dry_catalyst
    pfx = "dry" if a.dry_catalyst else a.split
    if a.dry_catalyst:
        print("*** DRY RUN: catalyst columns and tiers are RANDOM / FAKE. Code-path test only; never report. ***")
    src = ("DEV-score 2025-09-09..2026-05-21, 2-year history bars" if a.split == "dev"
           else "HOLDOUT 2026-06-01..2026-12-23, 2-year history bars (88 sessions) + Live session bars (53)")
    print(HEAD)
    print(f"KH-06 analyst B, lane B anatomy. Block: {src}. Bar study; shares in percentage points.")
    print(f"rows {len(u):,}; sessions {u.session.nunique()}; facts {facts}")

    T = fact_tables(u, day, facts, a.split)
    nf = len(facts)
    count("BA", "descriptive", nf * 2)
    count("BB", "descriptive", nf * 2)
    count("BC", "descriptive", nf)
    count("BD", "descriptive", nf)
    count("P2", "placebo", 1)

    # ---- MDE line first (PREREG section 9): control-against-control placebo sd and the real BA sd
    p2 = pd.DataFrame(T["P2"])
    ba = pd.DataFrame(T["BA"])
    mde = p2[p2.tier == "all"][["fact", "anchor", "subset", "sessions", "sd", "mde"]].rename(
        columns={"sd": "placebo_sd", "mde": "placebo_mde"}).merge(
        ba[ba.tier == "all"][["fact", "anchor", "subset", "sd", "mde"]].rename(columns={"sd": "BA_sd", "mde": "BA_mde"}),
        on=["fact", "anchor", "subset"])
    save(mde.to_dict("records"), out, f"{pfx}_MDE.csv")
    save(T["match"], out, f"{pfx}_match_counts.csv")

    ba_show = ["row", "name", "subset", "tier", "n_movers", "share_D25", "share_ctrl"] + STAT + \
              ["recall_of_D25", "precision", "base_rate", "lift_mean", "lift_day_t"]
    save(T["P2"], out, f"{pfx}_P2.csv", ["row", "name", "subset", "tier", "n_movers"] + STAT)
    save(T["BA"], out, f"{pfx}_BA.csv", ba_show)
    save(T["BB"], out, f"{pfx}_BB.csv", ["row", "name", "subset", "tier", "n_D25", "share_D25", "share_U25",
                                             "D25_with_fact", "U25_with_fact"] + STAT)
    two = ["row", "name", "subset", "sessions_a", "sessions_b", "mean_a", "mean_b", "mean", "wo_best", "wo_top2",
           "day_t", "carry_t", "mde", "share_D25_flat"]
    save(T["BC"], out, f"{pfx}_BC.csv", two)
    save(T["BD"], out, f"{pfx}_BD.csv", two)
    bt = timing_rows(u, day, a.split)
    count("BT", "descriptive", 4)
    save(bt, out, f"{pfx}_BT.csv", ["row", "what", "expost_type", "sessions", "sessions_a", "sessions_b", "mean",
                                        "median_session", "sd", "day_t", "carry_t"])

    verdict = None
    if hold_like:
        rows, verdict = b1_rows(u, day, a.split)
        count("B1", "gated, two-sided (counted twice in the bars)", 1)
        count("B1m", "mirror", 1)
        count("B1-state", "descriptive", 1)
        count("B1-expost", "descriptive", 1)
        count("P1", "placebo", 1)
        save(rows, out, f"{pfx}_B1.csv", ["row", "subset", "marked_all", "marked_in_scored_sessions",
                                              "P_plus_given_mark", "P_minus_given_mark", "base_rate"] + STAT)
        print("\nB1 conditions:", json.dumps(verdict, indent=1))
        # one registered descriptive sub-row (PREREG section 2): peer earnings with the peer map's grouping
        u2 = u.rename(columns={"F2_950": "F2reg_950", "F2pm_950": "F2_950"})
        pmr = fact_tables(u2, day, ["F2"], a.split, tag="peer-map grouping (sub-row of BA-F2-950, sessions from 2025-09-09)",
                          anchors=("950",), families=("BA",))["BA"]
        save(pmr, out, f"{pfx}_BA_F2_peermap.csv", ["variant"] + ba_show)

    if hold_like:
        # DEV sign beside every holdout row; "marked" = |day t| and |carry t| >= 3.03 on the HOLDOUT (all tiers)
        fz = Path(a.frozen)
        for fam in ("BA", "BB", "BC", "BD"):
            h = pd.DataFrame(T[fam])
            d = pd.read_csv(fz / f"dev_{fam}.csv", comment="#")
            d = d[(d.get("tier", "all") == "all")][["row", "mean", "day_t"]].rename(
                columns={"mean": "dev_mean", "day_t": "dev_day_t"})
            h = h.merge(d, on="row", how="left")
            h["marked"] = (h.day_t.abs() >= ROW_BAR) & (h.carry_t.abs() >= ROW_BAR) & (h.tier == "all") \
                & (np.sign(h.day_t) == np.sign(h.carry_t))
            h["dev_same_sign"] = np.where(h.dev_mean.isna(), "no DEV leg", np.sign(h.dev_mean) == np.sign(h["mean"]))
            save(h.to_dict("records"), out, f"{pfx}_{fam}_marked.csv",
                 ["row", "name", "subset", "tier", "mean", "day_t", "carry_t", "marked", "dev_mean", "dev_day_t", "dev_same_sign"])

    if a.posthoc:
        # exploratory, post-hoc, counted; none can be a finalist (PREREG section 6, last paragraph)
        com = u.common.to_numpy(bool)
        ph1 = fact_tables(u, day, [f for f in facts if f not in ("F12", "F13")], a.split,
                          tag="post-hoc PH1: common stocks only (movers and pool)", anchors=("950",), restrict=com,
                          families=("BA", "BB"))
        count("PH1", "exploratory, post-hoc", 2 * (nf - 2))
        gt = np.minimum((u.gap_s_pr.to_numpy(float) * 5).astype(int), 4)
        ph2 = fact_tables(u, day, facts, a.split, tag="post-hoc PH2: matched on the signed-gap quintile as well",
                          anchors=("950",), extra_cell=gt, families=("BA",))
        count("PH2", "exploratory, post-hoc", nf)
        save(ph1["match"] + ph2["match"], out, f"{pfx}_posthoc_match_counts.csv")
        save(ph1["BA"] + ph2["BA"], out, f"{pfx}_posthoc_BA.csv", ["variant"] + ba_show)
        save(ph1["BB"], out, f"{pfx}_posthoc_BB.csv",
             ["variant", "row", "name", "subset", "tier", "share_D25", "share_U25"] + STAT)

    meta = {"head": HEAD, "split": a.split, "source": src, "dry_catalyst": a.dry_catalyst,
            "rows": int(len(u)), "sessions": int(u.session.nunique()), "facts": facts,
            "configs": CONFIGS, "configs_total": int(sum(c["configs"] for c in CONFIGS)),
            "bars": {"dev": DEV_BAR, "holdout_gated": HOLD_BAR, "lane_b_row": ROW_BAR},
            "b1": verdict, "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (out / f"{pfx}_meta.json").write_text(json.dumps(meta, indent=1))
    print(f"\nconfigurations run: {meta['configs_total']}  {[(c['id'], c['configs']) for c in CONFIGS]}")


if __name__ == "__main__":
    main()
