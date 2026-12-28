"""KH-02 ANALYST B (Move Hunt capture) -- DEVELOPMENT block only.  Educational only - not financial advice.

Reads ONLY events_dev / controls_dev / catalogue_dev / pool_dev (never *_holdout*, never the combined files).
Source label of every number: bar study on "2-year history bars" (2026-05-14..09-30) + Alpaca news API stamps.
Engine label of every costed number: "KH-02 bar-return event study with costs" (columns built by build_events.py;
no simulator is written here).

  python3 analyst_b.py placebo   # stage 0: MDE from control-vs-control pairs, before any event mean is printed
  python3 analyst_b.py main      # stage 1: capture (C1, C2), WHO-moves, WHICH-WAY, cuts
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
import pandas as pd

S = "/home/user/kh02-scratch"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "analyst_b")
sys.path.insert(0, "/home/user/MCF-research")
from mcf.analytics.robust import day_t  # noqa: E402

for _f in ("events_dev", "controls_dev", "catalogue_dev", "pool_dev"):
    assert "holdout" not in _f
CONFIGS: list[tuple[str, str]] = []          # (tag, "prereg" | "exploratory")


def cfg(tag: str, kind: str) -> None:
    CONFIGS.append((tag, kind))


def stat(df: pd.DataFrame, col: str) -> dict:
    """n / sessions / avg / per-session avg / w/o best day / w/o top 2 days / best-day share / day-clustered t."""
    d = df[["session", col]].dropna()
    if not len(d):
        return dict(n=0, sessions=0)
    g = d.groupby("session")[col].agg(["sum", "count", "mean"])
    tot, n = g["sum"].sum(), int(g["count"].sum())
    top = g.sort_values("sum", ascending=False)
    wo1 = (tot - top["sum"].iloc[:1].sum()) / max(n - top["count"].iloc[:1].sum(), 1) if len(g) > 1 else np.nan
    wo2 = (tot - top["sum"].iloc[:2].sum()) / max(n - top["count"].iloc[:2].sum(), 1) if len(g) > 2 else np.nan
    share = top["sum"].iloc[0] / tot if tot > 0 else np.nan
    return dict(n=n, sessions=int(len(g)), avg=tot / n, sess_avg=g["mean"].mean(), wo_best=wo1, wo_top2=wo2,
                best_share=share, day_t=day_t(g["mean"].tolist()), sd_sess=g["mean"].std(ddof=1))


def row(label: str, st: dict, **extra) -> dict:
    r = {"row": label}
    r.update(extra)
    r.update(st)
    return r


def show(title: str, rows: list[dict], name: str) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    print("\n### " + title)
    with pd.option_context("display.width", 250, "display.max_columns", 40, "display.float_format", "{:.4f}".format):
        print(df.to_string(index=False))
    os.makedirs(OUT, exist_ok=True)
    df.to_csv(os.path.join(OUT, name + ".csv"), index=False)
    return df


# ------------------------------------------------------------------------------------------------ load
ECOLS = ["session", "symbol", "event_id", "delay", "m_s", "m_d", "m_ent", "p_dec", "atr14", "X", "D", "R", "side",
         "absX", "fresh_share", "dv_terc", "atr_terc", "in_cat", "in_u", "etb", "is_earn", "hclass", "n_ctrl_P",
         "n_ctrl_D14", "cost_strict_bp", "cost_strict_R", "cost_strict_atr", "cost_lr8_bp", "cost_lr8_R",
         "adj_atr_5", "adj_atr_15", "adj_atr_30", "adj_atr_60", "adj_atr_close", "raw_atr_60", "raw_60",
         "fwd90_up_atr", "fwd90_dn_atr", "fwd90_up_min", "fwd90_dn_min", "t1_R_60", "t1_gross_R_60", "t1_stopped_60"]
PCOLS = ["session", "symbol", "m_s", "m_d", "m_ent", "p_dec", "atr14", "X", "side", "absX", "dv_terc", "atr_terc",
         "in_cat", "in_u", "is_earn", "feed_cov", "n_tag_day", "n_tag_to_md", "elig_ctrl", "adj_atr_60",
         "fwd90_up_atr", "fwd90_dn_atr", "fwd90_up_min", "fwd90_dn_min"]
CCOLS = ["session", "symbol", "event_id", "delay", "variant", "ctrl_rank", "m_ent", "p_dec", "atr14", "X", "side",
         "absX", "in_cat", "adj_atr_5", "adj_atr_15", "adj_atr_30", "adj_atr_60", "adj_atr_close", "raw_atr_60",
         "fwd90_up_atr", "fwd90_dn_atr", "fwd90_up_min", "fwd90_dn_min", "t1_R_60", "t1_gross_R_60"]


def load():
    cat = pd.read_parquet(f"{S}/catalogue_dev.parquet")
    thr = {}
    for k, name in ((25, "thr25"), (100, "thr100")):
        t = cat[cat["rank"] == k].pivot(index="session", columns="side", values="move_atr")
        thr[name] = t
    top = cat[cat.top25].copy()
    ev = pd.read_parquet(f"{S}/events_dev.parquet", columns=ECOLS)
    co = pd.read_parquet(f"{S}/controls_dev.parquet", columns=CCOLS)
    return cat, thr, top, ev, co


def add_out(d: pd.DataFrame, thr: dict) -> pd.DataFrame:
    """Forward outcome features shared by events, controls and pool rows."""
    d = d.copy()
    d["who90"] = np.maximum(d.fwd90_up_atr, d.fwd90_dn_atr)
    for name in ("thr25", "thr100"):
        t = thr[name]
        tl = d.session.map(t["long"])
        ts = d.session.map(t["short"])
        up, dn = d.fwd90_up_atr >= tl, d.fwd90_dn_atr >= ts
        k = name[3:]
        d["lab" + k] = (up | dn).astype(float)
        fol = np.where(d.side > 0, up, dn)
        ag = np.where(d.side > 0, dn, up)
        d["labfol" + k] = fol.astype(float)
        d["labag" + k] = ag.astype(float)
    d["fol90"] = np.where(d.side > 0, d.fwd90_up_atr, d.fwd90_dn_atr)
    d["ag90"] = np.where(d.side > 0, d.fwd90_dn_atr, d.fwd90_up_atr)
    d["skew90"] = d.fol90 - d.ag90
    d["abs60"] = d.adj_atr_60.abs()
    d["hit60"] = (d.adj_atr_60 > 0).astype(float)
    return d


def flag_moves(d: pd.DataFrame, top: pd.DataFrame) -> pd.DataFrame:
    """PREREG section 8 C1: join rows (session, symbol, m_ent, p_dec, atr14, side) to that session's top-25 moves.
    flag = entry minute before the extreme AND at least half of the catalogue move still ahead of P_dec."""
    j = d.reset_index().merge(top[["session", "symbol", "side", "move_atr", "m_dec", "m_ext", "ext_px"]]
                              .rename(columns={"side": "mside"}), on=["session", "symbol"], how="inner")
    sg = np.where(j.mside == "long", 1.0, -1.0)
    j["ahead"] = sg * (j.ext_px - j.p_dec) / j.atr14
    j["ahead_share"] = j.ahead / j.move_atr
    j["lead_min"] = j.m_ext - j.m_ent
    j["flag"] = ((j.m_ent < j.m_ext) & (j.ahead >= 0.5 * j.move_atr)).astype(float)
    j["dirmatch"] = (j.side == sg).astype(float)
    return j


# ------------------------------------------------------------------------------------------------ placebo
def placebo():
    cat, thr, top, ev, co = load()
    e0 = ev[(ev.delay == 0) & ~ev.is_earn & (ev.absX >= 0.10) & (ev.n_ctrl_P >= 2)]
    c = add_out(co[(co.delay == 0) & (co.variant == "P") & co.event_id.isin(e0.event_id)], thr)
    cols = ["adj_atr_60", "who90", "lab25", "lab100", "skew90"]
    a = c[c.ctrl_rank == 1].set_index("event_id")[cols + ["session"]]
    b = c[c.ctrl_rank > 1].groupby("event_id")[cols].mean()
    d = a[cols] - b.loc[a.index, cols]
    d["session"] = a["session"]
    T = d.session.nunique()
    costs = ev[(ev.delay == 0) & ~ev.is_earn & (ev.absX >= 0.10) & (ev.n_ctrl_P >= 1)]
    med_cost_atr, med_cost_bp, med_cost_R = (costs.cost_strict_atr.median(), costs.cost_strict_bp.median(),
                                             costs.cost_strict_R.median())
    px_atr_med = (costs.p_dec / costs.atr14).median()
    rows = []
    for col in cols:
        st = stat(d, col)
        mde = 2.49 * st["sd_sess"] / math.sqrt(T)
        rows.append(dict(stat=col, placebo_pairs=st["n"], sessions=T, placebo_sess_avg=st["sess_avg"],
                         placebo_day_t=st["day_t"], sd_sess=st["sd_sess"], mde=mde))
    df = show("Placebo (control rank 1 vs mean of its other controls), |X|>=0.10 non-earnings, DEV", rows,
              "placebo_mde")
    m = df.set_index("stat").loc["adj_atr_60", "mde"]
    print(f"\nMDE P0 excess (adj, ATR): {m:.4f} ATR = {m / px_atr_med * 1e4:.1f} bp at the median price/ATR "
          f"({px_atr_med:.1f}) = {m / 0.25:.3f} R")
    print(f"LR8-strict round trip, median over P0 events: {med_cost_bp:.2f} bp = {med_cost_R:.4f} R = "
          f"{med_cost_atr:.4f} ATR ; MDE / cost = {m / med_cost_atr:.2f}"
          f" -> {'UNDERPOWERED (MDE > 2 x cost)' if m > 2 * med_cost_atr else 'cost-size excess visible'}")
    json.dump(dict(T=T, mde_adj_atr_60=m, mde_bp=m / px_atr_med * 1e4, mde_R=m / 0.25, cost_strict_bp=med_cost_bp,
                   cost_strict_R=med_cost_R, cost_strict_atr=med_cost_atr,
                   cost_lr8_bp=costs.cost_lr8_bp.median(), cost_lr8_R=costs.cost_lr8_R.median()),
              open(os.path.join(OUT, "placebo_mde.json"), "w"), indent=1)


# ------------------------------------------------------------------------------------------------ main
def main():
    cat, thr, top, ev, co = load()
    pool = pd.read_parquet(f"{S}/pool_dev.parquet", columns=PCOLS)
    sessions = sorted(ev.session.unique())
    T = len(sessions)
    print("DEV scored sessions:", T, sessions[0], sessions[-1])

    ev = add_out(ev[(ev.delay == 0) & ~ev.is_earn], thr).reset_index(drop=True)
    pool = add_out(pool, thr)
    coP = add_out(co[(co.delay == 0) & (co.variant == "P")], thr)
    coD = add_out(co[(co.delay == 0) & (co.variant == "D14")], thr)
    ev["size"] = pd.cut(ev.absX, [0, 0.05, 0.10, 0.20, 99], right=False,
                        labels=["<0.05", "0.05-0.10", "0.10-0.20", ">=0.20"]).astype(str)
    ev["batch"] = np.select([ev.m_s < 90, ev.m_s < 120, ev.m_s < 270], ["10:00-10:59", "11:00-11:29",
                                                                         "11:30-13:59"], "14:00+")
    ev["big"] = ev.absX >= 0.10
    ev["hard"] = ev.hclass.isin(["EARN", "MNA", "OFFER", "FDA", "LEGAL", "DEAL"])

    # ---- base pools (same window as each event)
    pool["base_cat"] = pool.in_cat & (pool.n_tag_day == 0) & pool.feed_cov & ~pool.is_earn      # PREREG base
    pool["base_u"] = pool.base_cat & pool.elig_ctrl                                           # same universe as events
    OUTC = ["who90", "lab25", "lab100", "abs60"]
    wkey = ["session", "m_s", "m_d"]
    bc = pool[pool.base_cat].groupby(wkey)[OUTC].mean().add_prefix("bc_")
    bu = pool[pool.base_u].groupby(wkey + ["dv_terc", "atr_terc"])[OUTC].mean().add_prefix("bu_")
    ev = ev.merge(bc, left_on=wkey, right_index=True, how="left")
    ev = ev.merge(bu, left_on=wkey + ["dv_terc", "atr_terc"], right_index=True, how="left")
    CO = ["who90", "lab25", "lab100", "abs60", "adj_atr_5", "adj_atr_15", "adj_atr_30", "adj_atr_60",
          "adj_atr_close", "raw_atr_60", "skew90", "hit60", "labfol25", "labag25", "t1_R_60", "t1_gross_R_60",
          "fol90", "ag90"]
    ev = ev.merge(coP.groupby("event_id")[CO].mean().add_prefix("cP_"), left_on="event_id", right_index=True,
                  how="left")
    ev = ev.merge(coD.groupby("event_id")[["who90", "lab25", "adj_atr_60"]].mean().add_prefix("cD_"),
                  left_on="event_id", right_index=True, how="left")
    for c in OUTC:
        ev["x_bc_" + c] = ev[c] - ev["bc_" + c]
        ev["x_bu_" + c] = ev[c] - ev["bu_" + c]
    for c in CO:
        ev["x_cP_" + c] = ev[c] - ev["cP_" + c]
    for c in ("who90", "lab25", "adj_atr_60"):
        ev["x_cD_" + c] = ev[c] - ev["cD_" + c]
    evc = ev[ev.in_cat]
    print("non-earnings first-headline events:", len(ev), "in catalogue universe:", len(evc),
          "| |X|>=0.10:", int(ev.big.sum()), "with P control:", int((ev.big & (ev.n_ctrl_P > 0)).sum()))

    # =========================================================================================== C1 recall
    cfg("C1 recall (flagged of 50, any |X| + direction-matched |X|>=0.10)", "prereg")
    topn = top.groupby("session").size()
    assert (topn.reindex(sessions) == 50).all()
    top = top[top.session.isin(sessions)]
    fe = flag_moves(ev[["session", "symbol", "m_ent", "p_dec", "atr14", "side", "absX", "hclass", "batch", "size",
                        "big", "event_id", "m_s", "m_d"]], top)
    # base: expected flagged moves if the session's events sat on random no-news names at the same windows
    pj = flag_moves(pool.loc[pool.base_cat | pool.base_u, ["session", "symbol", "m_ent", "p_dec", "atr14", "side",
                                                            "absX", "m_s", "m_d", "base_cat", "base_u"]], top)
    pj["flag_dir"] = pj.flag * pj.dirmatch * (pj.absX >= 0.10)
    nb = pool.groupby(wkey).agg(nb_cat=("base_cat", "sum"), nb_u=("base_u", "sum"),
                                nb_cat_big=("base_cat", lambda s: 0), nb_u_big=("base_u", lambda s: 0))
    big = pool.absX >= 0.10
    nb["nb_cat_big"] = pool[pool.base_cat & big].groupby(wkey).size().reindex(nb.index).fillna(0)
    nb["nb_u_big"] = pool[pool.base_u & big].groupby(wkey).size().reindex(nb.index).fillna(0)
    for k in ("cat", "u"):
        s = pj[pj["base_" + k]].groupby(wkey)
        nb["f_" + k] = s.flag.sum().reindex(nb.index).fillna(0) / nb["nb_" + k]
        nb["fd_" + k] = (s.flag_dir.sum().reindex(nb.index).fillna(0) / nb["nb_" + k + "_big"]).fillna(0)
    ev = ev.merge(nb[["f_cat", "f_u", "fd_cat", "fd_u"]], left_on=wkey, right_index=True, how="left")
    fe["flag_dir"] = fe.flag * fe.dirmatch * fe.big
    ev["c1_flag"] = fe.groupby("index").flag.sum().reindex(ev.index).fillna(0)
    ev["c1_flag_dir"] = fe.groupby("index").flag_dir.sum().reindex(ev.index).fillna(0)
    ev["c1_any"] = ev.index.isin(fe["index"]).astype(float)       # symbol is a top-25 mover at all that day
    # matched-control version
    cj = flag_moves(coP[["session", "symbol", "m_ent", "p_dec", "atr14", "side", "absX", "event_id"]], top)
    cj["flag_dir"] = cj.flag * cj.dirmatch
    ncp = coP.groupby("event_id").size()
    ev["cP_c1_flag"] = (cj.groupby("event_id").flag.sum().reindex(ev.event_id).fillna(0).to_numpy()
                        / ncp.reindex(ev.event_id).to_numpy())
    ev["cP_c1_flag_dir"] = (cj.groupby("event_id").flag_dir.sum().reindex(ev.event_id).fillna(0).to_numpy()
                            / ncp.reindex(ev.event_id).to_numpy())

    def per_session(d, col):
        return d.groupby("session")[col].sum().reindex(sessions).fillna(0)

    evc = ev[ev.in_cat]
    rows = []
    for label, d, fc, bcols in (
            ("any |X|, any class", evc, "c1_flag", ("f_cat", "f_u")),
            ("direction-matched, |X|>=0.10", evc[evc.big], "c1_flag_dir", ("fd_cat", "fd_u"))):
        f = per_session(d, fc)
        r = dict(row=label, sessions=T, events_per_session=len(d) / T, flagged_per_session=f.mean(),
                 flagged_total=int(f.sum()), recall_of_50=f.mean() / 50, sessions_with_any=int((f > 0).sum()),
                 best_day_flagged=int(f.max()))
        for b in bcols:
            x = per_session(d, b)
            diff = f - x
            r["expected_" + b] = x.mean()
            r["lift_" + b] = f.sum() / x.sum() if x.sum() > 0 else np.nan
            r["diff_day_t_" + b] = day_t(diff.tolist())
        rows.append(r)
    # matched-control comparison on events with a control
    for label, d, fc in (("any |X| with P control vs matched controls", evc[evc.n_ctrl_P > 0], "c1_flag"),
                         ("dir-matched |X|>=0.10 with P control vs matched controls",
                          evc[evc.big & (evc.n_ctrl_P > 0)], "c1_flag_dir")):
        f, x = per_session(d, fc), per_session(d, "cP_" + fc)
        rows.append(dict(row=label, sessions=T, events_per_session=len(d) / T, flagged_per_session=f.mean(),
                         flagged_total=int(f.sum()), recall_of_50=f.mean() / 50,
                         sessions_with_any=int((f > 0).sum()), best_day_flagged=int(f.max()),
                         expected_ctrl=x.mean(), lift_ctrl=f.sum() / x.sum() if x.sum() > 0 else np.nan,
                         diff_day_t_ctrl=day_t((f - x).tolist())))
    show("C1 RECALL: catalogue moves (50 per session) flagged by a first headline before the bulk of the move",
         rows, "c1_recall")

    # ceiling: where do the 50 moves sit?
    first_md = ev.groupby("session").m_ent.min()
    top = top.assign(first_md=top.session.map(first_md))
    symnews = pool.sort_values("m_d").drop_duplicates(["session", "symbol"])[
        ["session", "symbol", "in_u", "in_cat", "n_tag_day", "n_tag_to_md", "is_earn", "feed_cov"]]
    tj = top.merge(symnews, on=["session", "symbol"], how="left")
    tj["has_event"] = tj.set_index(["session", "symbol"]).index.isin(ev.set_index(["session", "symbol"]).index)
    fl = fe[fe.flag > 0][["session", "symbol", "mside"]].drop_duplicates()
    tj["flagged"] = tj.set_index(["session", "symbol", "side"]).index.isin(
        fl.set_index(["session", "symbol", "mside"]).index)
    ceil_rows = [
        dict(row="all catalogue moves", per_session=len(tj) / T),
        dict(row="extreme before the first decision minute of the session", per_session=(tj.m_ext <= tj.first_md).sum() / T),
        dict(row="best decision time before 10:30 (m_dec < 60)", per_session=(tj.m_dec < 60).sum() / T),
        dict(row="best decision time 14:00 or later (m_dec >= 270)", per_session=(tj.m_dec >= 270).sum() / T),
        dict(row="extreme at 14:03 or later (m_ext >= 273)", per_session=(tj.m_ext >= 273).sum() / T),
        dict(row="symbol in the event universe U that session", per_session=tj.in_u.fillna(False).sum() / T),
        dict(row="earnings symbol-session", per_session=tj.is_earn.fillna(False).sum() / T),
        dict(row="any item tagged prev 16:00 -> 16:00 (any hour)", per_session=(tj.n_tag_day.fillna(0) > 0).sum() / T),
        dict(row="item tagged before the session's first event window", per_session=(tj.n_tag_to_md.fillna(0) > 0).sum() / T),
        dict(row="symbol has a first-headline event (non-earnings)", per_session=tj.has_event.sum() / T),
        dict(row="... flagged (event before the bulk of the move)", per_session=tj.flagged.sum() / T),
    ]
    show("C1 ceiling: where the 50 catalogue moves per session sit (counts per session)", ceil_rows, "c1_ceiling")
    # news incidence regardless of timing (descriptive; includes moves that came before the headline)
    sn = symnews[symnews.in_cat & ~symnews.is_earn].copy()
    sn["top"] = sn.set_index(["session", "symbol"]).index.isin(top.set_index(["session", "symbol"]).index)
    sn["grp"] = np.select([sn.n_tag_day == 0, sn.n_tag_to_md > 0], ["no item that day", "item before first window"],
                          "first item mid-session")
    inc = sn.groupby("grp").agg(symbol_sessions=("top", "size"), top25_share=("top", "mean")).reset_index()
    show("Top-25 membership by news status (catalogue universe, non-earnings; timing ignored)",
         inc.to_dict("records"), "c1_incidence")

    # lead for event-move pairs
    fe2 = fe.copy()
    fe2["where"] = np.select([fe2.m_ent >= fe2.m_ext, fe2.m_ent < fe2.m_dec], ["after the extreme",
                                                                               "before the best decision time"],
                             "between best decision and extreme")
    lead_rows = []
    for w, g in fe2.groupby("where"):
        lead_rows.append(dict(row=w, pairs=len(g), share=len(g) / len(fe2), flagged=int(g.flag.sum()),
                              median_ahead_share=g.ahead_share.median(), median_lead_min=g.lead_min.median(),
                              dir_match_share_bigX=g[g.big].dirmatch.mean(), n_bigX=int(g.big.sum())))
    g = fe2[fe2.flag > 0]
    lead_rows.append(dict(row="FLAGGED pairs", pairs=len(g), share=len(g) / len(fe2), flagged=len(g),
                          median_ahead_share=g.ahead_share.median(), median_lead_min=g.lead_min.median(),
                          dir_match_share_bigX=g[g.big].dirmatch.mean(), n_bigX=int(g.big.sum())))
    show("Lead: events on symbols that are a top-25 move that day (event x move pairs)", lead_rows, "c1_lead")
    q = g.lead_min.quantile([.1, .25, .5, .75, .9]).round(0).to_dict()
    q2 = g.ahead_share.quantile([.1, .25, .5, .75, .9]).round(2).to_dict()
    print("flagged pairs lead minutes quantiles:", q, "| share of move still ahead:", q2)
    print("flagged pairs by batch:", g.batch.value_counts().to_dict(), "| by class:", g.hclass.value_counts().to_dict(),
          "| by size:", g["size"].value_counts().to_dict())
    print("flagged: sessions", g.session.nunique(), "symbols", g.symbol.nunique(), "top session share",
          g.session.value_counts().iloc[0] / len(g))
    json.dump(dict(lead_q=q, ahead_q=q2), open(os.path.join(OUT, "c1_lead_q.json"), "w"))

    # =========================================================================================== C2 precision
    cfg("C2 precision (label thr25, headline-only and |X|>=0.10)", "prereg")
    cfg("C2 label at the 100th-ranked move (thr100)", "exploratory")
    cfg("C2 base = same-universe, same dv/ATR tercile no-news names", "exploratory")

    def prec_rows(d, label, lab="lab25"):
        out = []
        st = stat(d, lab)
        for base, nm in (("bc_", "catalogue-universe no-news"), ("bu_", "U no-news, same dv/ATR tercile"),
                         ("cP_", "matched controls P")):
            dd = d.dropna(subset=[base + lab])
            sx = stat(dd, "x_" + base + lab)
            p, b = dd[lab].mean(), dd[base + lab].mean()
            gs = dd.groupby("session")[[lab, base + lab]].mean()
            ok = gs[base + lab] > 0
            out.append(dict(row=label, label=lab, base=nm, n=sx["n"], sessions=sx["sessions"], precision=p,
                            base_rate=b, lift=p / b if b > 0 else np.nan,
                            sess_lift_mean=(gs[lab][ok] / gs[base + lab][ok]).mean(),
                            diff=sx["avg"], diff_sess_avg=sx["sess_avg"], diff_wo_best=sx["wo_best"],
                            diff_wo_top2=sx["wo_top2"], best_share=sx["best_share"], day_t=sx["day_t"]))
        return out

    rows = []
    for lab in ("lab25", "lab100"):
        rows += prec_rows(evc, "all events", lab)
        rows += prec_rows(evc[~evc.big], "headline only |X|<0.10", lab)
        rows += prec_rows(evc[evc.big], "|X|>=0.10", lab)
    show("C2 PRECISION: share of events followed by a catalogue-size 90-minute move (either side) vs base rates",
         rows, "c2_precision")

    # ------------------------------------------------------------ same-time movers (exploratory, post-hoc label)
    # "Big movers measured from the decision time onward": at each event window the 25 largest forward 90-minute
    # up-moves and the 25 largest down-moves among ALL catalogue-universe names at that same decision minute.
    cfg("C2w same-time movers: top 25 up + top 25 down forward-90 moves per event window", "exploratory")
    pw = pool[pool.in_cat & np.isfinite(pool.fwd90_up_atr) & np.isfinite(pool.fwd90_dn_atr)]
    thw = pw.groupby(wkey).agg(tu=("fwd90_up_atr", lambda s: s.nlargest(25).iloc[-1]),
                               td=("fwd90_dn_atr", lambda s: s.nlargest(25).iloc[-1]), n_w=("symbol", "size"))

    def labw(d):
        t = d[wkey].merge(thw, left_on=wkey, right_index=True, how="left")
        up, dn = d.fwd90_up_atr.to_numpy() >= t.tu.to_numpy(), d.fwd90_dn_atr.to_numpy() >= t.td.to_numpy()
        return (up | dn).astype(float), np.where(d.side > 0, up, dn).astype(float), np.where(d.side > 0, dn, up).astype(float)

    pool["labw"], pool["labw_fol"], pool["labw_ag"] = labw(pool)
    ev["labw"], ev["labw_fol"], ev["labw_ag"] = labw(ev)
    ck = coP.merge(ev[["event_id", "m_s", "m_d"]], on="event_id", how="left")
    ck["labw"], ck["labw_fol"], ck["labw_ag"] = labw(ck)
    LW = ["labw", "labw_fol", "labw_ag"]
    ev = ev.merge(pool[pool.base_cat].groupby(wkey)[LW].mean().add_prefix("bc_"), left_on=wkey, right_index=True,
                  how="left")
    ev = ev.merge(pool[pool.base_u].groupby(wkey + ["dv_terc", "atr_terc"])[LW].mean().add_prefix("bu_"),
                  left_on=wkey + ["dv_terc", "atr_terc"], right_index=True, how="left")
    ev = ev.merge(ck.groupby("event_id")[LW].mean().add_prefix("cP_"), left_on="event_id", right_index=True,
                  how="left")
    for c in LW:
        for b in ("bc_", "bu_", "cP_"):
            ev["x_" + b + c] = ev[c] - ev[b + c]
    evc = ev[ev.in_cat]
    rows = []
    for label, d in (("all events", evc), ("headline only |X|<0.10", evc[~evc.big]), ("|X|>=0.10", evc[evc.big]),
                     ("|X|>=0.20", evc[evc.absX >= 0.20])):
        rows += prec_rows(d, label, "labw")
    for label, d in (("|X|>=0.10: mover WITH X", evc[evc.big]), ("|X|>=0.20: mover WITH X", evc[evc.absX >= 0.20])):
        rows += prec_rows(d, label, "labw_fol")
    for label, d in (("|X|>=0.10: mover AGAINST X", evc[evc.big]), ("|X|>=0.20: mover AGAINST X", evc[evc.absX >= 0.20])):
        rows += prec_rows(d, label, "labw_ag")
    show("C2w SAME-TIME MOVERS (exploratory): share of events among the 50 biggest forward-90 movers of their own "
         "decision minute vs base rates", rows, "c2w_same_time")
    # recall of the same-time movers
    wm = pool[pool.in_cat & (pool.labw > 0)].merge(
        ev.loc[ev.in_cat, ["session", "symbol", "m_s", "m_d", "big"]].assign(is_ev=1.0),
        on=["session", "symbol", "m_s", "m_d"], how="left")
    wm["is_ev"] = wm.is_ev.fillna(0)
    nev = evc.groupby(wkey).size().rename("n_ev")
    wsum = wm.groupby(wkey).agg(movers=("symbol", "size"), flagged=("is_ev", "sum")).join(nev).join(thw.n_w)
    wsum = wsum.fillna(0).reset_index()
    wsum["batch"] = np.select([wsum.m_s < 90, wsum.m_s < 120, wsum.m_s < 270], ["10:00-10:59", "11:00-11:29",
                                                                                 "11:30-13:59"], "14:00+")
    rr = []
    for b, g in list(wsum.groupby("batch")) + [("ALL windows", wsum)]:
        rr.append(dict(batch=b, windows=len(g), sessions=g.session.nunique(), movers_per_window=g.movers.mean(),
                       events_per_window=g.n_ev.mean(), event_share_of_names=g.n_ev.sum() / g.n_w.sum(),
                       movers_flagged=int(g.flagged.sum()), recall=g.flagged.sum() / g.movers.sum(),
                       recall_over_event_share=(g.flagged.sum() / g.movers.sum()) / (g.n_ev.sum() / g.n_w.sum())))
    show("C2w recall: of each window's same-time movers, share that are that window's headline names", rr,
         "c2w_recall")
    # news incidence among the day catalogue with day-clustered t (timing ignored)
    sn2 = symnews[symnews.in_cat].copy()
    sn2["top"] = sn2.set_index(["session", "symbol"]).index.isin(top.set_index(["session", "symbol"]).index)
    sn2["pre"] = (sn2.n_tag_to_md > 0)
    sn2["mid"] = (sn2.n_tag_day > 0) & ~sn2.pre
    rr = []
    for label, d in (("non-earnings names", sn2[~sn2.is_earn]), ("all names incl. earnings", sn2)):
        for k, nm in (("pre", "item before the first event window (overnight / pre-market / first hour)"),
                      ("mid", "first item later that day")):
            g = d.groupby("session").apply(lambda x: pd.Series(dict(
                a=x.loc[x.top, k].mean(), b=x.loc[~x.top, k].mean(), movers=x.top.sum(),
                hit=x.loc[x[k], "top"].mean(), base=x.loc[x.n_tag_day == 0, "top"].mean())), include_groups=False)
            rr.append(dict(row=label, news=nm, sessions=len(g), movers_per_session=g.movers.mean(),
                           share_of_movers_with_it=g.a.mean(), share_of_other_names_with_it=g.b.mean(),
                           day_t_diff=day_t((g.a - g.b).tolist()), top25_rate_if_news=g.hit.mean(),
                           top25_rate_no_item=g.base.mean(), day_t_rate_diff=day_t((g.hit - g.base).dropna().tolist())))
    show("Day-catalogue names by news status, per-session (timing vs the move ignored)", rr, "c1_incidence_t")

    # =========================================================================================== WHO moves
    cfg("WHO: 90-min max move (either side) vs matched controls P, |X|>=0.10", "exploratory")
    cfg("WHO: same, headline-only |X|<0.10", "exploratory")
    cfg("WHO: vs volume-matched controls D14", "exploratory")
    cfg("WHO: |adj 60-min move| variant", "exploratory")
    cfg("WHO: vs unconditional no-news base (not matched on X)", "exploratory")
    rows = []
    for label, d in (("all events", ev), ("headline only |X|<0.10", ev[~ev.big]), ("|X|>=0.10", ev[ev.big]),
                     ("|X|>=0.20", ev[ev.absX >= 0.20])):
        for col, nm in (("x_cP_who90", "who90 - matched controls P"), ("x_cD_who90", "who90 - volume-matched D14"),
                        ("x_cP_abs60", "|adj60| - matched controls P"),
                        ("x_bu_who90", "who90 - U no-news same tercile (X not matched)"),
                        ("x_bc_who90", "who90 - catalogue-universe no-news (X not matched)")):
            dd = d.dropna(subset=[col])
            lvl = col.replace("x_cP_", "").replace("x_cD_", "").replace("x_bu_", "").replace("x_bc_", "")
            rows.append(row(label, stat(dd, col), stat=nm, event_level=dd[lvl].mean()))
    show("WHO-MOVES: remaining absolute move after the decision, event minus reference (ATR units, before costs)",
         rows, "who")

    # =========================================================================================== WHICH WAY
    cfg("P0 (ALL, |X|>=0.10, 60 min excess)", "prereg")
    cfg("D13 headline-only excess", "prereg")
    cfg("D9 5-minute horizon at P0", "prereg")
    cfg("WHICH-WAY: hit rate / path skew / label side variants", "exploratory")
    cfg("WHICH-WAY: post-stamp reaction sign (R) instead of X", "exploratory")
    m = ev[ev.n_ctrl_P > 0]
    rows = []
    for label, d in (("P0: |X|>=0.10 (ALL)", m[m.big]), ("|X|>=0.20", m[m.absX >= 0.20]),
                     ("D13 headline only |X|<0.10", m[~m.big])):
        for col, nm in (("x_cP_adj_atr_60", "excess adj 60m (ATR)"), ("adj_atr_60", "event own adj 60m (ATR)"),
                        ("cP_adj_atr_60", "controls adj 60m (ATR)"), ("x_cP_hit60", "hit-rate excess (adj60>0)"),
                        ("x_cP_skew90", "path skew excess (follow - against 90m, ATR)"),
                        ("x_cP_labfol25", "catalogue-size move WITH X, excess"),
                        ("x_cP_labag25", "catalogue-size move AGAINST X, excess")):
            rows.append(row(label, stat(d, col), stat=nm))
    d = m[m.big]
    for h in ("5", "15", "30", "close"):
        rows.append(row("P0 size, other horizon " + h, stat(d, "x_cP_adj_atr_" + h), stat="excess adj (ATR)"))
    show("WHICH-WAY: does the sign of the batch-window move X predict the sign of what follows?", rows, "whichway")
    d = m[m.big]
    print("P0 hit rate event / controls:", d.hit60.mean(), d.cP_hit60.mean(),
          "| label-1 events: share with the big side = sign(X):",
          d[d.lab25 > 0].labfol25.mean(), "n", int((d.lab25 > 0).sum()),
          "| controls:", (d.cP_labfol25.sum() / (d.cP_labfol25.sum() + d.cP_labag25.sum())))
    # reaction sign R (post-stamp part) as the direction, exploratory
    r = m[(m.R.abs() >= 0.05)].copy()
    r["r_follow60"] = np.sign(r.R) * r.side * r.adj_atr_60
    rr = [row("events with |R| >= 0.05 ATR: adj 60m signed by the post-stamp reaction R (no control)",
              stat(r, "r_follow60"), stat="own carry (ATR)"),
          row("... R and pre-stamp drift D agree", stat(r[np.sign(r.R) == np.sign(r.D)], "r_follow60"),
              stat="own carry (ATR)"),
          row("... R against D", stat(r[np.sign(r.R) != np.sign(r.D)], "r_follow60"), stat="own carry (ATR)")]
    show("WHICH-WAY exploratory: post-stamp reaction sign", rr, "whichway_R")

    # =========================================================================================== cuts
    cuts = [("class", "hclass", sorted(ev.hclass.unique())), ("batch", "batch", sorted(ev.batch.unique())),
            ("size", "size", ["<0.05", "0.05-0.10", "0.10-0.20", ">=0.20"])]
    ncell = 0
    rows_p, rows_w, rows_d, rows_s = [], [], [], []
    for cname, col, vals in cuts:
        for v in vals + (["HARD (EARN/MNA/OFFER/FDA/LEGAL/DEAL)"] if cname == "class" else []):
            d = ev[ev.hard] if v.startswith("HARD") else ev[ev[col] == v]
            dc = d[d.in_cat]
            ncell += 1
            sx = stat(dc.dropna(subset=["bc_lab25"]), "x_bc_lab25")
            p, b = dc.lab25.mean(), dc.bc_lab25.mean()
            f = int(dc.c1_flag.sum())
            xf = dc.f_cat.sum()
            sw = stat(dc.dropna(subset=["bc_labw"]), "x_bc_labw")
            rows_s.append(row(v, sw, cut=cname, precision=dc.labw.mean(), base_rate=dc.bc_labw.mean(),
                              lift=dc.labw.mean() / dc.bc_labw.mean(),
                              vs_ctrl_diff=dc.x_cP_labw.mean(),
                              vs_ctrl_day_t=stat(dc.dropna(subset=["x_cP_labw"]), "x_cP_labw").get("day_t")))
            rows_p.append(dict(cut=cname, value=v, n=sx["n"], sessions=sx["sessions"], c1_flagged=f,
                               c1_expected=xf, c1_lift=f / xf if xf > 0 else np.nan, precision=p, base_rate=b,
                               lift=p / b if b > 0 else np.nan, diff=sx["avg"], diff_wo_best=sx["wo_best"],
                               diff_wo_top2=sx["wo_top2"], best_share=sx["best_share"], day_t=sx["day_t"]))
            dm = d[d.n_ctrl_P > 0]
            rows_w.append(row(v, stat(dm, "x_cP_who90"), cut=cname, event_level=dm.who90.mean(),
                              ctrl_level=dm.cP_who90.mean()))
            dmb = dm if cname == "size" else dm[dm.big]
            rows_d.append(row(v, stat(dmb, "x_cP_adj_atr_60"), cut=cname, own_adj60=dmb.adj_atr_60.mean()))
    cfg(f"cuts by class / batch / size: {ncell} cells x 4 statistics (day-catalogue precision, same-time precision, WHO, WHICH-WAY); the 8 class "
        f"cells of WHICH-WAY are PREREG D1-D8", "exploratory")
    show("CUTS - capture precision (label thr25 vs catalogue-universe no-news base) and C1 flags", rows_p,
         "cuts_precision")
    show("CUTS - same-time movers (labw: top 25 up / 25 down of the event's own decision minute) vs "
         "catalogue-universe no-news base; last columns vs matched controls P", rows_s, "cuts_same_time")
    show("CUTS - WHO (who90 minus matched controls P, all |X|)", rows_w, "cuts_who")
    show("CUTS - WHICH-WAY (excess adj 60m vs matched controls P; class and batch cuts at |X|>=0.10)", rows_d,
         "cuts_whichway")

    # =========================================================================================== T1
    cfg("T1 (60-minute time exit) on P0 events", "prereg")
    cfg("T1 on headline-only events / on the |X|>=0.20 bucket / long-short", "exploratory")
    rows = []
    pm = ev[(ev.n_ctrl_P > 0)]
    for label, d in (("P0 events |X|>=0.10 (follow X)", pm[pm.big]), ("|X|>=0.20", pm[pm.absX >= 0.20]),
                     ("headline only |X|<0.10 (follow X)", pm[~pm.big]),
                     ("P0 long", pm[pm.big & (pm.side > 0)]), ("P0 short", pm[pm.big & (pm.side < 0)]),
                     ("P0 short, ETB names", pm[pm.big & (pm.side < 0) & pm.etb.astype(bool)])):
        for col, nm in (("t1_R_60", "T1 net R (LR8-strict)"), ("t1_gross_R_60", "T1 gross R"),
                        ("cP_t1_R_60", "matched controls T1 net R")):
            rows.append(row(label, stat(d, col), stat=nm, stopped=d.t1_stopped_60.mean(),
                            cost_R=d.cost_strict_R.median(), cost_bp=d.cost_strict_bp.median()))
    show("T1 trade form (engine: KH-02 bar-return event study with costs; 1R = 0.25 x ATR14; LR8-strict)", rows,
         "t1")
    # hindsight split, NOT tradable
    d = pm[pm.big]
    print("HINDSIGHT (not tradable): T1 net R on P0 events that DID become a catalogue-size move:",
          d[d.lab25 > 0].t1_R_60.mean(), "n", int((d.lab25 > 0).sum()), "| others:", d[d.lab25 == 0].t1_R_60.mean())

    kinds = pd.Series([k for _, k in CONFIGS]).value_counts().to_dict()
    json.dump(dict(configs=CONFIGS, counts=kinds, cut_cells=ncell), open(os.path.join(OUT, "configs.json"), "w"),
              indent=1)
    print("\nCONFIGS:", kinds, "cut cells:", ncell)
    for t, k in CONFIGS:
        print("  -", k, "|", t)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    {"placebo": placebo, "main": main}[sys.argv[1]]()
