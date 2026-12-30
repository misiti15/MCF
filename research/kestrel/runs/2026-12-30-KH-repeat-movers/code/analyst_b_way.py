# Educational only — not financial advice
"""KH-04 analyst B (WHICH WAY) — DEV block only.

Reads ONLY universe_dev / controls_dev / catalogue_dev (never the un-suffixed or *_holdout files).
Scores PREREG cells B1-B12, DB1-DB16, T-CONT / T-REV, capture C1, and prints the MDE line FIRST.
Bar study on 2-year history bars (DEV 2025-04-07..2026-05-21). Not Live trades, not a 2-year backtest.
Trade forms: builder columns, engine label "KH-04 bar-return event study with costs" (no simulator here).

Usage: python analyst_b_way.py --data /home/user/kh04-scratch --out <run>/analyst_b
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from mcf.analytics.robust import day_t  # noqa: E402

HEAD = "Educational only — not financial advice"
DEV_BAR = 2.61
CONFIGS: list[dict] = []


def count(cid: str, kind: str, rows: int = 1):
    CONFIGS.append({"id": cid, "kind": kind, "rows_printed": rows})


def sess_stats(df: pd.DataFrame, col: str, label: str, **extra) -> dict:
    """PREREG unit: per-session mean of the event values, then the mean over sessions.
    'best day' = the session that helps the sign of the average most."""
    d = df[["session", col]].dropna()
    out = {"row": label, **extra, "n": len(d), "sessions": d.session.nunique()}
    if len(d) == 0 or out["sessions"] < 3:
        return out
    g = d.groupby("session")[col]
    m = g.mean().to_numpy()
    tot = g.sum()
    cnt = g.count()
    avg = float(m.mean())
    sgn = 1.0 if avg >= 0 else -1.0
    o = np.sort(sgn * m)[::-1]
    out.update(
        avg=avg,
        wo_best=float(sgn * o[1:].mean()),
        wo_top2=float(sgn * o[2:].mean()),
        best_share=float(o[0] / o.sum()) if o.sum() > 0 else float("nan"),
        day_t=float(day_t(m)),
        pos_days=float((m > 0).mean()),
        # per-event (pooled) view beside, as in KH-03 analyst B
        ev_avg=float(d[col].mean()),
    )
    # per-event w/o the 1 / 2 sessions with the largest total in the direction of the pooled average
    s2 = 1.0 if out["ev_avg"] >= 0 else -1.0
    order = (s2 * tot).sort_values(ascending=False).index
    for k, name in ((1, "ev_wo_best"), (2, "ev_wo_top2")):
        keep = order[k:]
        out[name] = float(tot.loc[keep].sum() / cnt.loc[keep].sum())
    st = (s2 * tot).sum()
    out["ev_best_share"] = float((s2 * tot).max() / st) if st > 0 else float("nan")
    return out


def bar(r: dict, floor_n: int = 2000, floor_s: int = 150) -> str:
    if "day_t" not in r:
        return "INFRA"
    if r["n"] < floor_n or r["sessions"] < floor_s:
        return "INFRA"
    ok = (abs(r["day_t"]) >= DEV_BAR and np.sign(r["wo_top2"]) == np.sign(r["avg"])
          and r["best_share"] < 0.5)
    return "CLEARS" if ok else "no"


def save(rows: list[dict], out: Path, name: str) -> pd.DataFrame:
    t = pd.DataFrame(rows)
    p = out / name
    with open(p, "w") as f:
        f.write("# " + HEAD + "\n")
        t.to_csv(f, index=False, float_format="%.5f")
    with pd.option_context("display.width", 250, "display.max_columns", 40, "display.float_format", "{:.4f}".format):
        print(f"\n=== {name} ===")
        print(t.to_string(index=False))
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    D, out = Path(a.data), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    print(HEAD)

    u = pd.read_parquet(D / "universe_dev.parquet")
    assert u.split.eq("dev").all() and u.session.astype(str).max() <= "2026-05-21", "dev file only"
    assert u.session.astype(str).min() >= "2025-04-07"
    u["session"] = u.session.astype(str)
    print("rows", len(u), "sessions", u.session.nunique(), u.session.min(), u.session.max())

    u["s_adj90"] = u.side_sign * u.adj90
    u["s_adjcl"] = u.side_sign * u.adjcl
    u["s_raw90"] = u.side_sign * u.raw90
    u["s_rawcl"] = u.side_sign * u.rawcl
    ev = u[u.REP5 & u.valid90.astype(bool) & (u.ctrl_n90 > 0) & u.e90.notna()].copy()
    evc = u[u.REP5 & u.validcl.astype(bool) & (u.ctrl_ncl > 0) & u.ecl.notna()].copy()
    print("B1 events", len(ev), "B2 events", len(evc))

    # ------------------------------------------------------------------ MDE line (before any event mean)
    c = pd.read_parquet(D / "controls_dev.parquet")
    assert c.split.eq("dev").all()
    c["session"] = c.session.astype(str)
    adj = u[["session", "symbol", "adj90", "adjcl", "raw90", "y", "y_up", "y_dn", "mv_u_atr", "mv_d_atr"]]
    mde_rows = []
    cj = {}
    for key, col, E in (("90", "adj90", ev), ("cl", "adjcl", evc)):
        ck = c[c.key == key].merge(E[["session", "symbol", "side_sign"]], on=["session", "symbol"])
        ck = ck.merge(adj.rename(columns={"symbol": "ctrl_symbol"}), on=["session", "ctrl_symbol"], how="left")
        ck["v"] = ck.side_sign * ck[col]
        cj[key] = ck
        first = ck[ck.ctrl_rank == 1].set_index(["session", "symbol"]).v
        rest = ck[ck.ctrl_rank > 1].groupby(["session", "symbol"]).v.mean()
        pl = (first - rest).dropna().reset_index(name="placebo")
        m = pl.groupby("session").placebo.mean()
        sd = float(m.std(ddof=1))
        mde = 2.49 * sd / math.sqrt(len(m))
        mde_rows.append({"horizon": key, "placebo_events": len(pl), "sessions": len(m),
                         "sd_session_mean_atr": sd, "MDE_atr": mde, "MDE_R": mde * 4,
                         "placebo_mean_atr": float(m.mean()), "placebo_day_t": float(day_t(m.to_numpy())),
                         "median_cost_strict_R": float(E.cost_strict_R.median()),
                         "median_cost_lr8_R": float(E.cost_lr8_R.median()),
                         "median_cost_strict_bp": float(E.cost_strict_bp.median()),
                         "median_cost_lr8_bp": float(E.cost_lr8_bp.median()),
                         "median_atr_pct": float(E.atr_pct.median())})
    save(mde_rows, out, "00_mde.csv")

    # ------------------------------------------------------------------ gated cells B1-B12
    fo_sign = np.sign(ev.c950 - ev.o930)
    ev["early_agree"] = fo_sign == ev.last_side
    ev["early_zero"] = fo_sign == 0
    cells = [
        ("B1 P0-WAY all repeats 90m", ev, "e90"),
        ("B2 all repeats CLOSE", evc, "ecl"),
        ("B3 lag 1, 90m", ev[ev.lag_last == 1], "e90"),
        ("B4 lag 1, CLOSE", evc[evc.lag_last == 1], "ecl"),
        ("B5 lag 2-5, 90m", ev[ev.lag_last >= 2], "e90"),
        ("B6 prior up, 90m", ev[ev.last_side > 0], "e90"),
        ("B7 prior down, 90m", ev[ev.last_side < 0], "e90"),
        ("B8 lag-1 up, 90m", ev[(ev.lag_last == 1) & (ev.last_side > 0)], "e90"),
        ("B9 lag-1 down, 90m", ev[(ev.lag_last == 1) & (ev.last_side < 0)], "e90"),
        ("B10 CNT5>=2 SAME, 90m", ev[(ev.CNT5 >= 2) & (ev.pattern == "SAME")], "e90"),
        ("B11 CNT5>=2 MIXED, 90m", ev[(ev.CNT5 >= 2) & (ev.pattern == "MIXED")], "e90"),
        ("B12 early move agrees, 90m", ev[ev.early_agree], "e90"),
    ]
    rows = []
    for lab, d, col in cells:
        r = sess_stats(d, col, lab)
        r["dev_bar"] = bar(r, 10000 if lab.startswith("B1 ") else 2000)
        r["avg_R"] = r.get("avg", np.nan) * 4
        rows.append(r)
        count(lab.split()[0], "gated")
    gated = save(rows, out, "01_gated_B1_B12.csv")

    # ------------------------------------------------------------------ DB1 continuation share
    rows = []
    for key, E, sc in (("90", ev, "s_adj90"), ("cl", evc, "s_adjcl")):
        ck = cj[key]
        ck["pos"] = (ck.v > 0).astype(float)
        cs = ck.groupby(["session", "symbol"]).pos.mean().rename("ctrl_pos").reset_index()
        d = E[["session", "symbol", sc]].merge(cs, on=["session", "symbol"])
        d["pos"] = (d[sc] > 0).astype(float)
        d["pos_m50"] = d.pos - 0.5
        d["pos_m_ctrl"] = d.pos - d.ctrl_pos
        d["ctrl_m50"] = d.ctrl_pos - 0.5
        rows.append(sess_stats(d, "pos_m50", f"DB1 continuation share − 50%, {key}", level=float(d.groupby("session").pos.mean().mean())))
        rows.append(sess_stats(d, "ctrl_m50", f"DB1 control share (event's side) − 50%, {key}", level=float(d.groupby("session").ctrl_pos.mean().mean())))
        rows.append(sess_stats(d, "pos_m_ctrl", f"DB1 continuation share − control share, {key}"))
    count("DB1", "descriptive", len(rows))
    save(rows, out, "02_DB1_continuation_share.csv")

    # ------------------------------------------------------------------ DB2, DB3
    rows = [sess_stats(u[u.REP5 & u.valid60.astype(bool) & u.e60.notna()], "e60", "DB2 all repeats 60m excess")]
    count("DB2", "descriptive")
    ev["s_ctrl90"] = ev.side_sign * ev.ctrl_adj90
    ev["s_ctrlraw90"] = ev.side_sign * ev.ctrl_raw90
    evc["s_ctrlcl"] = evc.side_sign * evc.ctrl_adjcl
    rows += [
        sess_stats(ev, "s_adj90", "DB3 event's own SPY-hedged move, 90m (no control)"),
        sess_stats(ev, "s_raw90", "DB3 event's own raw move, 90m (no control)"),
        sess_stats(ev, "s_ctrl90", "DB3 control's hedged move on the event's side, 90m"),
        sess_stats(ev, "s_ctrlraw90", "DB3 control's raw move on the event's side, 90m"),
        sess_stats(evc, "s_adjcl", "DB3 event's own SPY-hedged move, CLOSE"),
        sess_stats(evc, "s_rawcl", "DB3 event's own raw move, CLOSE"),
        sess_stats(evc, "s_ctrlcl", "DB3 control's hedged move on the event's side, CLOSE"),
    ]
    for side, nm in ((1, "prior up"), (-1, "prior down")):
        rows.append(sess_stats(ev[ev.last_side == side], "s_adj90", f"DB3 own hedged 90m, {nm}"))
        rows.append(sess_stats(ev[ev.last_side == side], "s_raw90", f"DB3 own raw 90m, {nm}"))
        rows.append(sess_stats(ev[ev.last_side == side], "s_ctrl90", f"DB3 control hedged 90m on that side, {nm}"))
    count("DB3", "descriptive", len(rows) - 1)
    save(rows, out, "03_DB2_DB3_levels.csv")

    # ------------------------------------------------------------------ DB4 which side made today's best move
    rows = []
    ev["best_side"] = np.where(ev.mv_u_atr >= ev.mv_d_atr, 1, -1)
    ev["same_best"] = (ev.best_side == ev.last_side).astype(float)
    ck = cj["90"]
    ck["c_best"] = np.where(ck.mv_u_atr >= ck.mv_d_atr, 1, -1)
    ck["c_same"] = (ck.c_best == ck.side_sign).astype(float)
    ck["c_mover_same"] = np.where(ck.side_sign > 0, ck.y_up, ck.y_dn).astype(float)
    ck["c_mover_opp"] = np.where(ck.side_sign > 0, ck.y_dn, ck.y_up).astype(float)
    cs = ck.groupby(["session", "symbol"])[["c_same", "c_mover_same", "c_mover_opp"]].mean().reset_index()
    ev = ev.merge(cs, on=["session", "symbol"], how="left")
    ev["same_m50"] = ev.same_best - 0.5
    ev["same_m_ctrl"] = ev.same_best - ev.c_same
    ev["mover_same"] = np.where(ev.last_side > 0, ev.y_up, ev.y_dn).astype(float)
    ev["mover_opp"] = np.where(ev.last_side > 0, ev.y_dn, ev.y_up).astype(float)

    def db4(d, tag):
        r = [sess_stats(d, "same_m50", f"DB4 best 90m move on the prior side − 50%, {tag}",
                        level=float(d.groupby("session").same_best.mean().mean())),
             sess_stats(d, "same_m_ctrl", f"DB4 same, repeats − matched controls, {tag}",
                        level=float(d.groupby("session").c_same.mean().mean()))]
        # conditional on being one of today's 50 movers: side of today's catalogue move vs the prior side
        mv = d[d.y.astype(bool)].copy()
        today = np.where(mv.y_up & ~mv.y_dn, 1, np.where(mv.y_dn & ~mv.y_up, -1, mv.best_side))
        mv["cont_m50"] = (today == mv.last_side).astype(float) - 0.5
        x = sess_stats(mv, "cont_m50", f"DB4 movers today: catalogue side = prior side − 50%, {tag}",
                       level=float((mv.cont_m50 + 0.5).mean()))
        r.append(x)
        return r

    rows += db4(ev, "all repeats")
    rows += db4(ev[ev.lag_last == 1], "lag 1")
    rows += db4(ev[ev.lag_last >= 2], "lag 2-5")
    rows += db4(ev[ev.last_side > 0], "prior up")
    rows += db4(ev[ev.last_side < 0], "prior down")
    rows += db4(ev[ev.CNT5 >= 2], "CNT5 >= 2")
    count("DB4", "descriptive", len(rows))
    save(rows, out, "04_DB4_side_of_todays_move.csv")

    # ------------------------------------------------------------------ DB5..DB7, DB9..DB11, DB13..DB16
    rows = []
    for k in range(1, 6):
        rows.append(sess_stats(ev[ev.lag_last == k], "e90", f"DB5 lag_last = {k}"))
    count("DB5", "descriptive", 5)
    for lab, m in (("1", ev.CNT5 == 1), ("2", ev.CNT5 == 2), ("3+", ev.CNT5 >= 3)):
        rows.append(sess_stats(ev[m], "e90", f"DB6 CNT5 = {lab}"))
    count("DB6", "descriptive", 3)
    rows.append(sess_stats(ev[ev.flip.astype(bool)], "e90", "DB7 FLIP names (last two appearances opposite)"))
    count("DB7", "descriptive")
    e5 = u[u.REP5 & u.valid90_5.astype(bool) & u.e90_5.notna()]
    rows.append(sess_stats(e5, "e90_5", "DB9 entry at the 09:55 open, 90m"))
    e5c = u[u.REP5 & u.validcl_5.astype(bool) & u.ecl_5.notna()]
    rows.append(sess_stats(e5c, "ecl_5", "DB9 entry at the 09:55 open, CLOSE"))
    count("DB9", "descriptive", 2)
    rows.append(sess_stats(ev[~ev.shock.astype(bool)], "e90", "DB10 B1 without 2025-04-07..04-11"))
    rows.append(sess_stats(evc[~evc.shock.astype(bool)], "ecl", "DB10 B2 without 2025-04-07..04-11"))
    count("DB10", "descriptive", 2)
    rows.append(sess_stats(ev[~ev.lev_inv.astype(bool)], "e90", "DB11 B1 without leveraged / inverse funds"))
    rows.append(sess_stats(ev[ev.lev_inv.astype(bool)], "e90", "DB11 leveraged / inverse funds only"))
    rows.append(sess_stats(ev[ev.kind == "STOCK"], "e90", "DB11 beside: class STOCK only"))
    count("DB11", "descriptive", 3)
    for t in ("low", "high"):
        rows.append(sess_stats(ev[ev.cost_tier == t], "e90", f"DB13 LR8-strict cost tier {t} (<= / > 10 bp)"))
    count("DB13", "descriptive", 2)
    shortable = ev.etb.astype(bool) & ~ev.ssr.astype(bool)
    rows += [
        sess_stats(ev[ev.last_side > 0], "e90", "DB14 prior up (continuation = long; reversal = short), all"),
        sess_stats(ev[(ev.last_side > 0) & shortable], "e90", "DB14 prior up, etb and not ssr (a reversal short counts)"),
        sess_stats(ev[(ev.last_side > 0) & ~shortable], "e90", "DB14 prior up, not shortable"),
        sess_stats(ev[ev.last_side < 0], "e90", "DB14 prior down (continuation = short; reversal = long), all"),
        sess_stats(ev[(ev.last_side < 0) & shortable], "e90", "DB14 prior down, etb and not ssr (a continuation short counts)"),
        sess_stats(ev[(ev.last_side < 0) & ~shortable], "e90", "DB14 prior down, not shortable"),
        sess_stats(ev[ev.ssr.astype(bool)], "e90", "DB14 beside: ssr names (either side)"),
    ]
    count("DB14", "descriptive", 7)
    rows.append(sess_stats(ev[(ev.last_rank >= 1) & (ev.last_rank <= 10)], "e90", "DB15 prior move rank 1-10"))
    rows.append(sess_stats(ev[(ev.last_rank >= 11) & (ev.last_rank <= 25)], "e90", "DB15 prior move rank 11-25"))
    count("DB15", "descriptive", 2)
    rows.append(sess_stats(ev[~ev.early_agree], "e90", "DB16 early move does not agree (complement of B12)"))
    rows.append(sess_stats(ev[~ev.early_agree & ~ev.early_zero], "e90", "DB16 beside: early move strictly opposite"))
    count("DB16", "descriptive", 2)
    for r in rows:
        r["avg_R"] = r.get("avg", np.nan) * 4
    save(rows, out, "05_descriptive_cuts.csv")

    # ------------------------------------------------------------------ DB8 ordinary-move control
    # names with CNT5 = 0; side = the larger of their own best up / down move on the event's lag session
    o = u[(u.CNT5 == 0) & u.valid90.astype(bool) & (u.ctrl_n90 > 0)].copy()
    o["x"] = o.adj90 - o.ctrl_adj90
    nk = ev.groupby(["session", "lag_last"]).size().unstack(fill_value=0)
    ord_mean = {}
    ord_n = 0
    for k in range(1, 6):
        b = o[f"bside_{k}"]
        ok = o[f"elig_{k}"].astype(bool) & b.isin([1, -1])
        v = (b * o.x)[ok]
        ord_mean[k] = v.groupby(o.session[ok]).mean()
        ord_n += int(ok.sum())
    om = pd.DataFrame(ord_mean).reindex(nk.index)
    w = nk.reindex(columns=range(1, 6), fill_value=0)
    ordinary = (om.fillna(0).to_numpy() * w.to_numpy()).sum(1) / w.to_numpy().sum(1)
    evm = ev.groupby("session").e90.mean().reindex(nk.index)
    d8 = pd.DataFrame({"session": nk.index, "event": evm.to_numpy(), "ordinary": ordinary})
    d8["diff"] = d8.event - d8.ordinary
    rows = [
        sess_stats(d8, "ordinary", "DB8 ordinary-move names (CNT5 = 0, own larger side on the lag session), excess 90m, lag-weighted like the events", name_sessions=ord_n),
        sess_stats(d8, "diff", "DB8 repeats − ordinary-move names (per-session difference)"),
    ]
    for k in (1,):
        b = o[f"bside_{k}"]
        ok = o[f"elig_{k}"].astype(bool) & b.isin([1, -1])
        t = pd.DataFrame({"session": o.session[ok], "v": (b * o.x)[ok]})
        rows.append(sess_stats(t, "v", "DB8 beside: ordinary names, yesterday's larger side (lag 1 only)"))
        l1 = ev[ev.lag_last == 1].groupby("session").e90.mean()
        dd = pd.DataFrame({"session": l1.index, "v": l1.to_numpy() - t.groupby("session").v.mean().reindex(l1.index).to_numpy()})
        rows.append(sess_stats(dd, "v", "DB8 beside: lag-1 repeats − ordinary names' lag-1 side"))
    count("DB8", "descriptive", len(rows))
    save(rows, out, "06_DB8_ordinary_move_control.csv")

    # ------------------------------------------------------------------ DB12 on CAT95
    x = u[u.REP5_95 & u.elig95.astype(bool) & u.valid90.astype(bool) & (u.ctrl95_n90 > 0)].copy()
    side95 = np.zeros(len(x))
    exact = np.zeros(len(x), bool)
    for k in range(5, 0, -1):
        m = x[f"mem95_{k}"].to_numpy().astype(bool)
        mk = x[f"mem_{k}"].to_numpy().astype(bool)
        s = np.where(mk, x[f"side_{k}"].to_numpy(), x[f"bside_{k}"].to_numpy())
        side95 = np.where(m, s, side95)
        exact = np.where(m, mk, exact)
    x["e95"] = side95 * (x.adj90 - x.ctrl95_adj90)
    x = x[np.abs(side95) == 1]
    rows = [sess_stats(x, "e95", "DB12 B1 on CAT95 ($95M floor; side = CAT75 side where also a CAT75 member, else the name's larger move that day)",
                       share_side_exact=float(exact[np.abs(side95) == 1].mean()))]
    count("DB12", "descriptive")
    save(rows, out, "07_DB12_cat95.csv")

    # ------------------------------------------------------------------ trade forms on B1
    def trade_rows(form):
        r = []
        for side, nm in ((1, "long"), (-1, "short")):
            # T-CONT trades last_side; T-REV the opposite
            ls = side if form == "T-CONT" else -side
            d = ev[ev.last_side == ls]
            p = "tl" if side == 1 else "ts"
            d = d[d[f"{p}_valid"].astype(bool)]
            sets = [("all names", d)]
            if side == -1:
                sets = [("etb and not ssr (counts)", d[d.etb.astype(bool) & ~d.ssr.astype(bool)]), ("all names (beside)", d)]
            for snm, dd in sets:
                for basis, col in (("before costs", f"{p}_gross_R"), ("after LR8", f"{p}_R_lr8"), ("after LR8-strict", f"{p}_R_strict")):
                    s = sess_stats(dd, col, f"{form} {nm}, {snm}", basis=basis)
                    s["stopped_share"] = float(dd[f"{p}_stopped"].mean())
                    s["cost_lr8_R"] = float(dd.cost_lr8_R.mean())
                    s["cost_strict_R"] = float(dd.cost_strict_R.mean())
                    s["cost_lr8_bp"] = float(dd.cost_lr8_bp.median())
                    s["cost_strict_bp"] = float(dd.cost_strict_bp.median())
                    r.append(s)
        return r

    rows = trade_rows("T-CONT") + trade_rows("T-REV")
    count("T-CONT", "trade", 9)
    count("T-REV", "trade", 9)
    save(rows, out, "08_trade_forms.csv")

    # ------------------------------------------------------------------ capture C1
    cat = pd.read_parquet(D / "catalogue_dev.parquet")
    assert cat.split.eq("dev").all()
    cat["session"] = cat.session.astype(str)
    cat = cat[cat.top25.astype(bool)]
    cat = cat.merge(u[["session", "symbol", "REP5", "last_side", "lag_last"]], on=["session", "symbol"], how="left")
    cat["mside"] = np.where(cat.side == "up", 1, -1)
    cat["rep"] = cat.REP5.fillna(False).astype(float)
    cat["rep_cont"] = ((cat.rep > 0) & (cat.mside == cat.last_side)).astype(float)
    cat["rep_rev"] = ((cat.rep > 0) & (cat.mside == -cat.last_side)).astype(float)
    cat["rep1"] = ((cat.rep > 0) & (cat.lag_last == 1)).astype(float)
    g = cat.groupby("session")
    lst = u.groupby("session").REP5.sum()
    c1 = pd.DataFrame({"session": g.size().index, "moves": g.size().to_numpy(), "rep_share": g.rep.mean().to_numpy(),
                       "cont_share": g.rep_cont.mean().to_numpy(), "rev_share": g.rep_rev.mean().to_numpy(),
                       "rep1_share": g.rep1.mean().to_numpy()})
    c1["cont_minus_rev"] = c1.cont_share - c1.rev_share
    c1["list_size"] = lst.reindex(c1.session).to_numpy()
    rows = [
        sess_stats(c1, "rep_share", "C1 share of the day's 50 catalogue moves on REP5 names", level=float(c1.list_size.mean())),
        sess_stats(c1, "cont_share", "C1 ... on REP5 names, move on the prior side (a T-CONT direction)"),
        sess_stats(c1, "rev_share", "C1 ... on REP5 names, move against the prior side (a T-REV direction)"),
        sess_stats(c1, "cont_minus_rev", "C1 continuation share − reversal share of the 50 moves"),
    ]
    # per-event hit rates against the matched controls on the event's side (the chance line)
    ev["hit_same_m_ctrl"] = ev.mover_same - ev.c_mover_same
    ev["hit_opp_m_ctrl"] = ev.mover_opp - ev.c_mover_opp
    ev["hit_same_m_opp"] = ev.mover_same - ev.mover_opp
    ev["c_same_m_opp"] = ev.c_mover_same - ev.c_mover_opp
    rows += [
        sess_stats(ev, "mover_same", "C1 per repeat name: P(mover today on the prior side)"),
        sess_stats(ev, "mover_opp", "C1 per repeat name: P(mover today against the prior side)"),
        sess_stats(ev, "c_mover_same", "C1 matched controls: P(mover on the event's side)"),
        sess_stats(ev, "c_mover_opp", "C1 matched controls: P(mover against the event's side)"),
        sess_stats(ev, "hit_same_m_opp", "C1 repeats: same-side rate − opposite-side rate"),
        sess_stats(ev, "c_same_m_opp", "C1 controls: same-side rate − opposite-side rate (chance line)"),
    ]
    count("C1", "capture", len(rows))
    save(rows, out, "09_capture_C1.csv")

    # ------------------------------------------------------------------ post-hoc (labelled, counted, never finalists)
    rows = [
        sess_stats(ev[~ev.hist_gap.astype(bool)], "e90", "POST-HOC 1: B1 without hist_gap rows (builder's recommendation)"),
        sess_stats(ev[ev.session <= "2025-08-29"], "e90", "POST-HOC 2: B1, DEV-fit sessions (first 100)"),
        sess_stats(ev[ev.session >= "2025-09-09"], "e90", "POST-HOC 2: B1, DEV-score sessions (last 175)"),
    ]
    count("POSTHOC-1 hist_gap", "post-hoc")
    count("POSTHOC-2 DEV halves", "post-hoc", 2)
    for r in rows:
        r["avg_R"] = r.get("avg", np.nan) * 4
    save(rows, out, "10_posthoc.csv")

    kinds = pd.DataFrame(CONFIGS).groupby("kind").agg(configs=("id", "count"), rows=("rows_printed", "sum"))
    print("\n=== configurations scored ===")
    print(kinds.to_string())
    with open(out / "configs.json", "w") as f:
        json.dump({"note": HEAD, "dev_bar_abs_t": DEV_BAR, "configs": CONFIGS,
                   "totals": {k: int(v) for k, v in kinds.configs.items()},
                   "total_configs": int(kinds.configs.sum()), "total_rows_printed": int(kinds.rows.sum())}, f, indent=1)


if __name__ == "__main__":
    main()
