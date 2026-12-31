# Educational only — not financial advice
"""KH-05 costs skeptic, step 1 (no network): cost model check, the trade forms in both directions on DEV-score and
on the HOLDOUT (POST-HOC on the holdout: the registered rule computed no holdout R; nothing here can pass), the
short side, capture honesty (was the move already under way at 12:00, how much is left at the 12:01 open) and
before-cost size against round-trip cost.
Source: bar study on 2-year history bars / Live session bars. NOT Live trades, not a 2-year backtest.
Engine label of every R: "KH-04 bar-return event study with costs", 12:01 entry (1R = 0.25 x ATR14, 1R stop on
1-minute bars, no target, time exit at the 15:54 close). No new simulator: the trade form is re-computed from the
builder's stored minute window (win12/) with the same rules, as a check of the builder's tl_* / ts_* columns."""
from __future__ import annotations

import io
import json

import numpy as np
import pandas as pd

from skeptic_costs_common import OUT, S, day_stats, fmt, load_block, lr8_dollars, lr8_vec, ser_stats, strict_vec

BUF = io.StringIO()
NLOOK = {"posthoc": 0, "checks": 0}
W0 = 151


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    BUF.write(s + "\n")


def look(k=1, kind="posthoc"):
    NLOOK[kind] += k


def my_trades(u: pd.DataFrame) -> pd.DataFrame:
    """Own re-computation of the registered trade form for every top-50 row from win12/: stop first (gap through ->
    the bar open), time exit at pxcl. LR8 on the real exit price (lr8_vec), LR8-strict as registered."""
    t = u[u.top & (u.m_e >= 0) & np.isfinite(u.pxcl) & (u.p_e > 0)].copy()
    out = {k: np.full(len(t), np.nan) for k in ("l_g", "s_g", "l_fill", "s_fill", "l_lr8", "s_lr8", "l_str", "s_str", "l_min", "s_min")}
    stp = {"l_st": np.zeros(len(t), bool), "s_st": np.zeros(len(t), bool)}
    pos_all = np.arange(len(t))
    for s, ix in t.groupby("session", sort=False).indices.items():
        z = np.load(f"{S}/win12/{s}.npz")
        where = pd.Series(np.arange(len(z["syms"])), index=z["syms"].astype(str)).reindex(t.symbol.to_numpy()[ix])
        ok = where.notna().to_numpy()
        j, p = pos_all[ix][ok], where.to_numpy()[ok].astype(int)
        O, H, L = z["O"][p], z["H"][p], z["L"][p]
        cols = np.arange(W0, W0 + O.shape[1])[None, :]
        pe, r1, pc = t.p_e.to_numpy()[j], t.one_r.to_numpy()[j], t.pxcl.to_numpy()[j]
        w = (cols >= t.m_e.to_numpy()[j][:, None]) & np.isfinite(L)
        for tag, sd in (("l", 1.0), ("s", -1.0)):
            sp = pe - sd * r1
            hit = w & ((L <= sp[:, None]) if sd > 0 else (H >= sp[:, None]))
            anyh = hit.any(axis=1)
            jj = hit.argmax(axis=1)
            oh = O[np.arange(len(j)), jj]
            fill = np.where(sd > 0, np.minimum(oh, sp), np.maximum(oh, sp))
            ex = np.where(anyh, fill, pc)
            gross = sd * (ex - pe)
            side = np.full(len(j), int(sd))
            out[f"{tag}_g"][j] = gross / r1
            out[f"{tag}_fill"][j] = np.where(anyh, fill, np.nan)
            out[f"{tag}_min"][j] = np.where(anyh, W0 + jj, np.nan)
            out[f"{tag}_lr8"][j] = (gross - lr8_vec(side, pe, ex, anyh, s)) / r1
            out[f"{tag}_str"][j] = (gross - strict_vec(pe, ex, anyh)) / r1
            stp[f"{tag}_st"][j] = anyh
    for k, v in {**out, **stp}.items():
        t["my_" + k] = v
    return t


def forms(t: pd.DataFrame, blk: str, rows: list, qcol: str = "hs_x_bp", label: str = "at the quote (11:21 table, as registered)"):
    """Both directions, long / short ok / short all / long + short ok, four cost lines."""
    cross = 2 * t[qcol] * t.p_e / 1e4 / t.one_r
    for form, mult in (("T-REV (fade the 09:50-12:00 move)", -1), ("T-CONT (follow it)", 1)):
        d = t[(t.side12 != 0) & t.validcl].copy()
        d["dir"] = mult * d.side12
        lg = d.dir > 0
        for nm, m in (("long", lg), ("short ok", ~lg & d.etb & ~d.ssr12), ("short, all names", ~lg),
                      ("long + short ok", lg | (d.etb & ~d.ssr12))):
            g = d[m].copy()
            L = (g.dir > 0).to_numpy()
            for basis, lc, sc in (("before costs", "my_l_g", "my_s_g"), ("LR8", "my_l_lr8", "my_s_lr8"),
                                  ("LR8-strict", "my_l_str", "my_s_str"), (label, "my_l_lr8", "my_s_lr8")):
                g["v"] = np.where(L, g[lc], g[sc]) - (cross.reindex(g.index) if basis == label else 0.0)
                st = day_stats(g, "v")
                rows.append({"block": blk, "form": form, "side": nm, "cost": basis, **st,
                             "stop_rate": float(np.where(L, g.my_l_st, g.my_s_st).mean()),
                             "R_per_session": float(g.groupby("session").v.sum().mean())})
                if nm == "long + short ok":
                    P(f"  {blk:7s} {form:34s} {nm:16s} {basis:42s} {fmt(st)}")
            look(1 if blk == "holdout" else 0)


def main():
    P("KH-05 costs skeptic step 1. Bar study (2-year history bars + Live session bars); engine 'KH-04 bar-return event study with costs', 12:01 entry.")
    U = {b: load_block(b) for b in ("dev", "holdout")}
    rows_tf, extra = [], {}
    for blk, u in U.items():
        P(f"\n================ {blk.upper()} ({u.session.nunique()} sessions, {len(u):,} name-sessions) ================")
        tot = u.y.groupby(u.session).sum()
        rc = {nm: 100 * u.y[u[rk] < 50].groupby(u.session[u[rk] < 50]).sum().reindex(tot.index).fillna(0) / tot
              for nm, rk in (("R1200", "rk_R1200"), ("R950", "rk_R950"), ("BMOV", "rk_BMOV"))}
        P(f"reproduce: recall@50 R1200 {rc['R1200'].mean():.2f}% R950 {rc['R950'].mean():.2f}% morning range {rc['BMOV'].mean():.2f}% | "
          f"A1 {fmt(ser_stats(rc['R1200'] - rc['R950']), dec=2)}")
        look(1, "checks")
        t = my_trades(u)
        # ---------------------------------------------------------------- A. cost model check
        P("\n-- A. cost model check (top-50 rows with an entry and a CLOSE exit) --")
        P(f"rows {len(t):,}; 1R = 0.25 x ATR14 exactly: max abs diff {np.abs(t.one_r - 0.25 * t.atr14).max():.2e}; "
          f"median 1R {1e4 * (t.one_r / t.p_e).median():.0f} bp of price, mean {1e4 * (t.one_r / t.p_e).mean():.0f} bp")
        for tag, b in (("l", "tl"), ("s", "ts")):
            m = t[f"{b}_valid"].fillna(False)
            P(f"  my re-computation vs the builder, side {tag}: gross R max abs diff {np.nanmax(np.abs(t.loc[m, f'my_{tag}_g'] - t.loc[m, f'{b}_gross_R'])):.2e}; "
              f"stopped flag differs on {(t.loc[m, f'my_{tag}_st'] != t.loc[m, f'{b}_stopped']).sum()} rows; "
              f"LR8 R mean diff (mine − builder) {(t.loc[m, f'my_{tag}_lr8'] - t.loc[m, f'{b}_R_lr8']).mean():+.5f}R, max abs {np.nanmax(np.abs(t.loc[m, f'my_{tag}_lr8'] - t.loc[m, f'{b}_R_lr8'])):.4f}R; "
              f"strict mean diff {(t.loc[m, f'my_{tag}_str'] - t.loc[m, f'{b}_R_strict']).mean():+.5f}R")
        rng = np.random.default_rng(7)
        sm = t.iloc[np.sort(rng.choice(len(t), size=min(300, len(t)), replace=False))]
        d = []
        for r in sm.itertuples():
            for sd, tag in ((1, "l"), (-1, "s")):
                st = bool(getattr(r, f"my_{tag}_st"))
                ex = getattr(r, f"my_{tag}_fill") if st else r.pxcl
                ref = lr8_dollars(sd, r.p_e, ex, st, r.session)
                mine = float(lr8_vec(np.array([sd]), np.array([r.p_e]), np.array([ex]), np.array([st]), r.session)[0])
                d.append((ref, mine, ref / r.one_r))
        d = np.array(d)
        P(f"  mcf.costs.lot_costs reference on {len(d)} sampled trades: max abs diff to my vector formula ${np.abs(d[:, 0] - d[:, 1]).max():.6f} a share; "
          f"mean LR8 charge {d[:, 2].mean():.4f}R")
        look(2, "checks")
        for tag, nm in (("l", "long"), ("s", "short")):
            c8, cs = t[f"my_{tag}_g"] - t[f"my_{tag}_lr8"], t[f"my_{tag}_g"] - t[f"my_{tag}_str"]
            P(f"  charged, {nm}: LR8 mean {c8.mean():.4f}R (median {c8.median():.4f}); LR8-strict mean {cs.mean():.4f}R (median {cs.median():.4f}); "
              f"stop rate {100 * t[f'my_{tag}_st'].mean():.1f}%; quoted 'no-stop' K5 figure: LR8 {t.cost_lr8_R.mean():.4f}R, strict {t.cost_strict_R.mean():.4f}R, "
              f"at the quote (extrapolated) {t.cost_quote_R.mean():.4f}R")
        extra[f"{blk}_charged"] = {"lr8_mean_R_long": float((t.my_l_g - t.my_l_lr8).mean()), "strict_mean_R_long": float((t.my_l_g - t.my_l_str).mean()),
                                   "k5_lr8_R": float(t.cost_lr8_R.mean()), "k5_strict_R": float(t.cost_strict_R.mean()), "k5_quote_R": float(t.cost_quote_R.mean())}

        # ---------------------------------------------------------------- B. trade forms
        P(f"\n-- B. trade forms, both directions ({'POST-HOC on the holdout: cannot pass' if blk == 'holdout' else 'reproduces analyst C'}) --")
        forms(t, blk, rows_tf)
        for tier in (("2y", "live") if blk == "holdout" else ()):
            sub = []
            forms(t[t.tier == tier], f"{blk}/{tier}", sub)
            rows_tf += sub

        # ---------------------------------------------------------------- C. short side
        P("\n-- C. short side of the top 50 (which shorts are real market shorts) --")
        ev = t[(t.side12 != 0) & t.validcl]
        srows = []
        for form, mult in (("T-REV shorts = morning-UP names", -1), ("T-CONT shorts = morning-DOWN names", 1)):
            g = ev[mult * ev.side12 < 0]
            r = {"block": blk, "form": form, "n": len(g), "ssr12_pct": 100 * g.ssr12.mean(), "ssr_am_pct": 100 * g.ssr_am.mean(),
                 "ssr_prev_day_pct": 100 * g.ssr_prev.mean(), "not_etb_pct": 100 * (~g.etb).mean(),
                 "class_unknown_pct": 100 * (~g.class_known.fillna(False).astype(bool)).mean(),
                 "real_market_short_pct": 100 * (g.etb & ~g.ssr12).mean(),
                 "new_ssr_in_the_1200_bar_pct": 100 * (g.ssr12 & ~g.ssr_am).mean()}
            srows.append(r)
            P("  " + blk + " " + form + ": " + ", ".join(f"{k} {v:.1f}" if isinstance(v, float) else f"{k} {v}" for k, v in r.items() if k not in ("block", "form")))
            look(1 if blk == "holdout" else 0)
        allE = u[u.m_e >= 0]
        P(f"  all eligible names: ssr12 {100 * allE.ssr12.mean():.1f}%, not easy to borrow {100 * (~allE.etb).mean():.1f}%; top 50: ssr12 {100 * t.ssr12.mean():.1f}%, not etb {100 * (~t.etb).mean():.1f}%")
        extra[f"{blk}_short"] = srows

        # ---------------------------------------------------------------- D. capture honesty
        P("\n-- D. capture honesty: when does a flagged mover's move start, and how much is left at the 12:01 open --")
        mv = []
        for sd, k, ycol in ((1, "u", "y_up"), (-1, "d", "y_dn")):
            g = u[u[ycol]].copy()
            g["sd"] = sd
            g["mdec"], g["mext"] = g[f"aft_mdec_{k}"], g[f"aft_mext_{k}"]
            g["decpx"], g["extpx"], g["mv_atr"] = g[f"aft_decpx_{k}"], g[f"aft_extpx_{k}"], g[f"aft_mv_{k}_atr"]
            mv.append(g)
        mv = pd.concat(mv, ignore_index=True)
        mv["left_atr"] = mv.sd * (mv.extpx - mv.p_e) / mv.atr14                       # from the 12:01 open to the best price
        mv["left_R"] = 4 * mv.left_atr
        mv["gone_before_entry"] = mv.sd * (mv.p_e - mv.decpx) / mv.atr14              # decision price -> entry print
        mv["dec_1200"] = mv.mdec <= 150
        mv["dec_late"] = mv.mdec >= 210                                               # move starts at 13:00 or later
        mv["same_as_am"] = mv.sd == mv.side12
        pos30 = (mv.c1159 - mv.lo30) / (mv.hi30 - mv.lo30).replace(0, np.nan)
        mv["at_30m_extreme"] = np.where(mv.sd > 0, pos30 >= 0.8, pos30 <= 0.2)
        posam = (mv.c1159 - mv.lo_am) / (mv.hi_am - mv.lo_am).replace(0, np.nan)
        mv["at_am_extreme"] = np.where(mv.sd > 0, posam >= 0.9, posam <= 0.1)        # within 10% of the session high / low at 11:59
        mv["pre_run_atr"] = mv.sd * (mv.c1159 - mv.c950) / mv.atr14                   # 09:50-11:59 move on the list side
        mv["underway"] = mv.dec_1200 & mv.same_as_am & mv.at_30m_extreme
        mv["late_or_gone"] = (mv.left_R < 1.0) | mv.left_R.isna()
        mv["clean"] = ~mv.underway & (mv.left_R >= 1.0)
        P(f"  list moves: {len(mv):,} ({mv.top.sum():,} flagged = in the top 50); decision price of a 12:00 move vs the 11:59 close: "
          f"median |decpx − c1159| {1e4 * (np.abs(mv.decpx - mv.c1159) / mv.c1159)[mv.dec_1200].median():.1f} bp")
        crow = []
        for nm, g in (("flagged", mv[mv.top]), ("unflagged", mv[~mv.top]), ("flagged, carried", mv[mv.top & mv.carried]),
                      ("flagged, fresh", mv[mv.top & mv.fresh])):
            r = {"block": blk, "group": nm, "list_moves": len(g), "per_session": len(g) / u.session.nunique(),
                 "move_starts_at_1200_pct": 100 * g.dec_1200.mean(), "starts_1205_1255_pct": 100 * ((g.mdec > 150) & (g.mdec < 210)).mean(),
                 "starts_1300_or_later_pct": 100 * g.dec_late.mean(),
                 "same_side_as_morning_pct": 100 * g.same_as_am.mean(), "at_30min_extreme_on_move_side_pct": 100 * g.at_30m_extreme.mean(),
                 "at_session_extreme_on_move_side_pct": 100 * g.at_am_extreme.mean(),
                 "already_under_way_pct (starts 12:00 + morning side + at 30-min extreme)": 100 * g.underway.mean(),
                 "pre_run_0950_1159_on_move_side_atr_median": g.pre_run_atr.median(),
                 "list_move_atr_median": g.mv_atr.median(), "left_at_1201_open_atr_median": g.left_atr.median(), "left_R_median": g.left_R.median(),
                 "gone_between_decision_and_entry_atr_mean (12:00 starts)": g.gone_before_entry[g.dec_1200].mean(),
                 "less_than_1R_left_pct": 100 * g.late_or_gone.mean(), "clean_flag_pct (not under way, >= 1R left)": 100 * g.clean.mean()}
            crow.append(r)
            P(f"  {blk} {nm}: " + "; ".join(f"{k} {v:.2f}" if isinstance(v, float) else f"{k} {v}" for k, v in r.items() if k not in ("block", "group")))
            look(1 if blk == "holdout" else 0)
        pd.DataFrame(crow).to_csv(f"{OUT}/01_capture_honesty_{blk}.csv", index=False)
        # per-session recount, name level (a name on both sides counts once; 'clean' if any of its list moves is clean)
        nm_lvl = mv.groupby(["session", "symbol"]).agg(top=("top", "first"), clean=("clean", "max"), underway=("underway", "max"),
                                                       fresh=("fresh", "first")).reset_index()
        tot_m = nm_lvl.groupby("session").size()
        hit = nm_lvl[nm_lvl.top].groupby("session").size().reindex(tot_m.index).fillna(0)
        hit_clean = nm_lvl[nm_lvl.top & nm_lvl.clean].groupby("session").size().reindex(tot_m.index).fillna(0)
        hit_notuw = nm_lvl[nm_lvl.top & ~nm_lvl.underway].groupby("session").size().reindex(tot_m.index).fillna(0)
        tot_clean = nm_lvl[nm_lvl.clean].groupby("session").size().reindex(tot_m.index).fillna(0)
        P(f"  per session: movers {tot_m.mean():.1f}; flagged {hit.mean():.1f} ({100 * (hit / tot_m).mean():.1f}%); flagged and not already under way "
          f"{hit_notuw.mean():.1f} ({100 * (hit_notuw / tot_m).mean():.1f}%); flagged, not under way AND >= 1R left at the 12:01 open "
          f"{hit_clean.mean():.1f} ({100 * (hit_clean / tot_m).mean():.1f}% of all movers; {100 * (hit_clean / tot_clean.where(tot_clean > 0)).mean():.1f}% of the movers that are 'clean' themselves)")
        # same recount for the two baselines: is the 12:00 ranker's edge an 'already running' edge?
        for bn, rk in (("R950", "rk_R950"), ("morning range", "rk_BMOV")):
            tb = u.loc[u[rk] < 50, ["session", "symbol"]].assign(tb=True)
            x = nm_lvl.merge(tb, on=["session", "symbol"], how="left").fillna({"tb": False})
            hc = x[x.tb & x.clean].groupby("session").size().reindex(tot_m.index).fillna(0)
            hu = x[x.tb & x.underway].groupby("session").size().reindex(tot_m.index).fillna(0)
            diff_clean = 100 * (hit_clean - hc) / tot_m
            diff_all = 100 * (hit - x[x.tb].groupby("session").size().reindex(tot_m.index).fillna(0)) / tot_m
            P(f"  R1200 − {bn}: all movers {fmt(ser_stats(diff_all), dec=2)}")
            P(f"  R1200 − {bn}: CLEAN flags only (points of all movers) {fmt(ser_stats(diff_clean), dec=2)} | {bn} clean hits {hc.mean():.1f}, under-way hits {hu.mean():.1f} a session")
            look(2 if blk == "holdout" else 0)
        hu12 = nm_lvl[nm_lvl.top & nm_lvl.underway].groupby("session").size().reindex(tot_m.index).fillna(0)
        extra[f"{blk}_capture"] = {"movers": float(tot_m.mean()), "flagged": float(hit.mean()), "flagged_not_underway": float(hit_notuw.mean()),
                                   "flagged_clean": float(hit_clean.mean()), "flagged_underway": float(hu12.mean())}

        # ---------------------------------------------------------------- E. size before costs vs round-trip cost
        P("\n-- E. size of the prize before costs vs cost (top 50; side unknown) --")
        g = t[t.validcl].copy()
        g["abs_R"] = np.abs(g.pxcl - g.p_e) / g.one_r                               # 12:01 open -> 15:54 close, no stop
        g["best"], g["worst"] = np.maximum(g.my_l_g, g.my_s_g), np.minimum(g.my_l_g, g.my_s_g)
        c_str = float(((g.my_l_g - g.my_l_str) + (g.my_s_g - g.my_s_str)).mean() / 2)
        c_lr8 = float(((g.my_l_g - g.my_l_lr8) + (g.my_s_g - g.my_s_lr8)).mean() / 2)
        c_q = c_lr8 + float((2 * g.hs_x_bp * g.p_e / 1e4 / g.one_r).mean())
        b, w = g.best.mean(), g.worst.mean()
        P(f"  mean |12:01 open -> close| {g.abs_R.mean():.2f}R (median {g.abs_R.median():.2f}R); with the 1R stop: right side {b:+.3f}R, wrong side {w:+.3f}R, coin flip {(b + w) / 2:+.3f}R")
        for nm, c in (("LR8", c_lr8), ("LR8-strict", c_str), ("at the quote (registered table)", c_q)):
            P(f"  cost {nm} {c:.3f}R -> side accuracy needed to break even {100 * (c - w) / (b - w):.1f}% (coin flip + {100 * ((c - w) / (b - w) - 0.5):.1f} points)")
        look(1 if blk == "holdout" else 0)
        extra[f"{blk}_breakeven"] = {"abs_R_mean": float(g.abs_R.mean()), "right_side_R": float(b), "wrong_side_R": float(w),
                                     "cost_lr8": c_lr8, "cost_strict": c_str, "cost_quote_registered": c_q}
        # hindsight: the engine's trade on the flagged movers with the side KNOWN (ceiling of the list as an input)
        fl = mv[mv.top].sort_values("mv_atr", ascending=False).drop_duplicates(["session", "symbol"])
        fl = fl.merge(t[["session", "symbol", "my_l_g", "my_s_g", "my_l_str", "my_s_str", "my_l_st", "my_s_st"]], on=["session", "symbol"], how="inner")
        fl["g"] = np.where(fl.sd > 0, fl.my_l_g, fl.my_s_g)
        fl["st"] = np.where(fl.sd > 0, fl.my_l_st, fl.my_s_st)
        P(f"  HINDSIGHT (mover AND side known; not a trade result): flagged movers, engine trade on the list side, before costs: {fmt(day_stats(fl, 'g'))}; "
          f"stop rate {100 * fl.st.mean():.1f}% | K4 'left to the best price' median {fl.left_R.median():.2f}R")
        look(1 if blk == "holdout" else 0)
        extra[f"{blk}_hindsight"] = {"engine_R_before_costs_side_known": float(fl.g.mean()), "stop_rate": float(fl.st.mean()), "k4_left_R_median": float(fl.left_R.median())}
        t.to_parquet(f"{S}/sk_costs/top_trades_{blk}.parquet")
    pd.DataFrame(rows_tf).to_csv(f"{OUT}/01_trade_forms_both_blocks.csv", index=False)
    extra["looks"] = NLOOK
    json.dump(extra, open(f"{OUT}/01_summary.json", "w"), indent=1, default=float)
    P(f"\npost-hoc looks in this script (holdout rows / cuts): {NLOOK['posthoc']}; reproductions / checks: {NLOOK['checks']}")
    open(f"{OUT}/01_out.txt", "w").write("Educational only — not financial advice\n" + BUF.getvalue())


if __name__ == "__main__":
    main()
