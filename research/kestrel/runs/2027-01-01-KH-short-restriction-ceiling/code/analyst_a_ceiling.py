"""KH-16 analyst A - lane A (the takeable ceiling), DEV block only.  Educational only - not financial advice.

Bar study on 2-year history bars (280 DEV sessions, survivor-biased).  No trade, no cost row: lane A is a count of
list rows and of move size under the short-sale restriction proxy (PREREG 4a).  Opens ONLY lists_dev.parquet,
names_dev.parquet and sessions.csv.  Every statistic row printed is counted in analyst_a/config_count.json.

The per-session functions (rows_for, REGISTERED, POSTHOC) are written so the holdout script can import them and
call them on the holdout list / names frames unchanged:  import analyst_a_ceiling as A; A.score(li, nm, ses).

Run:  /home/user/kh16-scratch/venv/bin/python code/analyst_a_ceiling.py --panel /home/user/kh16-scratch/panel
"""
from __future__ import annotations

import argparse
import json
import math
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "analyst_a")

NAME_COLS = ["session", "symbol", "in_uliq", "ref_ok", "carry", "r950", "rfrom", "t10", "t_old", "rfrom_old",
             "dn950_rank", "common", "state"]


# ----------------------------------------------------------------------------- statistics (PREREG section 6)
def day_t(x, null=0.0):
    """mcf/analytics/robust.py day_t applied to (per-session value - null)."""
    x = np.asarray(x, float) - null
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x, null=0.0, lags=5):
    """Carry t: Newey-West (Bartlett, 5 session lags) t of the mean of (value - null), sessions in date order."""
    x = np.asarray(x, float) - null
    n = len(x)
    if n <= lags + 2:
        return 0.0
    e = x - x.mean()
    v = (e @ e) / n
    for k in range(1, lags + 1):
        v += 2 * (1 - k / (lags + 1)) * (e[k:] @ e[:-k]) / n
    return 0.0 if not v > 0 else float(x.mean() / math.sqrt(v / n))


def stat_row(rid, label, per, num, den, null=0.0, n_rows=None, scale=100.0):
    """per = per-session values (Series indexed by session, NaN = session not in the row); num / den = pooled parts."""
    per = per.dropna().sort_index()
    x = per.to_numpy(float) * scale
    n = len(x)
    srt = np.sort(x)[::-1]
    ex = x - null
    tot = ex.sum()
    sd = x.std(ddof=1) if n > 1 else float("nan")
    se = sd / math.sqrt(n) if n > 1 else float("nan")
    q = lambda p: float(np.quantile(x, p)) if n else float("nan")
    return {
        "row": rid, "label": label, "n_rows": n_rows, "sessions": n, "null": null,
        "mean": float(x.mean()) if n else float("nan"),
        "pooled": float(scale * np.nansum(num) / np.nansum(den)) if den is not None and np.nansum(den) > 0 else float("nan"),
        "wo_best_day": float(srt[1:].mean()) if n > 1 else float("nan"),
        "wo_top2_days": float(srt[2:].mean()) if n > 2 else float("nan"),
        "best_day_share": float(ex.max() / tot) if n and tot > 0 else float("nan"),
        "best_day_share_vs0": float(x.max() / x.sum()) if n and x.sum() > 0 else float("nan"),
        "best_day": str(per.index[int(np.argmax(x))]) if n else "",
        "day_t": day_t(x, null), "carry_t_nw5": nw_t(x, null),
        "ci95_lo": float(x.mean() - 1.96 * se) if n > 1 else float("nan"),
        "ci95_hi": float(x.mean() + 1.96 * se) if n > 1 else float("nan"),
        "sd": float(sd), "mde_2p49": float(2.49 * se) if n > 1 else float("nan"),
        "median": q(.5), "p10": q(.1), "p25": q(.25), "p75": q(.75), "p90": q(.9), "max": q(1.0),
        "sessions_zero": int((x == 0).sum()),
    }


def ratio_row(rid, label, df, num, den, null=0.0, sessions=None):
    """Per-session sum(num) / sum(den) over the rows of df (columns named num / den), mean over sessions."""
    g = df.groupby("session")[[num, den]].sum()
    if sessions is not None:
        g = g.reindex(sessions).fillna(0.0)
    per = (g[num] / g[den]).where(g[den] > 0)
    return stat_row(rid, label, per, g[num].to_numpy(), g[den].to_numpy(), null, n_rows=int(len(df)))


# ----------------------------------------------------------------------------- frames
def prep_lists(li):
    """List rows with a reference close only (PREREG 4a: no reference = out, counted)."""
    li = li.copy()
    n_all = li.groupby("list").size()
    li = li[li.ref_ok.astype(bool)].copy()
    dropped = (n_all - li.groupby("list").size().reindex(n_all.index).fillna(0)).astype(int).to_dict()
    # S_after: the bar starting at T+1; where no bar starts then, the first later bar (BUILD section 8)
    miss = li.S_after.isna() & (li.list != "U950")
    li.loc[miss, "S_after"] = li.loc[miss, "S_after_any"]
    li["S_after"] = li.S_after.fillna(0.0)
    li["one"] = 1.0
    li["sa_frac"] = np.where(li.S > 0, li.S_after / li.S, 0.0)
    li["Sp"] = li.S_pct
    li["Sp_after"] = li.S_pct * li.sa_frac
    for c in ["blocked", "blocked_b995", "blocked_b1005", "blocked_0800", "blocked_1200", "blocked_old",
              "trip_in_move", "common", "carry", "open_under", "r950"]:
        li[c] = li[c].fillna(False).astype(bool)
    return li, dropped, int(miss.sum())


def add(li, name, mask, w="S"):
    li[name] = np.where(mask, li[w], 0.0)
    return name


# ----------------------------------------------------------------------------- the rows
def score(li_raw, nm, ses, label_tier="DEV, 2-year history bars", posthoc=True, borrow_col=None):
    """Returns (rows, counts).  borrow_col: None on DEV for the registered rows (no dated flag exists);
    the holdout script passes 'borrow_ok' on the Live tier for A14a-f."""
    li, dropped, n_fallback = prep_lists(li_raw)
    sess = sorted(li.session.unique())
    L = {k: v.copy() for k, v in li.groupby("list")}
    d = L["D950"]
    rows = []

    # -- gated
    add(d, "blkS", d.blocked)
    rows.append(ratio_row("A1", "BLK(D950): blocked size at the ideal entry, points", d, "blkS", "S", 5.0, sess))
    rows.append(ratio_row("A2", "RSIZE(D950): size under restriction, points", d, "S_after", "S", 5.0, sess))

    # A3: P(in D950 | CARRY) - P(in D950 | not CARRY), U-liq names with a reference; sessions with >= 3 carried
    u = nm[nm.in_uliq.astype(bool) & nm.ref_ok.astype(bool)].copy()
    u["carry"] = u.carry.fillna(False).astype(bool)
    u["inl"] = (u.dn950_rank.fillna(0) >= 1) & (u.dn950_rank.fillna(0) <= 25)
    g = u.groupby(["session", "carry"]).inl.agg(["sum", "size"]).unstack("carry").reindex(sess).fillna(0)
    nc, hc = g[("size", True)], g[("sum", True)]
    nn, hn = g[("size", False)], g[("sum", False)]
    ok3 = nc >= 3
    per = (hc / nc - hn / nn).where(ok3)
    r = stat_row("A3", "P(in D950 | CARRY) - P(in D950 | not CARRY), points; sessions with >= 3 carried", per,
                 None, None, 0.0, n_rows=int(nc[ok3].sum()))
    r["pooled"] = float(100 * (hc[ok3].sum() / nc[ok3].sum() - hn[ok3].sum() / nn[ok3].sum()))
    r["level_carry"] = float(100 * (hc / nc)[ok3].mean())
    r["level_not_carry"] = float(100 * (hn / nn)[ok3].mean())
    r["carried_rows_on_list"] = int(hc[ok3].sum())
    rows.append(r)

    # -- A4a-d row shares
    st = d.state.astype(str)
    for rid, lab, m in [("A4a", "D950 rows restricted at the ideal entry, % of rows", d.blocked),
                        ("A4b", "  of them CARRY", d.blocked & (st == "CARRY")),
                        ("A4c", "  of them OPEN-UNDER", d.blocked & (st == "OPEN-UNDER")),
                        ("A4d", "  of them tripped before t0 (INTRADAY)", d.blocked & (st == "INTRADAY"))]:
        add(d, "m_" + rid, m, "one")
        rows.append(ratio_row(rid, lab, d, "m_" + rid, "one", 0.0, sess))
    # -- A5
    ride = ~d.blocked & d.trip_in_move
    add(d, "m_A5", ride, "one")
    r = ratio_row("A5", "D950 rows not blocked that trip between t0 and t1 (held short rides through), % of all rows",
                  d, "m_A5", "one", 0.0, sess)
    add(d, "rideS", ride)
    r2 = ratio_row("A5s", "", d, "rideS", "S", 0.0, sess)
    add(d, "rideSa", ride, "S_after")
    r3 = ratio_row("A5sa", "", d, "rideSa", "S", 0.0, sess)
    r["size_share_whole_S_mean"], r["size_share_whole_S_pooled"] = r2["mean"], r2["pooled"]
    r["size_share_after_trip_mean"], r["size_share_after_trip_pooled"] = r3["mean"], r3["pooled"]
    rows.append(r)

    # -- A6a-c, the 09:50 view on CAT
    c = L["CAT"]
    early = c.t0 < 20
    add(c, "earlyS", early)
    rows.append(ratio_row("A6a", "CAT size in rows decided before 09:50, % of CAT size", c, "earlyS", "S", 0.0, sess))
    rem_early = ((c.c950 - c.f_lo950w) / c.atr14).clip(lower=0).fillna(0.0)
    c["REM"] = np.where(early, rem_early, c.S)
    r = ratio_row("A6b", "CAT size still ahead at 09:50 (early rows: 09:49 close to the low from 09:50 to the window "
                  "end; later rows: S), % of CAT size", c, "REM", "S", 0.0, sess)
    add(c, "REMe", early, "REM")
    r2 = ratio_row("A6b_e", "", c[early], "REMe", "S", 0.0, sess)
    r["early_rows_only_mean"], r["early_rows_only_pooled"] = r2["mean"], r2["pooled"]
    rows.append(r)
    add(c, "REMr", c.r950, "REM")
    rows.append(ratio_row("A6c", "of the CAT size still ahead at 09:50, % in names restricted at 09:50", c, "REMr",
                          "REM", 0.0, sess))

    # -- A7a-h
    for rid, rid2, k in [("A7a", "A7b", "CAT"), ("A7c", "A7d", "D950pct"), ("A7e", "A7f", "W950pct")]:
        x = L[k]
        add(x, "blkS", x.blocked)
        rows.append(ratio_row(rid, f"BLK({k}), atr14-unit size, points", x, "blkS", "S", 0.0, sess))
        rows.append(ratio_row(rid2, f"RSIZE({k}), atr14-unit size, points", x, "S_after", "S", 0.0, sess))
    rows.append(ratio_row("A7g", "RSIZE(DAYDN), points", L["DAYDN"], "S_after", "S", 0.0, sess))
    rows.append(ratio_row("A7h", "RSIZE(DAYDNpct), atr14-unit size, points", L["DAYDNpct"], "S_after", "S", 0.0, sess))

    # -- A9 common rows only
    dc = d[d.common]
    rows.append(ratio_row("A9a", "A1 on common rows only", dc, "blkS", "S", 0.0, sess))
    rows.append(ratio_row("A9b", "A2 on common rows only", dc, "S_after", "S", 0.0, sess))
    # -- A10, A11, A16a-b: line variants
    for rid, lab, col in [("A10a", "A1 with the line at 0.995 x L (deeper)", "blocked_b995"),
                          ("A10b", "A1 with the line at 1.005 x L (shallower)", "blocked_b1005"),
                          ("A11", "A1 with the OLD flag (last minute bar reference, no re-trigger)", "blocked_old"),
                          ("A16a", "control: A1 with the line at -8%", "blocked_0800"),
                          ("A16b", "control: A1 with the line at -12%", "blocked_1200")]:
        add(d, "v_" + rid, d[col])
        rows.append(ratio_row(rid, lab, d, "v_" + rid, "S", 0.0, sess))
    # A11 count of trigger events that change (U-liq names with a reference)
    new_t, old_t = u.t10.to_numpy() >= 0, u.t_old.to_numpy() != -1
    new_r, old_r = u.rfrom.to_numpy() >= 0, u.rfrom_old.to_numpy() >= 0
    a11 = {"uliq_rows": int(len(u)), "trip_today_new": int(new_t.sum()), "trip_today_old": int(old_t.sum()),
           "trip_new_only": int((new_t & ~old_t).sum()), "trip_old_only": int((~new_t & old_t).sum()),
           "trip_both_minute_differs": int((new_t & old_t & (u.t10.to_numpy() != u.t_old.to_numpy())).sum()),
           "restricted_any_new": int(new_r.sum()), "restricted_any_old": int(old_r.sum()),
           "restricted_new_only": int((new_r & ~old_r).sum()), "restricted_old_only": int((~new_r & old_r).sum()),
           "d950_rows_blocked_new_only": int((d.blocked & ~d.blocked_old).sum()),
           "d950_rows_blocked_old_only": int((~d.blocked & d.blocked_old).sum())}
    # -- A13 base rate
    base = u.groupby("session").r950.agg(lambda s: s.fillna(False).astype(bool).mean()).reindex(sess)
    lst = d.groupby("session").blocked.mean().reindex(sess)
    r = stat_row("A13", "restricted share of D950 rows at the ideal entry minus restricted share of all U-liq names "
                 "at 09:50, points", lst - base, None, None, 0.0, n_rows=int(len(d)))
    r["pooled"] = float(100 * (d.blocked.mean() - u.r950.fillna(False).astype(bool).mean()))
    r["level_list"], r["level_base"] = float(100 * lst.mean()), float(100 * base.mean())
    rows.append(r)
    # -- A16c up mirror
    up = L["U950"]
    add(up, "blkS", up.blocked)
    rows.append(ratio_row("A16c", "control: U950 size in rows in the +10% mirror state at the ideal entry (no rule "
                          "exists), points", up, "blkS", "S", 0.0, sess))

    # -- A14a-f (needs a borrow flag: dated flag on the Live tier only)
    def a14(col, tag, sl):
        dd = d[d.session.isin(sl)].copy()
        known = dd[col.replace("_borrow_ok", "_known").replace("borrow_ok", "borrow_known")].fillna(False).astype(bool)
        ok = dd[col].fillna(False).astype(bool) & known
        out = []
        add(dd, "nb", ~ok, "one"); out.append(ratio_row(f"A14a{tag}", "D950 rows not BORROW_OK, % of rows", dd, "nb", "one", 0.0, sl))
        add(dd, "nbS", ~ok); out.append(ratio_row(f"A14b{tag}", "the same by size", dd, "nbS", "S", 0.0, sl))
        add(dd, "both", dd.blocked & ~ok, "one"); out.append(ratio_row(f"A14c{tag}", "rows restricted at the entry AND not BORROW_OK, % of rows", dd, "both", "one", 0.0, sl))
        add(dd, "take", ~dd.blocked & ok); out.append(ratio_row(f"A14d{tag}", "TAKE: size share of D950 TAKEABLE at the ideal entry (final ceiling)", dd, "take", "S", 0.0, sl))
        add(dd, "unk", ~known, "one"); out.append(ratio_row(f"A14e{tag}", "rows with borrow unknown, % of rows", dd, "unk", "one", 0.0, sl))
        gg = dd.assign(nb=(~ok).astype(float)).groupby(["session", "blocked"]).nb.agg(["sum", "size"]).unstack("blocked").reindex(sl)
        has = gg[("size", True)].fillna(0) > 0
        per = (gg[("sum", True)] / gg[("size", True)] - gg[("sum", False)] / gg[("size", False)]).where(has)
        r = stat_row(f"A14f{tag}", "not-BORROW_OK share among restricted rows minus among unrestricted rows, points; "
                     "sessions with >= 1 restricted row", per, None, None, 0.0, n_rows=int(len(dd)))
        b = dd.blocked.to_numpy()
        r["pooled"] = float(100 * ((~ok)[b].mean() - (~ok)[~b].mean())) if b.any() else float("nan")
        out.append(r)
        return out

    if borrow_col is not None:
        sl = [s for s in sess if d[d.session == s][borrow_col.replace("borrow_ok", "borrow_known")].any()]
        rows += a14(borrow_col, "", sl)

    reg = len(rows)
    post = []
    if posthoc:
        # P1-P3: A1 by state (parts sum to A1)
        for rid, lab, s_ in [("PH1", "A1 part: CARRY", "CARRY"), ("PH2", "A1 part: OPEN-UNDER", "OPEN-UNDER"),
                             ("PH3", "A1 part: tripped before t0", "INTRADAY")]:
            add(d, rid, d.blocked & (st == s_))
            post.append(ratio_row(rid, lab, d, rid, "S", 0.0, sess))
        # P4-P9: A1 and A2 by the 09:50 state
        s950 = ses.set_index("session").S950
        for k, stt in enumerate(["up", "flat", "down"]):
            sl = [s for s in sess if s950.get(s) == stt]
            dd = d[d.session.isin(sl)]
            post.append(ratio_row(f"PH{4 + k}", f"A1 on S950 {stt}-state sessions", dd, "blkS", "S", 0.0, sl))
            post.append(ratio_row(f"PH{7 + k}", f"A2 on S950 {stt}-state sessions", dd, "S_after", "S", 0.0, sl))
        # P10-P14: %-ranked lists weighted by % size instead of atr14 units
        for rid, rid2, k in [("PH10", "PH11", "D950pct"), ("PH12", "PH13", "W950pct")]:
            x = L[k]
            add(x, "blkP", x.blocked, "Sp")
            post.append(ratio_row(rid, f"BLK({k}) weighted by % size", x, "blkP", "Sp", 0.0, sess))
            post.append(ratio_row(rid2, f"RSIZE({k}) weighted by % size", x, "Sp_after", "Sp", 0.0, sess))
        post.append(ratio_row("PH14", "RSIZE(DAYDNpct) weighted by % size", L["DAYDNpct"], "Sp_after", "Sp", 0.0, sess))
        # P15-P16: today-only parts on both sides (no carry), down list against the up mirror
        add(d, "PH15", d.blocked & ~d.carry)
        post.append(ratio_row("PH15", "A1 without CARRY rows in the numerator (today's fall only)", d, "PH15", "S", 0.0, sess))
        add(up, "PH16", up.blocked & ~up.carry_up.fillna(False).astype(bool))
        post.append(ratio_row("PH16", "A16c without carried-up rows in the numerator (today's rise only)", up, "PH16", "S", 0.0, sess))
        # P17: A5 among not-blocked rows
        nbk = d[~d.blocked]
        post.append(ratio_row("PH17", "A5 with not-blocked rows as the denominator", nbk, "m_A5", "one", 0.0, sess))
        # P18-P19: DEV parts (fit 100 / score 175 sessions of KH-06's ranker split; stability only)
        for rid, part in [("PH18", "fit"), ("PH19", "score")]:
            sl = [s for s in sess if ses.set_index("session").dev_part.get(s) == part]
            if sl:
                post.append(ratio_row(rid, f"A1 on DEV part '{part}'", d[d.session.isin(sl)], "blkS", "S", 0.0, sl))
        # P20-P25: A14a-f with the 2026-10-07 snapshot applied BACKWARD (not a dated flag; code dry run, NOT a result)
        if "bw_borrow_ok" in d.columns:
            for r in a14("bw_borrow_ok", "_bw", sess):
                r["row"] = "PH%d" % (20 + len([q for q in post if q["row"].startswith("PH2") and len(q["row"]) == 4]))
                r["label"] += " [2026-10-07 snapshot applied backward: NOT a dated flag]"
                post.append(r)
        # P26-P27: without the single heaviest session family: sessions with > 100 carried U-liq names
        heavy = set(nc[nc > 100].index)
        sl = [s for s in sess if s not in heavy]
        post.append(ratio_row("PH26", f"A1 without the {len(heavy)} sessions with > 100 carried U-liq names",
                              d[d.session.isin(sl)], "blkS", "S", 0.0, sl))
        post.append(ratio_row("PH27", f"A2 without those {len(heavy)} sessions", d[d.session.isin(sl)], "S_after", "S", 0.0, sl))
        # P28: bound - the D950 rows without a reference close put back as BLOCKED (worst case for the ceiling)
        dr = li_raw[li_raw.list == "D950"].copy()
        dr["blkS"] = np.where(dr.blocked.fillna(False).astype(bool) | ~dr.ref_ok.astype(bool), dr.S, 0.0)
        post.append(ratio_row("PH28", "A1 upper bound: rows without a reference close counted as blocked", dr,
                              "blkS", "S", 0.0, sess))
    for r in rows:
        r["kind"] = "gated" if r["row"] in ("A1", "A2", "A3") else "descriptive"
    for r in post:
        r["kind"] = "post hoc"
    for r in rows + post:
        r["tier"] = label_tier
    counts = {"registered_rows_scored": reg, "posthoc_rows_scored": len(post), "total": reg + len(post),
              "sessions": len(sess), "list_rows_without_reference_dropped": dropped,
              "S_after_fallback_to_first_later_bar": n_fallback, "a11_trigger_changes": a11,
              "a3_sessions_with_3_carried": int(ok3.sum()),
              "d950_rows_per_session_min": int(d.groupby("session").size().min()),
              "d950_rows": int(len(d)), "d950_blocked_rows": int(d.blocked.sum()),
              "d950_trip_in_move_rows": int((~d.blocked & d.trip_in_move).sum()),
              "d950_common_rows": int(d.common.sum())}
    # per-session table for the primary list (spread)
    ps = d.groupby("session").agg(S=("S", "sum"), blkS=("blkS", "sum"), S_after=("S_after", "sum"),
                                  rows=("one", "sum"), blocked_rows=("blocked", "sum")).reindex(sess)
    ps["BLK"], ps["RSIZE"] = 100 * ps.blkS / ps.S, 100 * ps.S_after / ps.S
    ps["n_carry_uliq"] = nc
    counts["d950_spread"] = {"sessions_BLK_0": int((ps.BLK == 0).sum()), "sessions_BLK_ge_5": int((ps.BLK >= 5).sum()),
                             "sessions_BLK_ge_10": int((ps.BLK >= 10).sum()), "sessions_BLK_ge_20": int((ps.BLK >= 20).sum()),
                             "sessions_RSIZE_ge_15": int((ps.RSIZE >= 15).sum()),
                             "sessions_without_a_common_row": int(len(sess) - d[d.common].session.nunique())}
    ps["S950"] = [ses.set_index("session").S950.get(s) for s in sess]
    return rows + post, counts, ps


def self_check(li, nm):
    """Independent recomputation of `blocked` and of S_after for D950 from the names file (bug guard, no new row)."""
    d = li[(li.list == "D950") & li.ref_ok.astype(bool)].merge(
        nm[["session", "symbol", "rfrom", "t10", "o_aft10"]], on=["session", "symbol"], suffixes=("", "_n"))
    b = (d.rfrom_n >= 0) & (d.t0 >= d.rfrom_n)
    mid = ~b & (d.t10_n >= d.t0) & (d.t10_n < d.t1) & (d.t10_n >= 0)
    sa = np.where(b, d.S, np.where(mid, np.maximum(0, np.minimum(d.dec_px, d.o_aft10_n) - d.ext_px) / d.atr14, 0.0))
    return {"rows": int(len(d)), "blocked_diff": int((b != d.blocked.astype(bool)).sum()),
            "S_after_max_abs_diff": float(np.nanmax(np.abs(sa - d.S_after.fillna(0).to_numpy())))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", default="/home/user/kh16-scratch/panel")
    a = ap.parse_args()
    P = a.panel.rstrip("/") + "/"
    os.makedirs(OUT, exist_ok=True)
    ses = pd.read_csv(P + "sessions.csv", keep_default_na=False)
    li = pd.read_parquet(P + "lists_dev.parquet")                   # DEV only
    nm = pd.read_parquet(P + "names_dev.parquet", columns=NAME_COLS + ["o_aft10"])
    assert li.session.max() <= "2026-05-21" and nm.session.max() <= "2026-05-21" and li.session.min() >= "2025-04-07"
    chk = self_check(li, nm)
    rows, counts, ps = score(li, nm, ses)
    counts["self_check"] = chk
    a1 = [r for r in rows if r["row"] == "A1"][0]
    print(f"MDE of the primary cell A1 on DEV (2.49 x sd / sqrt(sessions)): {a1['mde_2p49']:.2f} points "
          f"(sd {a1['sd']:.2f}, {a1['sessions']} sessions)")
    t = pd.DataFrame(rows)
    first = ["row", "kind", "label", "tier", "n_rows", "sessions", "null", "mean", "pooled", "wo_best_day",
             "wo_top2_days", "best_day_share", "best_day_share_vs0", "best_day", "day_t", "carry_t_nw5", "ci95_lo", "ci95_hi", "sd",
             "mde_2p49", "median", "p10", "p25", "p75", "p90", "max", "sessions_zero"]
    t = t[first + [c for c in t.columns if c not in first]]
    t.to_csv(os.path.join(OUT, "dev_rows.csv"), index=False, float_format="%.4f")
    ps.round(4).to_csv(os.path.join(OUT, "dev_per_session_d950.csv"))
    json.dump(counts, open(os.path.join(OUT, "config_count.json"), "w"), indent=1)
    pd.set_option("display.width", 250, "display.max_rows", 200, "display.max_colwidth", 60)
    print(t[["row", "kind", "n_rows", "sessions", "mean", "pooled", "wo_best_day", "wo_top2_days", "best_day_share",
             "day_t", "carry_t_nw5", "ci95_lo", "ci95_hi", "median", "p90", "max", "sessions_zero"]].round(2).to_string(index=False))
    print(json.dumps(counts, indent=1))
    ex = t[["row"] + [c for c in t.columns if c not in first]].dropna(how="all", subset=[c for c in t.columns if c not in first])
    print(ex.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
