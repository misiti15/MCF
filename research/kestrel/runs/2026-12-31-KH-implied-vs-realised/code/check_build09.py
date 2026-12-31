# Educational only — not financial advice
"""Educational only — not financial advice

KH-09 build checks and counts (PREREG.md sections 7, 8).  Prints and writes COUNTS, shares of missing data and
numerical differences only: never a mean of a move, a realised / implied ratio, a recall or a P&L.

  --only counts     coverage funnel, drop reasons, INFRA floors          -> build/build_counts.json, coverage csv
  --only structure  look-ahead stamps, entries >= 09:51, contract sanity, cost equality, locked block
  --only indep      20 implied moves recomputed with separate code (math + scipy.optimize.brentq)
  --only stamps     bar-stamp convention on one EDT and one EST session (Alpaca GET: bars + trades, ~8 requests)
  --only seam       bars starting at or after 09:50 removed on 12 sessions: every 09:50 fact and implied move
                    must be identical
Results are merged into build/check_build.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import asm_kh09 as A  # noqa: E402
import opt_kh09 as O  # noqa: E402

RUN = os.path.abspath(os.path.join(HERE, ".."))
log = O.log


def merge_json(path: str, d: dict) -> None:
    cur = json.load(open(path)) if os.path.exists(path) else {}
    cur.update(d)
    json.dump(cur, open(path, "w"), indent=1, default=str)


def blk(df: pd.DataFrame) -> pd.Series:
    return pd.Series(np.where(df.split == "holdout", "HOLDOUT", np.where(
        df.split == "dev", "DEV-" + df.dev_part.fillna("").astype(str), df.split)), index=df.index)


# ----------------------------------------------------------------------------------------------------------
def counts(out: str) -> None:
    u = pd.read_parquet(os.path.join(out, "universe09.parquet"),
                        columns=["session", "symbol", "split", "dev_part", "tier", "rank", "flag", "unflag", "cand",
                                 "has_contract", "valid", "optv", "reason", "D", "D_bucket", "n_ctrl_main",
                                 "n_ctrl_alt", "tradable", "list", "hist_gap", "im_rel", "sig_prev", "valid_vw",
                                 "lev_inv", "common", "earn_today", "earn_to_exp", "n_optv"])
    d = pd.read_parquet(os.path.join(out, "opt09.parquet"))
    t = pd.read_parquet(os.path.join(out, "trades09.parquet"))
    o = pd.read_parquet(os.path.join(out, "outcomes09.parquet"), columns=["session", "symbol", "y", "s_close", "in_E950"])
    st = pd.read_csv(os.path.join(out, "sessions.csv"))
    u["block"] = blk(u)
    t["block"] = blk(t)
    res = {}
    # sessions with option bars
    have = set(d.session.unique())
    sb = st[st.good & (st.session >= O.FIRST_OPT)].copy()
    sb["block2"] = np.where(sb.block == "holdout", "HOLDOUT", np.where(sb.block == "dev", "DEV-" + sb.dev_part.fillna(""), sb.block))
    sb["has_opt"] = sb.session.isin(have)
    res["sessions_with_option_bars"] = {k: {"good": int(len(g)), "with_option_bars": int(g.has_opt.sum())}
                                        for k, g in sb.groupby("block2")}
    res["sessions_with_option_bars_holdout_by_tier"] = sb[sb.block == "holdout"].groupby("tier").has_opt.sum().astype(int).to_dict()
    # ---- funnel of the flagged list, per session ----
    tk = t[["session", "symbol", "entry_ok", "x_ok", "c_ok", "x_kind", "abc", "n_ctrl_trade"]]
    f = u[u.flag].merge(tk, on=["session", "symbol"], how="left")
    for c in ("entry_ok", "x_ok", "c_ok", "abc"):
        f[c] = f[c].fillna(False).astype(bool)
    f["ctrl"] = f.valid & (f.n_ctrl_main > 0)
    f["trad_abcd"] = f.tradable & f.has_contract
    f["trad_abc"] = f.trad_abcd & f["list"].isin(["A", "B", "C"])
    steps = {"L50": np.ones(len(f), bool), "weekly_capable": f.cand.to_numpy(), "contract_pair": f.has_contract.to_numpy(),
             "valid_0950_straddle": f.valid.to_numpy(), "valid_and_control": f.ctrl.to_numpy(),
             "valid_D0": (f.valid & (f.D == 0)).to_numpy(),
             "spread_row_A_to_D": f.trad_abcd.to_numpy(), "spread_list_ABC": f.trad_abc.to_numpy(),
             "ABCD_entry_print": (f.trad_abcd & f.entry_ok).to_numpy(), "ABCD_exit": (f.trad_abcd & f.x_ok).to_numpy(),
             "ABC_entry_print": (f.trad_abc & f.entry_ok).to_numpy(), "ABC_exit": (f.trad_abc & f.x_ok).to_numpy(),
             "ABC_exit_1130": (f.trad_abc & f.c_ok).to_numpy(),
             "ABC_trade_and_valid": (f.trad_abc & f.x_ok & f.valid).to_numpy(),
             "ABC_trade_with_control": (f.trad_abc & f.x_ok & (f.n_ctrl_trade.fillna(0) > 0)).to_numpy()}
    per = pd.DataFrame({k: pd.Series(v).groupby(f.session.to_numpy()).sum() for k, v in steps.items()})
    per.index.name = "session"
    per = per.join(u.groupby("session").agg(n_E950=("symbol", "size"), n_cand_E950=("cand", "sum"),
                                            n_optv=("optv", "sum"), n_optv_unflag=("unflag", lambda v: 0)))
    per["n_optv_unflag"] = u[u.optv & u.unflag].groupby("session").size().reindex(per.index).fillna(0).astype(int)
    per["n_optv_D0"] = u[u.optv & (u.D == 0)].groupby("session").size().reindex(per.index).fillna(0).astype(int)
    ym = o[o.in_E950].merge(u[["session", "symbol", "optv"]], on=["session", "symbol"])
    per["movers_in_optv"] = ym[ym.optv & ym.y.astype(bool)].groupby("session").size().reindex(per.index).fillna(0).astype(int)
    meta = u.drop_duplicates("session").set_index("session")[["block", "tier"]]
    per = meta.join(per)
    per = per[per.index.isin(have)]                      # sessions with option bars only
    os.makedirs(os.path.join(RUN, "build"), exist_ok=True)
    per.reset_index().to_csv(os.path.join(RUN, "build", "coverage_by_session.csv"), index=False)
    fun = {}
    for name, g in list(per.groupby("block")) + [(f"HOLDOUT/{k}", g) for k, g in per[per.block == "HOLDOUT"].groupby("tier")]:
        fun[name] = {"sessions": int(len(g)),
                     **{c: {"total": int(g[c].sum()), "median_per_session": float(g[c].median()),
                            "min": int(g[c].min()), "sessions_with_any": int((g[c] > 0).sum())}
                        for c in per.columns if c not in ("block", "tier")}}
    res["funnel"] = fun
    # drop reasons of flagged names and of every E950 name
    f["block"] = blk(f)
    res["reasons_flagged"] = {k: g.reason.fillna("").replace("", "VALID").where(g.cand, "not_weekly_capable")
                              .value_counts().to_dict() for k, g in f.groupby("block")}
    res["reasons_E950"] = {k: g.reason.fillna("").replace("", "VALID").where(g.cand, "not_weekly_capable")
                           .value_counts().to_dict() for k, g in u.groupby("block")}
    dd = d.assign(block=blk(d))
    res["no_contract_split"] = {"no_expiry_in_window": int(((dd.reason == "no_contract") & (dd.n_exp == 0)).sum()),
                                "no_strike_with_both_legs": int(((dd.reason == "no_contract") & (dd.n_exp > 0)).sum())}
    v = dd[dd.valid]
    res["valid_straddles"] = {"rows": int(len(v)), "basis_mismatch_rows": int(v.basis_mismatch.sum()),
                              "basis_mismatch_all_rows_with_two_legs": int(dd.basis_mismatch.sum()),
                              "basis_mismatch_names": sorted(dd[dd.basis_mismatch].symbol.unique().tolist())[:60],
                              "edge_strike_rows": int(v.edge_strike.sum()),
                              "sigma_above_5": int((v.sig > 5).sum()), "valid_vw_rows": int(v.valid_vw.sum()),
                              "by_D_bucket": v.groupby(["block", "D_bucket"]).size().rename("n").reset_index().to_dict("records"),
                              "im_rel_missing_share": float(v.im_rel.isna().mean()),
                              "sig_prev_missing_share": float(v.sig_prev.isna().mean()),
                              "sig_prev_src": v.sig_prev_src.replace("", "missing").value_counts().to_dict(),
                              "D_ne_D_trd_rows": int((v.D != v.D_trd).sum()),
                              "salvage_rows": dd.groupby("block").sv_valid.sum().astype(int).to_dict(),
                              "anchor_rows_valid": dd[dd.anchor].groupby(["block", "symbol"]).valid.agg(["size", "sum"]).reset_index().to_dict("records")}
    oo = o.merge(u[["session", "symbol", "optv", "flag", "block"]], on=["session", "symbol"])
    res["outcome_missing"] = {"optv_rows_without_s_close": int((oo.optv & oo.s_close.isna()).sum()),
                              "optv_rows": int(oo.optv.sum())}
    # ---- INFRA floors (PREREG section 7), counts only ----
    def bsel(name):
        return per[per.block == name]
    ds, ho, df_ = bsel("DEV-score"), bsel("HOLDOUT"), bsel("DEV-fit")
    fv = f[f.valid]
    infra = {}

    def put(key, value, limit, ok):
        infra[key] = {"value": value, "limit": limit, "pass": bool(ok)}
    put("ALL sessions with option bars DEV-score / HOLDOUT", [len(ds), len(ho)], ">= 150 / 120", len(ds) >= 150 and len(ho) >= 120)
    bm = float(v.basis_mismatch.mean()) if len(v) else 0.0
    put("ALL price-basis mismatch share of valid straddles", bm, "<= 2%", bm <= 0.02)
    put("SIZE median flagged names with a valid straddle and a control, DEV-score / HOLDOUT",
        [float(ds.valid_and_control.median()), float(ho.valid_and_control.median())], ">= 5",
        ds.valid_and_control.median() >= 5 and ho.valid_and_control.median() >= 5)
    put("SIZE sessions with >= 3 such names, DEV-score / HOLDOUT",
        [int((ds.valid_and_control >= 3).sum()), int((ho.valid_and_control >= 3).sum())], ">= 120 / 100",
        (ds.valid_and_control >= 3).sum() >= 120 and (ho.valid_and_control >= 3).sum() >= 100)
    put("SIZE flagged name-sessions (valid straddle and a control), DEV-score / HOLDOUT",
        [int(ds.valid_and_control.sum()), int(ho.valid_and_control.sum())], ">= 800 / 600",
        ds.valid_and_control.sum() >= 800 and ho.valid_and_control.sum() >= 600)
    nc = {b: float(1 - g.ctrl.mean()) for b, g in fv.groupby("block")}
    put("SIZE flagged valid names without a control, share by block", nc, "<= 20%",
        nc.get("DEV-score", 0) <= 0.20 and nc.get("HOLDOUT", 0) <= 0.20)
    d0 = fv[(fv.D == 0) & fv.ctrl].groupby(["block", "session"]).size()
    a2 = [int((d0.get("DEV-score", pd.Series(dtype=int)) >= 2).sum()), int((d0.get("HOLDOUT", pd.Series(dtype=int)) >= 2).sum())]
    put("SIZE A2: sessions with >= 2 flagged same-day-expiry names (valid, control), DEV-score / HOLDOUT", a2,
        ">= 25 / 20 (else S5 rests on A3)", a2[0] >= 25 and a2[1] >= 20)
    put("WHO median optionable universe OPTV(s), DEV-score / HOLDOUT", [float(ds.n_optv.median()), float(ho.n_optv.median())],
        ">= 100", ds.n_optv.median() >= 100 and ho.n_optv.median() >= 100)
    put("WHO sessions with >= 5 catalogue movers inside OPTV(s), DEV-score / HOLDOUT",
        [int((ds.movers_in_optv >= 5).sum()), int((ho.movers_in_optv >= 5).sum())], ">= 120 / 100",
        (ds.movers_in_optv >= 5).sum() >= 120 and (ho.movers_in_optv >= 5).sum() >= 100)
    put("WHO DEV-fit sessions with option bars", int(len(df_)), ">= 60", len(df_) >= 60)
    put("TRADE sessions with >= 1 C1 trade (L50, lists A-C, entry and exit), DEV-score / HOLDOUT",
        [int((ds.ABC_exit > 0).sum()), int((ho.ABC_exit > 0).sum())], ">= 30", (ds.ABC_exit > 0).sum() >= 30 and (ho.ABC_exit > 0).sum() >= 30)
    put("TRADE C1 trades, DEV-score / HOLDOUT", [int(ds.ABC_exit.sum()), int(ho.ABC_exit.sum())], ">= 300 / 250",
        ds.ABC_exit.sum() >= 300 and ho.ABC_exit.sum() >= 250)
    fa = f[f.trad_abc & f.block.isin(["DEV-score", "HOLDOUT"])]
    drop_e = {b: float(1 - g.entry_ok.mean()) for b, g in fa.groupby("block")}
    put("TRADE entries dropped for a missing print (L50, lists A-C, contract pair), share", drop_e, "<= 25%",
        all(x <= 0.25 for x in drop_e.values()))
    fx = fa[fa.x_ok]
    par = {b: float(g.x_kind.isin(["parity_call", "parity_put"]).mean()) for b, g in fx.groupby("block")}
    put("TRADE exits by parity, share of C1 trades", par, "<= 20%", all(x <= 0.20 for x in par.values()))
    res["exit_kinds_C1"] = fx.groupby(["block", "x_kind"]).size().rename("n").reset_index().to_dict("records")
    res["entry_then_no_exit_C1"] = {b: int((g.entry_ok & ~g.x_ok).sum()) for b, g in fa.groupby("block")}
    nct = {b: float((g.n_ctrl_trade.fillna(0) == 0).mean()) for b, g in fx.groupby("block")}
    put("TRADE C5: C1 trades without a matched control, share", nct, "<= 30%", all(x <= 0.30 for x in nct.values()))
    res["infra"] = infra
    lanes = {"ALL": [k for k in infra if k.startswith("ALL")], "SIZE": [k for k in infra if k.startswith("SIZE") and "A2" not in k],
             "WHO": [k for k in infra if k.startswith("WHO")], "TRADE": [k for k in infra if k.startswith("TRADE") and "C5" not in k]}
    res["infra_fail_by_lane"] = {ln: [k for k in ks if not infra[k]["pass"]] for ln, ks in lanes.items()}
    res["infra_soft"] = {k: infra[k]["pass"] for k in infra if "A2" in k or "C5" in k}
    m = float(ds.n_optv.median())
    res["who_list_rule"] = {"median_optv_dev_score": m, "under_200": bool(m < 200),
                            "verdict_cell": "B2 (list too large for B1)" if m < 200 else "B1"}
    res["C2_trades_ABCD"] = [int(ds.ABCD_exit.sum()), int(ho.ABCD_exit.sum())]
    res["requests"] = {k: v for k, v in json.load(open(os.path.join(out, "opt", "requests.json"))).items() if k != "by_minute"}
    json.dump(res, open(os.path.join(RUN, "build", "build_counts.json"), "w"), indent=1, default=str)
    log("INFRA: " + json.dumps({k: (v["value"], v["pass"]) for k, v in infra.items()}, default=str))
    log("infra_fail_by_lane: " + json.dumps(res["infra_fail_by_lane"]))
    log("WHO list rule: " + json.dumps(res["who_list_rule"]))


# ----------------------------------------------------------------------------------------------------------
def structure(out: str) -> None:
    d = pd.read_parquet(os.path.join(out, "opt09.parquet"))
    t = pd.read_parquet(os.path.join(out, "trades09.parquet"))
    st = pd.read_csv(os.path.join(out, "sessions.csv"))
    res = {}
    # locked block
    res["stock_footer_min_utc"] = str(pd.to_datetime(st.footer_min_utc).min())
    assert pd.to_datetime(st.footer_min_utc).min() >= pd.Timestamp("2025-03-01", tz="UTC")
    rq = json.load(open(os.path.join(out, "opt", "requests.json")))
    res["option_min_date_param"] = rq.get("min_date_param")
    assert (rq.get("min_date_param") or O.FIRST_OPT) >= O.FIRST_OPT
    res["opt_session_min_max"] = [d.session.min(), d.session.max()]
    assert d.session.min() >= O.FIRST_OPT and d.session.max() <= O.LAST_SESSION
    # stamps of every stored option bar; bars used by the 09:50 straddle
    mn, mx, nb = 99, -1, 0
    for f in sorted(os.listdir(os.path.join(out, "opt", "bars"))):
        if f.endswith(".parquet"):
            b = pd.read_parquet(os.path.join(out, "opt", "bars", f), columns=["m"])
            if len(b):
                mn, mx, nb = min(mn, int(b.m.min())), max(mx, int(b.m.max())), nb + len(b)
    res["stored_window_bars"] = {"rows": nb, "min_minute": mn, "max_minute": mx, "meaning": "minutes after 09:30 ET; 10 = 09:40, 59 = 10:29"}
    v = d[d.valid]
    res["valid_leg_last_minute"] = {"min": int(min(v.c_m_last.min(), v.p_m_last.min())), "max": int(max(v.c_m_last.max(), v.p_m_last.max())),
                                    "rule": "15..19 (bars starting 09:45..09:49)"}
    assert res["valid_leg_last_minute"]["min"] >= 15 and res["valid_leg_last_minute"]["max"] <= 19
    assert (v.c_n_sum >= 2).all() and (v.p_n_sum >= 2).all() and (v.call_px >= 0.05).all() and (v.put_px >= 0.05).all()
    assert ((v.strike + v.call_px - v.put_px - v.s0).abs() <= 0.25 * v.P + 1e-12).all()
    assert ((v.s0 - v.strike).abs() <= 0.35 * v.P + 1e-12).all()
    sv = d[d.sv_valid]
    res["salvage_minute"] = {"rows": int(len(sv)), "min": int(sv.sv_m.min()) if len(sv) else None, "max": int(sv.sv_m.max()) if len(sv) else None}
    assert not len(sv) or (sv.sv_m.min() >= 20 and sv.sv_m.max() <= 59)
    # entries / exits
    e = t[t.entry_ok]
    res["entry_minute"] = {"rows": int(len(e)), "min": int(min(e.m_e_call.min(), e.m_e_put.min())),
                           "max": int(max(e.m_e_call.max(), e.m_e_put.max())), "entries_before_0951": int(((e.m_e_call < 21) | (e.m_e_put < 21)).sum()),
                           "legs_more_than_3_min_apart": int(((e.m_e_call - e.m_e_put).abs() > 3).sum())}
    assert res["entry_minute"]["entries_before_0951"] == 0 and res["entry_minute"]["legs_more_than_3_min_apart"] == 0
    x = t[t.x_ok]
    xm = np.fmin(x.x_m_call.fillna(999), x.x_m_put.fillna(999))
    res["exit_minute"] = {"rows": int(len(x)), "min_printed": int(xm[xm < 999].min()), "exit_not_after_entry": int((xm <= np.fmax(x.m_e_call, x.m_e_put)).sum())}
    assert res["exit_minute"]["exit_not_after_entry"] == 0 and res["exit_minute"]["min_printed"] >= 375
    cx = t[t.c_ok]
    res["exit1130_minute"] = {"rows": int(len(cx)), "min": int(np.fmin(cx.c_m_call.fillna(999), cx.c_m_put.fillna(999)).min()),
                              "max": int(np.fmax(cx.c_m_call.fillna(-1), cx.c_m_put.fillna(-1)).max())}
    # contract sanity: OCC symbol decodes to the stored expiry / strike / type; expiry window; strike vs price
    h = d[d.has_contract]
    def dec(sym, under):
        r = sym[len(under):]
        return f"20{r[0:2]}-{r[2:4]}-{r[4:6]}", r[6], int(r[7:]) / 1000.0
    bad = 0
    for r in h.itertuples(index=False):
        for s_, typ in ((r.call_sym, "C"), (r.put_sym, "P")):
            e_, t_, k_ = dec(s_, r.symbol)
            bad += not (e_ == r.expiry and t_ == typ and abs(k_ - r.strike) < 1e-9)
    days = (pd.to_datetime(h.expiry) - pd.to_datetime(h.session)).dt.days
    rel = ((h.strike - h.c950).abs() / h.c950)
    res["contracts"] = {"rows_with_pair": int(len(h)), "occ_symbol_mismatch": int(bad), "expiry_days_min": int(days.min()),
                        "expiry_days_max": int(days.max()), "strike_off_more_than_5pct": int((rel > 0.05).sum()),
                        "strike_off_more_than_20pct": int((rel > 0.20).sum()),
                        "valid_strike_off_more_than_5pct": int((rel[h.valid] > 0.05).sum()),
                        "D0_share_of_valid": float((v.D == 0).mean())}
    assert bad == 0 and days.min() >= 0 and days.max() <= 8
    # parity sanity on valid rows (count only): |parity miss| / S0 buckets
    pm = (v.par_miss.abs() / v.s0)
    res["parity_miss_valid"] = {"over_1pct_of_S0": int((pm > 0.01).sum()), "over_5pct_of_S0": int((pm > 0.05).sum()), "rows": int(len(v))}
    # cost equality with the options_1206 code path and with the table formula
    idlib, _ = A.load_cost_lib(out)
    tab = pd.read_csv(O.SPREAD_TABLE)
    spr = tab[(tab.eb == "W") & (tab.db.astype(float) == 0.5)].set_index("under").spr
    xs = x.copy()
    e_, x_ = xs.e_call + xs.e_put, xs.x_call + xs.x_put
    own = (e_ + x_) * xs.symbol.map(spr) * 1.5 / 200.0 + 4 * 0.0005
    lib = np.array([(a + b) * idlib.half_spread(u, "W", "0.5", stress=1.5) + 4 * idlib.FEE for a, b, u in zip(e_, x_, xs.symbol)])
    tight = (e_ + x_) * xs.symbol.map(spr) * 0.5 / 200.0 + 4 * 0.0005
    res["cost_equality"] = {"rows": int(len(xs)), "max_abs_diff_vs_table_formula": float((own - xs.x_cost_cm).abs().max()),
                            "max_abs_diff_vs_idlib": float(np.abs(lib - xs.x_cost_cm).max()),
                            "max_abs_diff_tight": float((tight - xs.x_cost_tight).abs().max()),
                            "idlib_FEE": float(idlib.FEE)}
    assert max(res["cost_equality"]["max_abs_diff_vs_table_formula"], res["cost_equality"]["max_abs_diff_vs_idlib"],
               res["cost_equality"]["max_abs_diff_tight"]) < 1e-12 and idlib.FEE == 0.0005
    # split files: holdout rows only in *_holdout / full
    sp = {}
    for stem in ("opt09", "universe09", "outcomes09", "controls09", "trades09"):
        a_ = pd.read_parquet(os.path.join(out, f"{stem}_dev.parquet"), columns=["session", "split"])
        b_ = pd.read_parquet(os.path.join(out, f"{stem}_holdout.parquet"), columns=["session", "split"])
        sp[stem] = {"dev_max_session": a_.session.max(), "holdout_min_session": b_.session.min(),
                    "dev_rows_not_dev": int((a_.split != "dev").sum()), "holdout_rows_not_holdout": int((b_.split != "holdout").sum())}
        assert a_.session.max() <= "2026-05-21" and b_.session.min() >= "2026-06-01"
    res["split_files"] = sp
    uc = pd.read_parquet(os.path.join(out, "universe09_dev.parquet")).columns
    oc = [c for c in ("y", "y_up", "y_dn", "s_close", "absr", "Q", "X", "MX") if c in uc]
    res["outcome_columns_in_universe09"] = oc
    oc2 = [c for c in ("y", "s_close", "absr", "Q", "X", "MX", "x_ret_cm") if c in d.columns]
    res["outcome_columns_in_opt09"] = oc2
    assert not oc and not oc2
    merge_json(os.path.join(RUN, "build", "check_build.json"), {"structure": res})
    log("structure: " + json.dumps(res, default=str)[:1500])


# ----------------------------------------------------------------------------------------------------------
def indep(out: str) -> None:
    """20 valid rows (fixed seed), recomputed from the stored bars and the reduced stock pack with separate code."""
    from scipy.optimize import brentq
    d = pd.read_parquet(os.path.join(out, "opt09.parquet"))
    v = d[d.valid].sample(20, random_state=9).reset_index(drop=True)
    cal = A.Cal(out)
    good = sorted(cal.good + A.ASSUMED_GOOD)

    def N(x):
        return 0.5 * (1 + math.erf(x / math.sqrt(2)))

    def strad(S, K, T, s):
        d1 = (math.log(S / K) + (0.04 + s * s / 2) * T) / (s * math.sqrt(T))
        d2 = d1 - s * math.sqrt(T)
        c = S * N(d1) - K * math.exp(-0.04 * T) * N(d2)
        return c + (c - S + K * math.exp(-0.04 * T))                   # put by parity
    worst = {"S0": 0.0, "P": 0.0, "sig": 0.0, "IM": 0.0, "D": 0, "IM_r2": 0.0}
    for r in v.itertuples(index=False):
        b = pd.read_parquet(os.path.join(out, "opt", "bars", f"{r.session}.parquet"))
        px = []
        for s_ in (r.call_sym, r.put_sym):
            w = b[(b.osym == s_) & (b.m <= 19) & (b.m >= 10)].sort_values("m")
            assert w.m.iloc[-1] >= 15 and w.n.sum() >= 2
            px.append(float(w.c.iloc[-1]))
        z = np.load(os.path.join(out, "r09", f"{r.session}.npz"))
        S0 = float(z["Ca"][list(z["syms"].astype(str)).index(r.symbol), 9])          # the bar starting 09:49
        D = sum(1 for g in good if r.session < g <= r.expiry)
        tau = 0.75 * 370 / 390
        P = px[0] + px[1]
        sig = brentq(lambda s: strad(S0, r.strike, (tau + D) / 252, s) - P, 0.01, 10.0, xtol=1e-14, rtol=1e-14)
        IM = strad(S0, S0, tau / 252, sig) / S0
        t0 = pd.Timestamp(f"{r.session} 09:50", tz="America/New_York")
        T2 = (pd.Timestamp(f"{r.expiry} 16:00", tz="America/New_York") - t0).total_seconds() / (365 * 86400)
        sig2 = brentq(lambda s: strad(S0, r.strike, T2, s) - P, 0.01, 10.0, xtol=1e-14, rtol=1e-14)
        IM2 = strad(S0, S0, 370 * 60 / (365 * 86400), sig2) / S0
        worst["S0"] = max(worst["S0"], abs(S0 - r.s0))
        worst["P"] = max(worst["P"], abs(P - r.P))
        worst["sig"] = max(worst["sig"], abs(sig / r.sig - 1))
        worst["IM"] = max(worst["IM"], abs(IM / r.IM - 1))
        worst["IM_r2"] = max(worst["IM_r2"], abs(IM2 / r.IM_r2 - 1))
        worst["D"] = max(worst["D"], abs(D - r.D))
    res = {"rows": 20, "largest_difference": worst, "note": "relative for sig / IM / IM_r2, absolute for S0 / P / D"}
    assert worst["sig"] < 1e-8 and worst["IM"] < 1e-8 and worst["IM_r2"] < 1e-8 and worst["D"] == 0 and worst["P"] < 1e-12
    merge_json(os.path.join(RUN, "build", "check_build.json"), {"independent_recompute": res})
    log("indep: " + json.dumps(res))


# ----------------------------------------------------------------------------------------------------------
def stamps(out: str) -> None:
    """Bar stamps are UTC and mark the START of the minute, in EDT and in EST: for one liquid contract a session,
    every trade of a bar's minute [t, t + 60 s) reproduces the bar (count, volume, last price), and the first
    regular-session bar is stamped 13:30Z (EDT) / 14:30Z (EST)."""
    api = O.Api(out)
    d = pd.read_parquet(os.path.join(out, "opt09.parquet"), columns=["session", "symbol", "call_sym", "valid", "c_n_sum"])
    res = {}
    for ses, zone, first in (("2025-07-15", "EDT", "13:30"), ("2026-01-13", "EST", "14:30"),
                             ("2026-11-18", "EST", "14:30"), ("2026-08-12", "EDT", "13:30")):
        r = d[(d.session == ses) & d.valid].sort_values("c_n_sum", ascending=False).iloc[0]
        j = api.get(O.OBARS, {"symbols": r.call_sym, "timeframe": "1Min", "start": f"{ses}T00:00:00Z",
                              "end": f"{ses}T23:59:00Z", "limit": 10000})
        bars = (j.get("bars") or {}).get(r.call_sym, [])
        ts = [b["t"] for b in bars]
        on_min = all(t.endswith(":00Z") for t in ts)
        stored = pd.read_parquet(os.path.join(out, "opt", "bars", f"{ses}.parquet"))
        stored = stored[stored.osym == r.call_sym]
        base = pd.Timestamp(f"{ses} 09:30", tz="America/New_York").tz_convert("UTC")
        bm = {int((pd.Timestamp(b["t"]) - base).total_seconds() // 60): b for b in bars}
        same = all(m in bm and bm[m]["c"] == c for m, c in zip(stored.m, stored.c)) and \
            sum(1 for m in bm if 10 <= m <= 59) == len(stored)
        b0 = bm[int(stored.m.iloc[len(stored) // 2])]
        t0 = pd.Timestamp(b0["t"])
        jt = api.get(O.OTRADES, {"symbols": r.call_sym, "start": (t0 - pd.Timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                 "end": (t0 + pd.Timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%SZ"), "limit": 10000})
        tr = pd.DataFrame((jt.get("trades") or {}).get(r.call_sym, []))
        tt = pd.to_datetime(tr.t, format="ISO8601") if len(tr) else pd.Series([], dtype="datetime64[ns, UTC]")
        inb = tr[(tt >= t0) & (tt < t0 + pd.Timedelta(minutes=1))] if len(tr) else tr
        res[ses] = {"zone": zone, "contract": r.call_sym, "day_bars": len(bars), "first_bar_utc": ts[0][11:16] if ts else None,
                    "expected_first_regular_bar_utc": first, "first_bar_not_before_open": bool(ts and ts[0][11:16] >= first),
                    "last_bar_utc": ts[-1][11:16] if ts else None, "all_on_the_minute": bool(on_min),
                    "stored_window_rows_equal_day_pull": bool(same),
                    "test_bar_utc": b0["t"], "trades_in_[t,t+60s)": int(len(inb)), "bar_n": int(b0["n"]),
                    "bar_v": int(b0["v"]), "trades_size_sum": int(inb.s.sum()) if len(inb) else 0,
                    "last_trade_price_equals_bar_close": bool(len(inb) and float(inb.p.iloc[-1]) == float(b0["c"])),
                    "trade_count_equals_bar_n": bool(len(inb) == int(b0["n"])),
                    "volume_equals": bool(len(inb) and int(inb.s.sum()) == int(b0["v"]))}
    api.save()
    merge_json(os.path.join(RUN, "build", "check_build.json"), {"bar_stamp_convention": res})
    log("stamps: " + json.dumps(res))


# ----------------------------------------------------------------------------------------------------------
def seam(out: str, n: int = 12, shard: str = "0/1", only_days: str = "") -> None:
    """One session at a time: re-download its pack, remove every bar starting at or after 09:50, re-run KH-04's
    reduce + this run's reduce, rebuild the universe + ranker with that session patched, and re-assemble the
    option rows with option bars before 09:50 only.  Every 09:50 fact of that session must be identical."""
    import build_kh09 as B
    cal = A.Cal(out)
    assets = B.K3.list_assets(out)
    pull = cal.pull
    step = len(pull) // n
    days = [pull[min(len(pull) - 1, step // 2 + i * step)] for i in range(n)]
    i0, nn = map(int, shard.split("/"))
    days = [d_ for k, d_ in enumerate(days) if k % nn == i0]
    if only_days:
        days = only_days.split(",")
    U = pd.read_parquet(os.path.join(out, "universe09.parquet"))
    Dd = pd.read_parquet(os.path.join(out, "opt09.parquet"))
    ucols = [c for c in U.columns if c not in ("n_ctrl_salvage",)]
    dcols = [c for c in Dd.columns if c not in A.POST950]
    res = {}
    for s in days:
        B.reduce_session(dt.date.fromisoformat(s), out, assets, force=True, truncate=True, sub="seam")
        z0, z1 = np.load(os.path.join(out, "r09", f"{s}.npz")), np.load(os.path.join(out, "seam", "r09", f"{s}.npz"))
        assert (z0["syms"] == z1["syms"]).all()
        s0_same = bool(np.array_equal(z0["s0"], z1["s0"], equal_nan=True) and np.array_equal(z0["Ca"][:, :10], z1["Ca"][:, :10], equal_nan=True))
        later_gone = bool(np.isnan(z1["Ca"][:, 10:]).all() and np.isnan(z1["s_close"]).all())
        rk = json.load(open(os.path.join(out, "base_counts.json")))["ranker"]
        held = cal.dev_part.get(s) == "fit"          # DEV-fit ranks are in-sample: hold the committed weights
        base, _st, _info = B.build_base(out, patch_days=[s], fixed_dev={"coef": rk["coef_dev_fit"],
                                        "intercept": rk["intercept_dev_fit"]} if held else None)
        gi = pull.index(s)
        F = A.assemble(out, patch_days=[s], base=base, sessions=pull[max(0, gi - 21):gi + 1])
        cells, diff, badcols = 0, 0, set()
        for name, ref, new, cols in (("universe09", U, F["universe"], ucols), ("opt09", Dd, F["opt"], dcols)):
            a = ref[ref.session == s].sort_values("symbol").reset_index(drop=True)
            b = new[new.session == s].sort_values("symbol").reset_index(drop=True)
            assert len(a) == len(b) and (a.symbol.to_numpy() == b.symbol.to_numpy()).all(), f"{name} {s}: row sets differ"
            for c in cols:
                x, y = a[c].to_numpy(), b[c].to_numpy()
                if x.dtype.kind in "fc" or y.dtype.kind in "fc":
                    ne = ~((x == y) | (pd.isna(x) & pd.isna(y)))
                else:
                    ne = ~((x == y) | (pd.isna(x) & pd.isna(y)))
                cells += len(x)
                if ne.any():
                    diff += int(ne.sum())
                    badcols.add(f"{name}.{c}")
        res[s] = {"dev_fit_weights_held": bool(held), "s0_and_0940_0949_closes_identical": s0_same, "later_bars_removed": later_gone, "cells_compared": cells,
                  "cells_changed": diff, "columns_changed": sorted(badcols)}
        log(f"seam {s}: " + json.dumps(res[s]))
    cur = json.load(open(os.path.join(RUN, "build", "check_build.json"))) if os.path.exists(os.path.join(RUN, "build", "check_build.json")) else {}
    sm = cur.get("seam", {"sessions": {}})
    sm["sessions"].update(res)
    sm["n_sessions"] = len(sm["sessions"])
    sm["cells_compared"] = int(sum(v["cells_compared"] for v in sm["sessions"].values()))
    sm["cells_changed"] = int(sum(v["cells_changed"] for v in sm["sessions"].values()))
    sm["columns_not_compared"] = {"opt09": A.POST950, "why": "salvage straddle (DA16): decided after 09:50 by design"}
    merge_json(os.path.join(RUN, "build", "check_build.json"), {"seam": sm})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="counts,structure,indep")
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--days", default="")
    a = ap.parse_args()
    for k in a.only.split(","):
        if k == "seam":
            seam(a.out, shard=a.shard, only_days=a.days)
        else:
            {"counts": counts, "structure": structure, "indep": indep, "stamps": stamps}[k](a.out)


if __name__ == "__main__":
    main()
