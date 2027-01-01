# Educational only — not financial advice
"""KH-16 freeze + single HOLDOUT run (PREREG section 9; FROZEN.md sections 3-4).

  PY=/home/user/kh16-scratch/venv/bin/python
  $PY freeze_holdout.py dry --out <scratch folder>   # DEV files only (the last 53 DEV sessions stand in for the Live
                                                     # tier, the backward snapshot for the dated flag; A8 / A15 on
                                                     # synthetic frames).  A code-path check: its numbers are NOT results.
  $PY freeze_holdout.py holdout                      # ONCE: verifies the frozen hashes, takes holdout/RUN_ONCE.json
                                                     # (exclusive create), scores every pre-registered row on the
                                                     # HOLDOUT block with the analysts' frozen scorers, writes holdout/*.

Nothing is fitted, ranked or re-windowed here.  Lane A = analyst_a_ceiling.score, lane B = analyst_b_stall.score_block,
lane C = analyst_c_capture.score_lane_c, all imported unchanged (hashes checked).  New code in this file: the session
split, rows A8a-c and A15 (analyst-A spec items 11-12), the DEV-beside-HOLDOUT join and the verdict arithmetic of
FROZEN.md section 4.  No simulator: lane C's R columns are the builder's (engine "bar study", KH-04 bar-return event
study with costs; LR8 via mcf.costs, asserted at build).

Source labels: DEV = bar study on 2-year history bars (280 sessions).  HOLDOUT = bar study, 2026-06-01..2026-12-23,
141 sessions = 88 on 2-year history bars (to 2026-10-05) + 53 on Live session bars (from 2026-10-06).
Locked block 2024-11-01..2025-02-28: never read (every frame is asserted inside the holdout dates).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import analyst_a_ceiling as A      # noqa: E402
import analyst_b_stall as S        # noqa: E402
import analyst_c_capture as C      # noqa: E402

HEAD = "Educational only — not financial advice"
PANEL = "/home/user/kh16-scratch/panel/"
HO0, HO1 = "2026-06-01", "2026-12-23"
T_GATE, T_SURPRISE = 2.50, 3.2

FROZEN_FILES = {
    "PREREG.md": "479060b715d68e3127a9e2e7a20a6e826852cf2b054fc8679666a9676f2ff816",
    "code/analyst_a_ceiling.py": "fa7fd10a1ffc0d9a763ef0b72586280871889f67a94d50334564192c33a5257b",
    "code/analyst_b_stall.py": "1089416ac86f1a9981fc4ec5a1b3d79888d515b9566a1fe7cd0f6aa595f1f28f",
    "code/analyst_c_capture.py": "6ccc573d7ee21228f617c0418c30cdd3c64471f99d30449b8117fb51522c44be",
    "code/build_kh16.py": "a8de88db98ff3b6cd0f3989a84ca0545e3dd4825c3f3181b950f17630e1be3b6",
    "analyst_a/dev_rows.csv": "27d03da1fa239935abfb88a9e32597479132c02557be5faac5a66a25439eeee0",
    "analyst_b/dev_rows.csv": "dbbe622a69fe95806ef2f2ad9773dfd54d50563048f431c5398b27889bc3f583",
    "analyst_c/dev_rows.csv": "3120a6c1a4e43415da5cbe3f2395634f9eb987317e17184a10d1cb32658a1b49",
    "analyst_c/dev_trade_rows.csv": "961a4d6ccc51dc8dfb5be00a5a5af716ae4dfb76d989b025d44d5631ca30d517",
}
PANEL_FILES = {  # first 12 characters, BUILD.md section 1
    "sessions.csv": "ac2989210df8", "holdout_outcomes_names.parquet": "6e842b93bb0c",
    "holdout_outcomes_lists.parquet": "3ad64f294069", "holdout_outcomes_events.parquet": "8dde41e093fa",
    "holdout_outcomes_pairs.parquet": "4024eb34634f", "holdout_outcomes_plive.parquet": "cceb372a412c",
    "holdout_outcomes_a15_shortvol.parquet": "7964524ee6b7",
}
B_NAME_COLS = ["session", "symbol", "in_uliq", "ref_ok", "carry", "carry_up", "common", "atr14", "pc", "lo20", "rfrom",
               "o950x", "c1019", "c950", "c1554", "pd_low_ratio", "pd_high_ratio", "tier"]
LANE_A_ROWS = (["A1", "A2", "A3", "A4a", "A4b", "A4c", "A4d", "A5", "A6a", "A6b", "A6c"] + ["A7" + c for c in "abcdefgh"]
               + ["A8a", "A8b", "A8c", "A9a", "A9b", "A10a", "A10b", "A11", "A12", "A13"] + ["A14" + c for c in "abcdef"]
               + ["A15", "A16a", "A16b", "A16c"])
LANE_B_ROWS = ["B%d" % k for k in range(1, 28)]
LANE_C_ROWS = ["C1", "C2a", "C2b", "C2c", "C2d", "C3", "C4", "C-T1", "C-T2", "C-T3", "C5", "C6a", "C6b", "C7"]
assert len(LANE_A_ROWS) == 39 and len(LANE_B_ROWS) == 27 and len(LANE_C_ROWS) == 14


class Tee:
    def __init__(self, path):
        self.f, self.o = open(path, "w"), sys.stdout

    def write(self, s):
        self.o.write(s)
        self.f.write(s)

    def flush(self):
        self.o.flush()
        self.f.flush()


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def verify():
    out = {"files": {}, "panel": {}}
    for f, want in FROZEN_FILES.items():
        got = sha(os.path.join(RUN, f))
        assert got == want, f"frozen file changed: {f}"
        out["files"][f] = got
    for f, want in PANEL_FILES.items():
        got = sha(PANEL + f)
        assert got.startswith(want), f"panel file changed: {f}"
        out["panel"][f] = got
    out["this_script"] = sha(os.path.abspath(__file__))
    return out


def fnum(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return float("nan")
    return x


# ----------------------------------------------------------------------------- A8, A15 (analyst-A spec items 11-12)
def a8_rows(pl: pd.DataFrame) -> tuple[list, dict]:
    """Stored Live catalogue down rows: share restricted at their decision minute, per set (Live list, Live session
    bars).  Rows kept: good_session, in_pack, finite pc.  Per session then mean; pooled beside; before / from 09:50
    shown apart as splits of the counted row."""
    pl = pl.copy()
    for c in ("good_session", "in_pack", "blocked", "before_0950"):
        pl[c] = pl[c].fillna(False).astype(bool)
    ref = np.isfinite(pl.pc.to_numpy(float))
    cnt = {"rows_in_file": int(len(pl)), "rows_not_good_session": int((~pl.good_session).sum()),
           "rows_good_not_in_pack": int((pl.good_session & ~pl.in_pack).sum()),
           "rows_good_in_pack_no_reference": int((pl.good_session & pl.in_pack & ~ref).sum()), "by_set": {}}
    g = pl[pl.good_session & pl.in_pack & ref].copy()
    g["b"], g["one"] = g.blocked.astype(float), 1.0
    rows = []
    for rid, st in (("A8a", "all"), ("A8b", "tradable"), ("A8c", "lite-1m")):
        d = g[g["set"] == st]
        a = pl[(pl["set"] == st) & pl.good_session]
        cnt["by_set"][st] = {"rows_good_session": int(len(a)), "rows_scored": int(len(d)),
                             "rows_without_reference_or_pack": int(len(a) - len(d)), "sessions": int(d.session.nunique()),
                             "blocked_rows": int(d.blocked.sum()), "before_0950_rows": int(d.before_0950.sum())}
        for suf, dd, lab in (("", d, "all decision times"), ("_pre0950", d[d.before_0950], "decided before 09:50"),
                             ("_from0950", d[~d.before_0950], "decided at or after 09:50")):
            if not len(dd):
                rows.append({"row": rid + suf, "label": f"P-live set '{st}', {lab}: no rows", "n_rows": 0, "sessions": 0})
                continue
            r = A.ratio_row(rid + suf, f"P-live set '{st}': stored down rows restricted at their decision minute, "
                            f"% of rows; {lab}", dd, "b", "one", 0.0, None)
            rows.append(r)
    for r in rows:
        r["kind"] = "descriptive" if "_" not in r["row"] else "split"
        r["tier"] = "HOLDOUT, Live list, Live session bars"
    return rows, cnt


def a15_row(sv: pd.DataFrame) -> tuple[dict, dict]:
    """Short-exempt validity ratio.  Rows: good_session, in_pack, finite pc, short_volume > 0.  Per session
    E(group) = sum short_exempt_volume / sum short_volume; ratio = E(proxy_restricted) / E(others); sessions with
    >= 5 restricted names.  A15 = mean of per-session ratios; pooled and median beside.  t against 1.0."""
    sv = sv.copy()
    for c in ("good_session", "in_pack", "proxy_restricted"):
        sv[c] = sv[c].fillna(False).astype(bool)
    k = sv[sv.good_session & sv.in_pack & np.isfinite(sv.pc.to_numpy(float)) & (sv.short_volume > 0)]
    g = k.groupby(["session", "proxy_restricted"]).agg(ex=("short_exempt_volume", "sum"), sv=("short_volume", "sum"),
                                                       n=("symbol", "size")).unstack("proxy_restricted")
    for col in (("ex", True), ("sv", True), ("n", True), ("ex", False), ("sv", False), ("n", False)):
        if col not in g.columns:
            g[col] = 0.0
    g = g.fillna(0.0)
    er, eo = g[("ex", True)] / g[("sv", True)], g[("ex", False)] / g[("sv", False)]
    ok = (g[("n", True)] >= 5) & (eo > 0)
    ratio = (er / eo).where(ok)
    r = A.stat_row("A15", "short-exempt volume / short volume in names the proxy calls restricted, over the same in "
                   "all other names (prior-session FINRA file); sessions with >= 5 restricted names", ratio, None,
                   None, 1.0, n_rows=int(g[("n", True)][ok].sum()), scale=1.0)
    u = g[ok]
    r["pooled"] = float((u[("ex", True)].sum() / u[("sv", True)].sum()) / (u[("ex", False)].sum() / u[("sv", False)].sum())) \
        if len(u) else float("nan")
    r["level_restricted"] = float(er[ok].mean()) if ok.any() else float("nan")
    r["level_others"] = float(eo[ok].mean()) if ok.any() else float("nan")
    r["kind"], r["tier"] = "descriptive", "HOLDOUT, borrow-file sessions (FINRA short volume of the prior session)"
    cnt = {"rows_in_file": int(len(sv)), "rows_kept": int(len(k)), "sessions_with_rows": int(k.session.nunique()),
           "sessions_scored": int(ok.sum()), "restricted_names_scored": int(g[("n", True)][ok].sum()),
           "other_names_scored": int(g[("n", False)][ok].sum()),
           "per_session": {str(s): {"ratio": fnum(ratio.get(s)), "E_restricted": fnum(er.get(s)), "E_others": fnum(eo.get(s)),
                                    "n_restricted": int(g[("n", True)].get(s)), "n_others": int(g[("n", False)].get(s))}
                           for s in g.index}}
    return r, cnt


# ----------------------------------------------------------------------------- unified long table (DEV beside HOLDOUT)
def uni(lane, row, block, src, kind="") -> dict:
    g = lambda *ks: next((src[k] for k in ks if k in src and src[k] is not None and not (isinstance(src[k], float) and math.isnan(src[k]))), float("nan"))  # noqa: E731
    return {"lane": lane, "row": row, "block": block, "kind": kind, "label": src.get("label", src.get("what", "")),
            "unit": src.get("unit", ""), "null": g("null"), "n": g("n_rows", "n"), "sessions": g("sessions"),
            "mean": g("mean", "avg_R"), "pooled": g("pooled"), "day_mean": g("day_mean_R"),
            "wo_best_day": g("wo_best_day", "wo_best", "avg_R_wo_best"),
            "wo_top2_days": g("wo_top2_days", "wo_top2", "avg_R_wo_top2"), "best_day_share": g("best_day_share"),
            "best_day_share_of_sum": g("best_day_share_vs0"),
            "day_t": g("day_t"), "carry_t": g("carry_t_nw5", "nw_t", "carry_t"), "ci_lo": g("ci95_lo", "ci_lo"),
            "ci_hi": g("ci95_hi", "ci_hi"), "mean_bp": g("mean_bp"), "median": g("median", "median_session"),
            "S950": src.get("S950", ""), "cost": src.get("cost", "") if isinstance(src.get("cost", ""), str) else "",
            "stop_rate": g("stop_rate"), "cost_lr8_bp": g("cost_lr8_bp"), "cost_lr8_R": g("cost_lr8_R")}


def fmt(x, d=2, pct=False):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "n/a"
    if pct:
        return f"{100 * x:.0f}%"
    s = f"{x:,.{d}f}"
    return s.replace("-", "−")


def md_table(df: pd.DataFrame, d: int, extra=()) -> str:
    cols = ["row", "block"] + list(extra) + ["n", "sessions", "mean", "pooled", "w/o best day", "w/o top 2", "best-day share",
                                             "day t", "carry t", "95% interval"]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples():
        share = "n/a" if not (isinstance(r.best_day_share, float) and 0 <= r.best_day_share <= 1) else fmt(r.best_day_share, pct=True)
        ci = "n/a" if (isinstance(r.ci_lo, float) and math.isnan(r.ci_lo)) else f"{fmt(r.ci_lo, d)} .. {fmt(r.ci_hi, d)}"
        cells = [r.row, r.block] + [str(getattr(r, e)) for e in extra] + [
            fmt(r.n, 0), fmt(r.sessions, 0), "**" + fmt(r.mean, d) + "**", fmt(r.pooled, d), fmt(r.wo_best_day, d),
            fmt(r.wo_top2_days, d), share, fmt(r.day_t, 2), fmt(r.carry_t, 2), ci]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


# ----------------------------------------------------------------------------- the run
def run(mode: str, out: str) -> None:
    dry = mode == "dry"
    ses = pd.read_csv(PANEL + "sessions.csv", keep_default_na=False)
    if dry:
        f = {k: PANEL + k + "_dev.parquet" for k in ("names", "lists", "events", "pairs")}
        good = ses[(ses.block == "dev") & (ses.scored.astype(str) == "True")].session.tolist()
        lo, hi = "2025-04-07", "2026-05-21"
        ses = ses.copy()
        fake_live = good[-53:]                                      # code-path stand-in only
        ses.loc[ses.session.isin(fake_live), "tier"] = "live"
        ses.loc[ses.session.isin(fake_live[1:]), "borrow_snap_date"] = "dry"
        ses.loc[ses.session.isin(fake_live[5:9]), "borrow_built_after_0950"] = "True"
    else:
        f = {k: PANEL + "holdout_outcomes_" + k + ".parquet" for k in ("names", "lists", "events", "pairs")}
        good = ses[(ses.block == "holdout") & (ses.scored.astype(str) == "True")].session.tolist()
        lo, hi = HO0, HO1
        assert len(good) == 141, len(good)
    tier_of = ses.set_index("session").tier.to_dict()
    s_live = [s for s in good if tier_of[s] == "live"]
    s_2y = [s for s in good if tier_of[s] == "2y"]
    sb = ses.set_index("session")
    s_snap = [s for s in s_live if str(sb.borrow_snap_date.get(s, "")) != ""]
    s_0950 = [s for s in s_snap if str(sb.borrow_built_after_0950.get(s, "")) == "True"]
    if not dry:
        assert (len(s_2y), len(s_live), len(s_snap)) == (88, 53, 52), (len(s_2y), len(s_live), len(s_snap))
    print(f"mode {mode}: sessions {len(good)} = 2y {len(s_2y)} + live {len(s_live)}; live with a dated snapshot "
          f"{len(s_snap)}; snapshot built at or after 09:50: {s_0950}")

    ncols = sorted(set(A.NAME_COLS) | set(B_NAME_COLS) | set(C.COLS))
    nm = pd.read_parquet(f["names"], columns=ncols)
    li = pd.read_parquet(f["lists"])
    ev = pd.read_parquet(f["events"])
    pr = pd.read_parquet(f["pairs"])
    for name, d in (("names", nm), ("lists", li), ("events", ev), ("pairs", pr)):
        assert d.session.min() >= lo and d.session.max() <= hi, name                 # holdout dates only; locked block far away
        assert d.session.min() >= "2025-03-01"
    nm, li, ev, pr = (d[d.session.isin(good)].reset_index(drop=True) for d in (nm, li, ev, pr))
    if dry:                                                                           # stand-ins, code path only
        for d in (nm, li):
            d["tier"] = d.session.map(tier_of)
            d["borrow_ok"] = np.where(d.session.isin(s_snap), d.bw_borrow_ok.fillna(False).astype(bool), False)
            d["borrow_known"] = np.where(d.session.isin(s_snap), d.bw_known.fillna(False).astype(bool), False)
        ev["tier"] = ev.session.map(tier_of)
    counts: dict = {"mode": mode, "sessions": {"all": len(good), "2y": len(s_2y), "live": len(s_live),
                                               "live_with_dated_snapshot": len(s_snap),
                                               "snapshot_built_at_or_after_0950": s_0950},
                    "frame_rows": {"names": int(len(nm)), "lists": int(len(li)), "events": int(len(ev)), "pairs": int(len(pr))}}
    U: list[dict] = []          # unified long table
    n_stat_rows = 0

    # ======================= Lane A =======================
    print("\n=== LANE A ===")
    ra_live, ca_live, ps_live = A.score(li[li.session.isin(s_live)], nm[nm.session.isin(s_live)], ses,
                                        label_tier="HOLDOUT, Live session bars", posthoc=False, borrow_col="borrow_ok")
    ra_2y, ca_2y, ps_2y = A.score(li[li.session.isin(s_2y)], nm[nm.session.isin(s_2y)], ses,
                                  label_tier="HOLDOUT, 2-year history bars (survivor-biased)", posthoc=False, borrow_col=None)
    s_ex = [s for s in s_live if s not in s_0950]
    ra_ex, _, _ = A.score(li[li.session.isin(s_ex)], nm[nm.session.isin(s_ex)], ses,
                          label_tier="HOLDOUT, Live session bars, without sessions whose snapshot was built at or after 09:50",
                          posthoc=False, borrow_col="borrow_ok")
    ra_ex = [dict(r, row=r["row"] + "_ex0950", kind="split") for r in ra_ex if r["row"].startswith("A14")]
    a12 = dict([r for r in ra_2y if r["row"] == "A1"][0], row="A12",
               label="A1 on the 88 HOLDOUT sessions of 2-year history bars (survivor-biased)", kind="descriptive")
    if dry:
        rng = np.random.default_rng(0)
        n = 600
        pl = pd.DataFrame({"session": rng.choice(s_live[:30], n), "set": rng.choice(["all", "tradable", "lite-1m", "lite-5m"], n),
                           "good_session": rng.random(n) > 0.05, "in_pack": rng.random(n) > 0.02,
                           "pc": np.where(rng.random(n) > 0.03, 10.0, np.nan), "blocked": rng.random(n) < 0.2,
                           "before_0950": rng.random(n) < 0.4})
        m = 6000
        sv = pd.DataFrame({"session": rng.choice(s_live[:14], m), "symbol": ["S%d" % i for i in range(m)],
                           "short_volume": rng.integers(0, 1000, m).astype(float), "short_exempt_volume": rng.integers(0, 30, m).astype(float),
                           "good_session": rng.random(m) > 0.1, "in_pack": rng.random(m) > 0.5,
                           "pc": np.where(rng.random(m) > 0.03, 10.0, np.nan), "proxy_restricted": rng.random(m) < 0.03})
    else:
        pl = pd.read_parquet(PANEL + "holdout_outcomes_plive.parquet")
        sv = pd.read_parquet(PANEL + "holdout_outcomes_a15_shortvol.parquet")
        n_pl, n_sv = len(pl), len(sv)                      # rows dated outside the holdout block are never scored
        pl = pl[(pl.session >= HO0) & (pl.session <= HO1)].reset_index(drop=True)
        sv = sv[(sv.session >= HO0) & (sv.session <= HO1)].reset_index(drop=True)
        print(f"P-live rows outside the holdout dates dropped: {n_pl - len(pl)}; A15 rows: {n_sv - len(sv)}")
    ra8, c8 = a8_rows(pl)
    r15, c15 = a15_row(sv)
    d_live = li[li.session.isin(s_snap) & (li.list == "D950")]
    counts["lane_a"] = {"live": ca_live, "2y": ca_2y, "a8": c8, "a15": c15,
                        "live_d950_rows_on_snapshot_sessions": int(len(d_live)),
                        "live_d950_rows_with_dated_flag": int(d_live.borrow_known.fillna(False).astype(bool).sum()),
                        "live_d950_dated_flag_share": float(d_live.borrow_known.fillna(False).astype(bool).mean())}
    rows_a = ra_live + ra_ex + ra_2y + [a12] + ra8 + [r15]
    n_stat_rows += len(rows_a) - 1                    # A12 is the 2y A1 row, not a second scoring
    ta = pd.DataFrame(rows_a)
    ta.to_csv(os.path.join(out, "rows_lane_a.csv"), index=False, float_format="%.5f")
    ps_live.round(4).to_csv(os.path.join(out, "per_session_d950_live.csv"))
    ps_2y.round(4).to_csv(os.path.join(out, "per_session_d950_2y.csv"))
    deva = pd.read_csv(os.path.join(RUN, "analyst_a", "dev_rows.csv"))
    for r in deva[deva.kind != "post hoc"].to_dict("records"):
        U.append(uni("A", r["row"], "DEV 2y (280)", r, r["kind"]))
        if r["row"] == "A1":
            U.append(uni("A", "A12", "DEV 2y (280)", r, "descriptive"))
    for r in ra_live + ra_ex + ra8 + [r15]:
        U.append(uni("A", r["row"], "HOLDOUT Live", r, r.get("kind", "")))
    for r in ra_2y:
        U.append(uni("A", r["row"], "HOLDOUT 2y", r, r.get("kind", "")))
    U.append(uni("A", "A12", "HOLDOUT 2y", a12, "descriptive"))
    pd.set_option("display.width", 250, "display.max_rows", 400, "display.max_columns", 40, "display.max_colwidth", 50)
    print(ta[["row", "tier", "n_rows", "sessions", "null", "mean", "pooled", "wo_best_day", "wo_top2_days", "best_day_share",
              "day_t", "carry_t_nw5", "ci95_lo", "ci95_hi", "median"]].round(3).to_string(index=False))

    # ======================= Lane B =======================
    print("\n=== LANE B ===")
    nb = nm[B_NAME_COLS]
    rows_b, diag_b = S.score_block(ev, pr, nb, tiers=True)
    for r in rows_b:
        r["block"] = "HOLDOUT all"
    split_b = []
    for t, sl in (("2y", s_2y), ("live", s_live)):
        rr, _ = S.score_block(ev[ev.session.isin(sl)], pr[pr.session.isin(sl)], nb[nb.session.isin(sl)], tiers=False)
        for r in rr:
            if r["row"] in ("B20",):
                continue                                  # B20 is B1 by tier: B20a / B20b of the main call
            r["row"], r["block"] = f"{r['row']}@{t}", f"HOLDOUT {t}"
            split_b.append(r)
    tb = pd.DataFrame(rows_b + split_b)
    tb.to_csv(os.path.join(out, "rows_lane_b.csv"), index=False, float_format="%.5f")
    n_stat_rows += len(tb)
    counts["lane_b"] = {"diag": {k: v for k, v in diag_b.items() if k != "b1_session_values"},
                        "b1_session_values": diag_b["b1_session_values"]}
    devb = pd.read_csv(os.path.join(RUN, "analyst_b", "dev_rows.csv"))
    for r in devb.to_dict("records"):
        U.append(uni("B", r["row"], "DEV 2y (280)", r))
        if r["row"] == "B20":
            U.append(uni("B", "B20a", "DEV 2y (280)", r))
            U.append(uni("B", "B20b", "DEV 2y (280)", r))
    for r in rows_b:
        U.append(uni("B", r["row"], "HOLDOUT all (141)", r))
    for r in split_b:
        U.append(uni("B", r["row"].split("@")[0], "HOLDOUT " + ("2y" if r["row"].endswith("@2y") else "Live"), r, "split"))
    print(tb[["row", "n", "sessions", "mean", "pooled", "wo_best_day", "wo_top2_days", "best_day_share", "day_t", "nw_t",
              "ci_lo", "ci_hi", "mean_bp"]].round(4).to_string(index=False))

    # ======================= Lane C =======================
    print("\n=== LANE C ===")
    sc = ses.set_index("session")
    nc = nm[nm.in_uliq.astype(bool)][C.COLS].reset_index(drop=True)
    calls = [("L", s_snap, "borrow_ok", "Live dated flag", {"C6": "skip"}),
             ("Lr", s_snap, None, "Live restriction only", None),
             ("R", s_2y, None, "2y restriction only", None),
             ("Retb", s_2y, "etb", "2y undated etb", {"C6": "skip"}),
             ("P", good, None, "all restriction only", None),
             ("Plive", s_live, None, "Live-53 restriction only", None)]
    keep = {"L": None, "Lr": ("C1", "C2", "C3", "C4", "M4", "C5", "C-T"), "R": ("C1", "C2", "C3", "C4", "C6", "C7"),
            "Retb": ("C1", "C2", "C3", "C4", "M4", "C5", "C-T"), "P": ("C6", "C7"), "Plive": ("C6", "C7")}
    rows_c, trade_c, cc = [], [], {}
    for key, sl, bcol, tag, kinds in calls:
        o = C.score_lane_c(nc[nc.session.isin(sl)].reset_index(drop=True), sc, bcol, tag, kinds=kinds)
        k = keep[key]
        rs = [r for r in o["rows"] if k is None or r["row"].startswith(k)]
        ts = [r for r in o["trade"] if k is None or r["row"].startswith(k)]
        for r in rs + ts:
            r["call"] = key
        rows_c += rs
        trade_c += ts
        cc[key] = o["counts"]
    counts["lane_c"] = cc
    tc, tt = pd.DataFrame(rows_c), pd.DataFrame(trade_c)
    tc.to_csv(os.path.join(out, "rows_lane_c.csv"), index=False, float_format="%.5f")
    tt.to_csv(os.path.join(out, "trade_rows_lane_c.csv"), index=False, float_format="%.5f")
    n_stat_rows += len(tc) + len(tt)
    split_row = lambda s: (s.split("[")[0], s.split("[")[1].rstrip("]"))  # noqa: E731
    devc = pd.read_csv(os.path.join(RUN, "analyst_c", "dev_rows.csv"), comment="#")
    devt = pd.read_csv(os.path.join(RUN, "analyst_c", "dev_trade_rows.csv"), comment="#")
    for r in devc.to_dict("records"):
        b, tag = split_row(r["row"])
        if "backward" not in tag:
            U.append(uni("C", b, f"DEV 2y (280), {tag}", r))
    for r in rows_c:
        b, tag = split_row(r["row"])
        U.append(uni("C", b, f"HOLDOUT {tag}", r))
    for r in devt.to_dict("records"):
        b, tag = split_row(r["row"])
        if "backward" not in tag and tag != "restriction only":
            U.append(uni("CT", b, f"DEV 2y (280), {tag}", r))
    for r in trade_c:
        b, tag = split_row(r["row"])
        U.append(uni("CT", b, f"HOLDOUT {tag}", r))
    print(tc[["row", "n", "sessions", "mean", "pooled", "wo_best", "wo_top2", "best_day_share", "day_t", "carry_t", "ci_lo",
              "ci_hi", "median"]].round(3).to_string(index=False))
    print(tt[["row", "S950", "cost", "n", "sessions", "avg_R", "day_mean_R", "avg_R_wo_best", "avg_R_wo_top2", "best_day_share",
              "day_t", "carry_t", "stop_rate", "cost_lr8_bp", "cost_lr8_R"]].round(3).to_string(index=False))

    # ======================= verdicts (FROZEN.md section 4) =======================
    ga = lambda rows, rid: next(r for r in rows if r["row"] == rid)  # noqa: E731
    V: dict = {"head": HEAD, "mode": mode, "t_gate": T_GATE}
    a1, a2, a3, a10a = (ga(ra_live, k) for k in ("A1", "A2", "A3", "A10a"))
    proxy_ok = bool(r15["sessions"] >= 10 and r15["mean"] >= 1.5)

    def gate_a(r, bar):
        return {"mean": r["mean"], "bar": bar, "day_t": r["day_t"], "carry_t": r["carry_t_nw5"],
                "P1": bool(r["mean"] >= bar and r["day_t"] >= T_GATE and r["carry_t_nw5"] >= T_GATE),
                "P2": bool(r["wo_best_day"] > r["null"] and r["wo_top2_days"] > r["null"] and r["best_day_share"] < 0.5),
                "ci": [r["ci95_lo"], r["ci95_hi"]], "interval_reaches_bar": bool(r["ci95_hi"] >= bar)}
    va = gate_a(a1, 10.0)
    va.update({"P3": bool(a10a["mean"] >= 7.5), "A10a": a10a["mean"], "P4": bool(a12["mean"] > 5.0), "A12": a12["mean"],
               "P5": proxy_ok, "A15": r15["mean"], "A15_sessions": r15["sessions"]})
    infra_a = []
    if len(s_live) < 50:
        infra_a.append("fewer than 50 Live-tier sessions")
    if va["P1"]:
        va["verdict"] = "PASS" if all(va[k] for k in ("P2", "P3", "P4", "P5")) else "PROMISING"
    else:
        va["verdict"] = "FAIL — small on this sample, a material cut not excluded" if va["interval_reaches_bar"] else "FAIL"
    va["infra"] = infra_a
    va2 = gate_a(a2, 15.0)
    va2["reading"] = ("holds" if va2["P1"] and va2["P2"] else "under the bar / not shown")
    va3 = {"mean": a3["mean"], "day_t": a3["day_t"], "carry_t": a3["carry_t_nw5"], "sessions": a3["sessions"],
           "holds": bool(a3["mean"] >= 3 and a3["day_t"] >= T_GATE and a3["carry_t_nw5"] >= T_GATE
                         and a3["wo_best_day"] > 0 and a3["wo_top2_days"] > 0),
           "infra": bool(a3["sessions"] < 35)}
    q2_ok = counts["lane_a"]["live_d950_dated_flag_share"] >= 0.90
    V["lane_A"] = {"A1": va, "A2": va2, "A3": va3, "Q2_dated_flag_coverage_ok": bool(q2_ok), "proxy_validated": proxy_ok}

    gb = lambda rid: ga(rows_b, rid)  # noqa: E731
    b1, b2, b20a, b20b, b21, b24, b25, b26, b27 = (gb(k) for k in ("B1", "B2", "B20a", "B20b", "B21", "B24", "B25", "B26", "B27"))
    sgn = lambda x: 1.0 if x >= 0 else -1.0  # noqa: E731
    s = sgn(b1["mean"])
    DEV_SIGN = 1.0      # DEV B1 = +0.00032 atr14 (t 0.03): nominal
    vb = {"B1": b1["mean"], "day_t": b1["day_t"], "carry_t": b1["nw_t"], "ci": [b1["ci_lo"], b1["ci_hi"]],
          "S1_size_and_t": bool(abs(b1["mean"]) >= 0.05 and abs(b1["day_t"]) >= T_GATE and abs(b1["nw_t"]) >= T_GATE),
          "S1_dev_sign_nominal": bool(s == DEV_SIGN),
          "S2": bool(sgn(b1["wo_best_day"]) == s and sgn(b1["wo_top2_days"]) == s and b1["best_day_share"] < 0.5),
          "S3": bool(sgn(b20a["mean"]) == s and sgn(b20b["mean"]) == s),
          "S4": bool((abs(b25["mean"]) < 0.5 * abs(b1["mean"]) or sgn(b25["mean"]) != s) and sgn(b26["mean"]) == s
                     and abs(b26["day_t"]) >= 2.0),
          "S5": bool(s * b24["mean"] < 0.5 * abs(b1["mean"])), "S6": bool(abs(b27["mean"]) <= 0.02),
          "S7": bool(sgn(b21["mean"]) == s), "B20a_2y": b20a["mean"], "B20b_live": b20b["mean"], "B21": b21["mean"],
          "B24": b24["mean"], "B25": b25["mean"], "B26": b26["mean"], "B26_day_t": b26["day_t"], "B27": b27["mean"]}
    vb["S1"] = bool(vb["S1_size_and_t"] and vb["S1_dev_sign_nominal"])
    dropped = b1.get("x_dropped_no_control_or_price", 0) / max(1, diag_b["main_x_events"])
    vb["infra"] = bool(b1["n"] < 300 or b1["sessions"] < 60 or dropped > 0.30)
    vb["x_dropped_share"] = float(dropped)
    if vb["S1"] and vb["S2"] and vb["S3"]:
        rest = all(vb[k] for k in ("S4", "S5", "S6", "S7"))
        vb["verdict"] = ("PASS" if rest and proxy_ok else "PROMISING") + (" (continuation)" if s > 0 else " (stall)")
    else:
        vb["verdict"] = "FAIL"
    vb["B2"] = {"mean": b2["mean"], "day_t": b2["day_t"], "carry_t": b2["nw_t"], "sessions": b2["sessions"],
                "ci": [b2["ci_lo"], b2["ci_hi"]],
                "at_bar": bool(abs(b2["mean"]) >= 0.10 and abs(b2["day_t"]) >= T_GATE and abs(b2["nw_t"]) >= T_GATE),
                "infra": bool(b2["sessions"] < 60)}
    V["lane_B"] = vb

    gc = lambda rid: ga(rows_c, rid)  # noqa: E731
    c1, c1r = gc("C1[Live dated flag]"), gc("C1[2y restriction only]")
    m4 = next(r for r in rows_c if r["row"] == "M4[Live dated flag]" and r.get("cost") == "LR8")
    vc = {"C1": c1["mean"], "day_t": c1["day_t"], "carry_t": c1["carry_t"], "ci": [c1["ci_lo"], c1["ci_hi"]],
          "sessions": c1["sessions"],
          "K1": bool(c1["mean"] >= 10 and c1["day_t"] >= T_GATE and c1["carry_t"] >= T_GATE),
          "K2": bool(c1["wo_best"] > 5 and c1["wo_top2"] > 5 and c1["best_day_share"] < 0.5),
          "K3": bool(c1r["mean"] > 5), "C1_2y_restriction_only": c1r["mean"],
          "C1_live_restriction_only": gc("C1[Live restriction only]")["mean"],
          "infra": bool(cc["L"]["C1_sessions_with_denominator"] < 35
                        or cc["L"]["CT_top50_no_valid_trade"] > 0.10 * max(1, cc["L"]["CT_top50_events"])),
          "M4_mean": m4.get("mean", float("nan")), "M4_day_t": m4.get("day_t", float("nan")),
          "M4": "holds" if (m4.get("mean", 0) < 0 and abs(m4.get("day_t", 0)) >= T_GATE) else "not shown"}
    if vc["K1"]:
        vc["verdict"] = "PASS" if (vc["K2"] and vc["K3"] and proxy_ok) else "PROMISING"
    else:
        vc["verdict"] = "FAIL — small on this sample, a material cut not excluded" if c1["ci_hi"] >= 10 else "FAIL"
    V["lane_C"] = vc
    if va["verdict"] == "PASS" and not proxy_ok:
        va["verdict"] = "PROMISING"
    V["run_verdict"] = f"A {va['verdict']} / B {vb['verdict']} / C {vc['verdict']}"

    # surprise list: descriptive rows whose t is a test against a meaningful null
    ut = pd.DataFrame(U)
    gated = {("A", "A1"), ("A", "A2"), ("A", "A3"), ("B", "B1"), ("B", "B2"), ("C", "C1")}
    tst = ut[ut.block.str.startswith("HOLDOUT") & (
        ((ut.lane == "B") & (ut.row != "B23")) | ((ut.lane == "A") & ut.row.isin(["A13", "A14f", "A15"]))
        | ((ut.lane == "C") & ut.row.isin(["M4", "C7"])) | (ut.lane == "CT"))]
    tst = tst[~tst.apply(lambda r: (r.lane, r.row) in gated and r.kind != "split", axis=1)]
    sur = tst[tst.day_t.abs() >= T_SURPRISE]
    V["surprises_abs_day_t_ge_3p2"] = [
        {"lane": r.lane, "row": r.row, "block": r.block, "S950": r.S950, "cost": r.cost, "mean": r["mean"], "day_t": r.day_t,
         "carry_t": r.carry_t} for _, r in sur.iterrows()]
    counts["statistic_rows_written"] = int(n_stat_rows)
    counts["registered_rows"] = 80

    # ======================= outputs =======================
    ut.to_csv(os.path.join(out, "side_by_side.csv"), index=False, float_format="%.5f")
    order_a = {r: i for i, r in enumerate(LANE_A_ROWS)}
    blk = {"DEV": 0, "HOLDOUT all": 1, "HOLDOUT Live": 2, "HOLDOUT 2y": 3}
    bkey = lambda b: next((v for k, v in blk.items() if b.startswith(k)), 9)  # noqa: E731
    with open(os.path.join(out, "side_by_side.md"), "w") as fh:
        fh.write(HEAD + "\n\n# KH-16 HOLDOUT — every pre-registered row, DEV beside HOLDOUT (written by "
                 "`code/freeze_holdout.py " + mode + "`)\n\n"
                 "Bar study. DEV = 2-year history bars, 280 sessions. HOLDOUT Live = Live session bars (53 sessions; 52 "
                 "with a dated borrow flag). HOLDOUT 2y = 2-year history bars (88 sessions, survivor-biased). Lane A / C1 "
                 "/ C5 / C6 in points, lane B and C7 in atr14, C2-C4 in names a session, trade rows in R after costs. "
                 "Gated cells: t against the row's null (A1, A2, C1: 5 points). For descriptive shares the t against 0 "
                 "is not a test. Best-day share: lane A / C = largest excess over the null / summed excess.\n\n")
        a = ut[ut.lane == "A"].copy()
        a["base"] = a.row.str.replace("_ex0950|_pre0950|_from0950", "", regex=True)
        a["o"] = a.base.map(order_a).fillna(99) * 100 + a.block.map(bkey) * 10 + (a.row != a.base)
        a["share of sum"] = [fmt(x, pct=True) if isinstance(x, float) and 0 <= x <= 1 else "n/a" for x in a.best_day_share_of_sum]
        a = a.rename(columns={"share of sum": "share_of_sum"})
        fh.write("## Lane A (points; A15 a ratio; share_of_sum = largest session / plain sum of session values)\n\n"
                 + md_table(a.sort_values("o", kind="mergesort"), 2, extra=("share_of_sum",)) + "\n\n")
        b = ut[ut.lane == "B"].copy()
        b["o"] = b.row.str.extract(r"B(\d+)")[0].astype(int) * 100 + b.block.map(bkey) * 10 + b.row.str.endswith("b")
        fh.write("## Lane B (atr14; positive = the move continues; B23 a share)\n\n"
                 + md_table(b.sort_values("o", kind="mergesort"), 4) + "\n\n")
        c = ut[ut.lane == "C"].copy()
        oc = {r: i for i, r in enumerate(["C1", "C2a", "C2b", "C2c", "C2d", "C3-step-a", "C3-step-b", "C3-step-c", "C3",
                                          "C4-step-a", "C4-step-b", "C4-step-c", "C4", "M4", "C5", "C6a", "C6b", "C7"])}
        c["o"] = c.row.map(oc).fillna(99) * 100 + c.block.map(bkey) * 10
        c["row"] = np.where(c.cost != "", c.row + " " + c.cost, c.row)
        fh.write("## Lane C (C1, C5, C6 points; C2-C4 names a session; M4 R; C7 atr14)\n\n"
                 + md_table(c.sort_values("o", kind="mergesort"), 3) + "\n\n")
        t = ut[ut.lane == "CT"].copy()
        t["o"] = (t.row.map({"C-T1": 0, "C-T2": 1, "C-T3": 2}) * 1000 + t.S950.map({"all": 0, "up": 1, "flat": 2, "down": 3}) * 100
                  + t.cost.map(lambda x: 0 if x == "LR8" else 1 if x == "LR8-strict" else 2 if x == "at the quote" else 3) * 10
                  + t.block.map(bkey))
        t["pooled"] = t.day_mean
        fh.write("## Lane C trade rows (engine: bar study; R after the named cost level; 'mean' = avg R per trade, "
                 "'pooled' column here = mean of per-session means; w/o best day / top 2 = sessions ranked by total R; "
                 "best-day share n/a when the total is <= 0)\n\n"
                 + md_table(t.sort_values("o", kind="mergesort"), 3, extra=("S950", "cost")) + "\n")
    json.dump(counts, open(os.path.join(out, "counts.json"), "w"), indent=1, default=str)
    json.dump(V, open(os.path.join(out, "verdicts.json"), "w"), indent=1, default=str)
    print("\n=== VERDICTS ===")
    print(json.dumps(V, indent=1, default=str))
    print("\n=== COUNTS (lane A a8 / a15, lane B diag, lane C) ===")
    print(json.dumps({"a8": c8, "a15": {k: v for k, v in c15.items()}, "lane_a_live": ca_live, "lane_a_2y": ca_2y,
                      "dated_flag_share": counts["lane_a"]["live_d950_dated_flag_share"],
                      "lane_b": counts["lane_b"]["diag"], "lane_c": cc, "statistic_rows_written": n_stat_rows},
                     indent=1, default=str))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["dry", "holdout"])
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.mode == "dry":
        assert a.out and "holdout" not in os.path.abspath(a.out), "dry runs write to a scratch folder"
        os.makedirs(a.out, exist_ok=True)
        sys.stdout = Tee(os.path.join(a.out, "run.log"))
        run("dry", a.out)
        return
    out = os.path.join(RUN, "holdout")
    man = verify()                                            # before any holdout row is read
    os.makedirs(out, exist_ok=True)
    marker = os.path.join(out, "RUN_ONCE.json")
    fd = os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY)     # fails if the holdout was already run
    os.write(fd, json.dumps({"head": HEAD, "started_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
                             "script_sha256": man["this_script"]}).encode())
    os.close(fd)
    man["head"] = HEAD
    json.dump(man, open(os.path.join(out, "manifest.json"), "w"), indent=1)
    sys.stdout = Tee(os.path.join(out, "run.log"))
    print(HEAD)
    print("KH-16 holdout run, started UTC", time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "script", man["this_script"])
    run("holdout", out)
    print("finished UTC", time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()))


if __name__ == "__main__":
    main()
