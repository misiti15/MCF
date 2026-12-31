#!/usr/bin/env python3
"""Educational only - not financial advice.

KH-09 lane A (SIZE): realised 09:50 -> close absolute move against the option-implied move on names the 09:50
who-moves list flags, against matched unflagged optionable names and the pre-registered placebos.

ONE engine for both blocks, no free parameter: every threshold and rule is read from results/frozen_A.json
(and asserted equal to the constants below).  Lane A fits nothing: the list (rank / flag) and the matched pairs
come from the builder files; the only "fitted" objects are rules.

    python holdout_A.py --block dev                       # analyst: DEV-score sessions, *_dev files
    python holdout_A.py --block holdout                   # HOLDOUT SCORER ONLY, once, after the freeze

Source label of every number: a BAR STUDY (2-year history bars + Live session bars + Alpaca option bars, OPRA
1-minute trade bars).  Not Live trades, not a 2-year backtest, not Shadow, not Session replay.
Prior carried: options as an MCF overlay 0 of 206 cells (research/options_1206/REPORT.md).
Reads only: opt09_<block>, outcomes09_<block>, controls09_<block>, universe09_<block> (session, symbol, rank).
No network.  The locked block 2024-11-01..2025-02-28 is asserted absent.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
FROZEN = os.path.join(RUN, "results", "frozen_A.json")

# ---- constants (must equal frozen_A.json "params"; asserted) ------------------------------------------------
PARAMS = {
    "min_names_per_session": 3,        # PREREG 5: sessions with fewer than 3 names are left out of a cell
    "cap_Q": 5.0,                      # builder cap on Q, Q0 (X = Q - 1)
    "flag_rank_max": 50,               # L50
    "unflag_rank_min": 101,            # unflagged = rank > 100
    "controls_k": 3,                   # 3 nearest by |ln IM| inside session x D bucket x im_atr tercile
    "placebo_seeds": 20,               # DA9
    "placebo_min_gap_sessions": 10,    # DA9: donor session at least 10 good sessions away (inside the block)
    "nw_lags": 5,                      # carry t
    "mde_mult": 2.49,                  # PREREG 6
    "rank_bands": [[1, 10], [11, 25], [26, 50]],
    "t_bar_dev": 2.72,
    "t_bar_holdout": 2.50,
    "A1_floor": 0.05,
    "surprise_abs_t": 3.2,
    "A2_registered_min_names": 3,      # analyst choice made BEFORE any score (general rule of PREREG 5)
    "posthoc_min_names": 1,
    "posthoc_A2_min_names": 2,
}
BLOCKS = {"dev": ("2025-04-07", "2026-05-21"), "holdout": ("2026-06-01", "2026-12-23")}
LOCK = ("2024-11-01", "2025-02-28")


# ---- statistics ---------------------------------------------------------------------------------------------
def day_t(x: np.ndarray) -> float:
    """mcf/analytics/robust.py day_t: t of the per-session mean."""
    x = np.asarray(x, float)
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x: np.ndarray, lags: int) -> float:
    """Carry t: Newey-West (Bartlett) over sessions in date order."""
    x = np.asarray(x, float)
    n = len(x)
    if n <= lags + 2:
        return 0.0
    e = x - x.mean()
    v = float(e @ e) / n
    for k in range(1, lags + 1):
        v += 2.0 * (1.0 - k / (lags + 1.0)) * float(e[k:] @ e[:-k]) / n
    return 0.0 if not v > 0 else float(x.mean() / math.sqrt(v / n))


def stats(ps: pd.Series, n: int, extra: dict | None = None) -> dict:
    """ps = per-session values indexed by session (any order)."""
    ps = ps.dropna().sort_index()
    x = ps.to_numpy(float)
    k = len(x)
    r = {"n": int(n), "sessions": int(k)}
    if k == 0:
        r.update({"mean": None, "wo_best": None, "wo_top2": None, "best_share": None, "day_t": None, "nw_t": None,
                  "sd": None})
    else:
        srt = np.sort(x)
        tot = float(x.sum())
        r.update({"mean": float(x.mean()),
                  "wo_best": float(srt[:-1].mean()) if k > 1 else None,
                  "wo_top2": float(srt[:-2].mean()) if k > 2 else None,
                  "best_share": float(srt[-1] / tot) if tot > 0 and srt[-1] > 0 else None,
                  "day_t": day_t(x), "nw_t": nw_t(x, PARAMS["nw_lags"]),
                  "sd": float(x.std(ddof=1)) if k > 1 else None,
                  "best_day": str(ps.idxmax()), "worst": float(srt[0])})
    if extra:
        r.update(extra)
    return r


# ---- matcher (copy of asm_kh09.match_pairs / t3, kept identical; verified against controls09 below) -----------
def match_pairs(d: pd.DataFrame, ev: np.ndarray, pool: np.ndarray, cell_cols: list, dist_col: str,
                k: int = 3) -> pd.DataFrame:
    sym = d.symbol.to_numpy().astype(str)
    v = d[dist_col].to_numpy(float)
    cell = d[cell_cols].astype(str).agg("|".join, axis=1).to_numpy()
    rows = []
    for _, ix in pd.Series(np.arange(len(d))).groupby(cell).indices.items():
        e, p = ix[ev[ix]], ix[pool[ix]]
        if not len(e) or not len(p):
            continue
        p = p[np.argsort(sym[p], kind="stable")]
        Dm = np.abs(v[e][:, None] - v[p][None, :])
        Dm[e[:, None] == p[None, :]] = np.inf
        Dm[~np.isfinite(Dm)] = np.inf
        order = np.argsort(Dm, axis=1, kind="stable")[:, :k]
        dd = np.take_along_axis(Dm, order, axis=1)
        a, bb = np.nonzero(np.isfinite(dd))
        rows.append(pd.DataFrame({"i": e[a], "ctrl_rank": bb + 1, "j": p[order[a, bb]], "dist": dd[a, bb]}))
    if not rows:
        return pd.DataFrame(columns=["session", "symbol", "ctrl_rank", "ctrl_symbol", "dist"])
    c = pd.concat(rows, ignore_index=True)
    return pd.DataFrame({"session": d.session.to_numpy()[c.i], "symbol": sym[c.i],
                         "ctrl_rank": c.ctrl_rank.to_numpy(), "ctrl_symbol": sym[c.j],
                         "dist": c.dist.to_numpy()}).sort_values(["session", "symbol", "ctrl_rank"])


def t3(v: pd.Series) -> pd.Series:
    n = v.notna().sum()
    pr = ((v.rank(method="average") - 0.5) / max(n, 1)).fillna(0.5)
    return np.minimum((pr * 3).astype(int), 2)


# ---- cells --------------------------------------------------------------------------------------------------
def diff_names(pairs: pd.DataFrame, val: pd.Series, cval: pd.Series | None = None) -> pd.DataFrame:
    """One row per flagged name: f = its value, c = mean value of its controls (controls with a missing value are
    dropped; a flagged name with a missing value or no control left is dropped).  val, cval: Series indexed by
    (session, symbol)."""
    cval = val if cval is None else cval
    p = pairs[["session", "symbol", "ctrl_symbol"]].copy()
    p["f"] = val.reindex(pd.MultiIndex.from_frame(p[["session", "symbol"]])).to_numpy(float)
    p["c"] = cval.reindex(pd.MultiIndex.from_frame(p[["session", "ctrl_symbol"]])).to_numpy(float)
    p = p[np.isfinite(p.f) & np.isfinite(p.c)]
    g = p.groupby(["session", "symbol"], sort=True).agg(f=("f", "first"), c=("c", "mean"), nc=("c", "size"))
    g["d"] = g.f - g.c
    return g.reset_index()


def cell_from_names(g: pd.DataFrame, min_names: int, col: str = "d") -> dict:
    cnt = g.groupby("session").size()
    keep = cnt.index[cnt >= min_names]
    gg = g[g.session.isin(keep)]
    ps = gg.groupby("session")[col].mean()
    ex = {"sessions_left_out": int((cnt < min_names).sum()), "names_left_out": int(len(g) - len(gg))}
    if "f" in gg and "c" in gg and col == "d":
        ex["level_flagged"] = float(gg.groupby("session").f.mean().mean()) if len(gg) else None
        ex["level_controls"] = float(gg.groupby("session").c.mean().mean()) if len(gg) else None
    return stats(ps, len(gg), ex)


def sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fmt(r: dict) -> str:
    def f(v, p=4):
        return "   n/a" if v is None else f"{v:+.{p}f}"
    bs = "  n/a" if r.get("best_share") is None else f"{100 * r['best_share']:4.0f}%"
    s = (f"n={r['n']:>5} sess={r['sessions']:>3} mean={f(r['mean'])} w/o best={f(r['wo_best'])} "
         f"w/o top2={f(r['wo_top2'])} best-day share={bs} day t={f(r['day_t'], 2)} carry t={f(r['nw_t'], 2)}")
    if r.get("level_flagged") is not None:
        s += f" | levels flagged {r['level_flagged']:+.4f} controls {r['level_controls']:+.4f}"
    return s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--block", choices=["dev", "holdout"], default="dev")
    ap.add_argument("--data", default="/home/user/kh09-scratch")
    ap.add_argument("--out", default=None, help="output folder (default results/ for dev, holdout/ for holdout)")
    ap.add_argument("--posthoc", action="store_true", help="also print the labelled post-hoc rows")
    ap.add_argument("--selftest", action="store_true",
                    help="DEV only: also run the HOLDOUT-only code paths (DA13, DA15) on the DEV files, as a code test")
    a = ap.parse_args()
    with open(FROZEN) as f:
        fz = json.load(f)
    assert fz["params"] == PARAMS, "frozen_A.json params differ from the script constants"
    P = PARAMS
    MINN = P["min_names_per_session"]
    blk = a.block
    assert not (a.selftest and blk != "dev"), "--selftest is a DEV-only code test"
    ho = blk == "holdout" or a.selftest
    lo, hi = BLOCKS[blk]
    out = a.out or os.path.join(RUN, "results" if blk == "dev" else "holdout")
    os.makedirs(out, exist_ok=True)
    fn = {k: os.path.join(a.data, f"{k}09_{blk}.parquet") for k in ("opt", "outcomes", "controls", "universe")}

    o = pd.read_parquet(fn["opt"])
    oc = pd.read_parquet(fn["outcomes"])
    ct = pd.read_parquet(fn["controls"])
    ur = pd.read_parquet(fn["universe"], columns=["session", "symbol", "rank"])
    for df in (o, oc, ct, ur):
        assert df.session.min() >= lo and df.session.max() <= hi, "file is not the stated block"
        assert not ((df.session >= LOCK[0]) & (df.session <= LOCK[1])).any(), "locked block"
    if blk == "dev":
        o = o[o.dev_part == "score"]
        oc = oc[oc.dev_part == "score"]
    sess = sorted(o.session.unique())
    ct = ct[ct.session.isin(sess)]
    ur = ur[ur.session.isin(sess)]
    assert not o.duplicated(["session", "symbol"]).any() and not oc.duplicated(["session", "symbol"]).any()
    print(f"KH-09 lane A (SIZE) | block {blk} | sessions {len(sess)} {sess[0]}..{sess[-1]} | BAR STUDY "
          f"(2-year history bars + Live session bars + Alpaca option bars); not Live trades, not a 2-year backtest")
    print("Educational only - not financial advice. Prior: options as an MCF overlay 0 of 206 cells.")

    oc_cols = ["absr", "MX_move", "MX", "Q_raw", "Q", "X", "Q_r2_raw", "Q_r2", "X_r2", "Q_vw_raw", "Q_vw", "X_vw",
               "Q_stale_raw", "Q_stale", "X_stale", "Q0_raw", "Q0", "X0", "sv_absr", "sv_Q", "sv_X", "s_close"]
    d = o.merge(oc[["session", "symbol"] + oc_cols], on=["session", "symbol"], how="left", validate="1:1")
    d = d.set_index(["session", "symbol"], drop=False)
    d.index.names = ["s_", "y_"]
    ov = d[d.optv]
    # independent re-derivation of X from raw columns (cap from PARAMS)
    q = np.minimum((ov.s_close / ov.s0 - 1).abs() / ov.IM, P["cap_Q"])
    assert np.nanmax(np.abs(q - ov.Q)) < 1e-9, "Q does not reproduce"
    assert (ov.flag == (ov["rank"] <= P["flag_rank_max"])).all() and (ov.unflag == (ov["rank"] >= P["unflag_rank_min"])).all()
    V = lambda c, base=ov: base[c].astype(float)

    main_p = ct[ct.matcher == "main"]
    alt_p = ct[ct.matcher == "alt"]
    sal_p = ct[ct.matcher == "salvage"]
    # the stored main pairs must equal a fresh match (same rule, this file's copy of the matcher)
    ovr = ov.reset_index(drop=True).copy()
    ovr["lnIM"] = np.log(ovr.IM)
    mp = match_pairs(ovr, ovr.flag.to_numpy(), ovr.unflag.to_numpy(), ["session", "D_bucket", "im_atr_t3"], "lnIM",
                     P["controls_k"])
    a_ = main_p[["session", "symbol", "ctrl_rank", "ctrl_symbol"]].sort_values(["session", "symbol", "ctrl_rank"])
    assert a_.reset_index(drop=True).equals(mp[["session", "symbol", "ctrl_rank", "ctrl_symbol"]].reset_index(drop=True)), \
        "stored main controls differ from a fresh match"
    fl = ov[ov.flag]
    n_flag = len(fl)
    n_with = main_p.groupby(["session", "symbol"]).ngroups
    print(f"flagged with a valid 09:50 straddle {n_flag}; with >= 1 main control {n_with} "
          f"({100 * (1 - n_with / max(n_flag, 1)):.1f}% without); outcome missing among OPTV {int(ov.Q.isna().sum())}")

    R: dict = {}
    names: dict = {}

    def reg(key: str, g: pd.DataFrame, label: str, min_names: int = MINN, col: str = "d", kind: str = "registered"):
        r = cell_from_names(g, min_names, col)
        r.update({"label": label, "kind": kind, "min_names": min_names})
        R[key] = r
        names[key] = g
        return r

    # ---- DA10 first: control against control = the MDE line (PREREG 6) ----
    c1 = main_p[main_p.ctrl_rank == 1][["session", "symbol", "ctrl_symbol"]].rename(columns={"ctrl_symbol": "c1"})
    oth = main_p[main_p.ctrl_rank > 1].merge(c1, on=["session", "symbol"])
    # event = (session, flagged symbol): value of control 1 minus the mean of the other controls
    x = V("X")
    oth["f"] = x.reindex(pd.MultiIndex.from_frame(oth[["session", "c1"]])).to_numpy(float)
    oth["c"] = x.reindex(pd.MultiIndex.from_frame(oth[["session", "ctrl_symbol"]])).to_numpy(float)
    g10 = oth.groupby(["session", "symbol"]).agg(f=("f", "first"), c=("c", "mean")).reset_index()
    g10["d"] = g10.f - g10.c
    r10 = reg("DA10", g10, "control against control: first control minus its other controls, X")
    mde = P["mde_mult"] * r10["sd"] / math.sqrt(r10["sessions"])
    R["MDE"] = {"label": "MDE = 2.49 x sd(DA10 per-session) / sqrt(sessions)", "value": mde, "kind": "registered-line"}
    print(f"\nMDE (from DA10 control-against-control, sd {r10['sd']:.4f}, {r10['sessions']} sessions): "
          f"{mde:.4f} in units of the implied move")
    print("\n== gated ==")

    # ---- gated ----
    gA1 = diff_names(main_p, x)
    print("A1  X flagged - X controls (R1, all expiries <= 8 days)        ", fmt(reg("A1", gA1, "A1 = P0-SIZE")))
    x0 = V("X0")
    gA2 = diff_names(main_p, x0)
    print(f"A2  X0 same-day expiry, no model (min {P['A2_registered_min_names']} names a session)      ",
          fmt(reg("A2", gA2, "A2 same-day X0 flagged - controls", P["A2_registered_min_names"])))
    beat = (V("Q") > 1).astype(float).where(V("Q").notna()) * 100.0
    print("A3  share Q > 1, flagged - controls, points                    ",
          fmt(reg("A3", diff_names(main_p, beat), "A3 share beating the price, points")))
    g4 = fl[["session", "symbol", "X"]].rename(columns={"X": "d"}).reset_index(drop=True)
    print("A4  level: mean X of flagged names (against 0)                 ", fmt(reg("A4", g4, "A4 level, all flagged valid")))
    g4b = gA1[["session", "symbol", "f"]].rename(columns={"f": "d"})
    reg("A4_A1set", g4b, "A4 on the A1 name set (same number, shown for the level)", kind="registered-line")

    print("\n== descriptive (no gate) ==")
    print("DA1 A1 under R2 (calendar clock)                               ",
          fmt(reg("DA1", diff_names(main_p, V("X_r2")), "DA1 A1 under R2")))
    xv = V("X_vw").where(ov.valid_vw)
    print("DA2 A1 with VWAP legs                                          ",
          fmt(reg("DA2", diff_names(main_p, xv), "DA2 A1 with VWAP legs")))
    print("DA3 A1 with the other matching (atr x price tercile, ladv)     ",
          fmt(reg("DA3", diff_names(alt_p, x), "DA3 A1 other matching")))
    print("DA4 A1 uncapped                                                ",
          fmt(reg("DA4", diff_names(main_p, V("Q_raw") - 1.0), "DA4 A1 uncapped")))
    print("DA5 MX / IM (largest excursion), flagged - controls            ",
          fmt(reg("DA5", diff_names(main_p, V("MX")), "DA5 MX / IM")))

    # DA6 levels
    print("DA6 levels inside OPTV(s) (mean of per-session means; median pooled); anchor: SPY 0.73 median, 35% above")
    grp = {"flagged": ov.flag, "buffer": ov.buffer, "unflagged": ov.unflag & ~ov.anchor,
           "SPY": ov.symbol == "SPY", "QQQ": ov.symbol == "QQQ"}
    R["DA6"] = {"label": "DA6 levels", "kind": "registered", "rows": {}}
    for gname, m in grp.items():
        z = ov[m]
        ps = z.groupby("session")
        row = {"n": int(len(z)), "sessions": int(ps.ngroups), "mean_Q": float(ps.Q.mean().mean()),
               "median_Q": float(z.Q.median()), "median_Q_raw": float(z.Q_raw.median()),
               "share_Q_gt1": float(ps.Q.apply(lambda s: (s > 1).mean()).mean() * 100),
               "mean_IM_pct": float(ps.IM.mean().mean() * 100), "mean_absr_pct": float(ps.absr.mean().mean() * 100),
               "mean_im_atr": float(ps.im_atr.mean().mean()),
               "mean_X_day_t": day_t(ps.X.mean().to_numpy()), "mean_MX_over_IM": float(ps.MX.mean().mean())}
        R["DA6"]["rows"][gname] = row
        print(f"    {gname:<10} n={row['n']:>6} sess={row['sessions']:>3} mean Q={row['mean_Q']:.3f} "
              f"median Q={row['median_Q']:.3f} share Q>1={row['share_Q_gt1']:.1f}% mean IM={row['mean_IM_pct']:.2f}% "
              f"mean |r|={row['mean_absr_pct']:.2f}% IM/ATR={row['mean_im_atr']:.2f} t(mean X)={row['mean_X_day_t']:+.2f} "
              f"MX/IM={row['mean_MX_over_IM']:.2f}")

    # DA7 stale control
    xs = V("X_stale")
    g7 = fl[["session", "symbol", "X_stale"]].rename(columns={"X_stale": "d"}).dropna().reset_index(drop=True)
    print(f"DA7a stale A4: mean X of flagged with yesterday's volatility   ", fmt(reg("DA7_A4", g7, "DA7 stale A4")))
    g7c = fl[np.isfinite(fl.X_stale)][["session", "symbol", "X"]].rename(columns={"X": "d"}).reset_index(drop=True)
    print(f"DA7a' today's A4 on the same names (those with a stale value)  ",
          fmt(reg("DA7_A4_today_same", g7c, "today's X, names with a stale value", kind="registered-line")))
    print("DA7b stale A1: X_stale flagged - controls (same pairs)         ",
          fmt(reg("DA7_A1", diff_names(main_p, xs), "DA7 stale A1")))
    xsame = x.where(np.isfinite(xs))
    print("DA7b' today's A1 on the same pairs (both with a stale value)   ",
          fmt(reg("DA7_A1_today_same", diff_names(main_p, xsame), "today's A1, pairs with a stale value",
                  kind="registered-line")))
    # DA8 repricing
    lr = np.log(V("sig") / V("sig_prev"))
    print("DA8 repricing ln(sigma / sigma yesterday), flagged - controls  ",
          fmt(reg("DA8", diff_names(main_p, lr), "DA8 repricing")))

    # DA9 shuffled-session placebo
    urk = ur.set_index(["session", "symbol"])["rank"]
    six = {s: i for i, s in enumerate(sess)}
    idx = np.arange(len(sess))
    pl, pl_n, pl_overlap = [], [], []
    for seed in range(P["placebo_seeds"]):
        rng = np.random.default_rng(seed)
        donor = {}
        for i, s in enumerate(sess):
            ok = idx[np.abs(idx - i) >= P["placebo_min_gap_sessions"]]
            donor[s] = sess[int(rng.choice(ok))]
        dn = ovr.session.map(donor)
        pr = urk.reindex(pd.MultiIndex.from_arrays([dn, ovr.symbol])).to_numpy(float)
        ev = pr <= P["flag_rank_max"]
        pool = pr >= P["unflag_rank_min"]
        pp = match_pairs(ovr, ev, pool, ["session", "D_bucket", "im_atr_t3"], "lnIM", P["controls_k"])
        r = cell_from_names(diff_names(pp, x), MINN)
        pl.append(r["mean"]); pl_n.append(r["n"])
        pl_overlap.append(float(ovr.flag.to_numpy()[ev].mean()) if ev.any() else np.nan)
        R[f"DA9_seed{seed}"] = dict(r, label=f"DA9 seed {seed}", kind="registered-seed")
    pl = np.array(pl, float)
    R["DA9"] = {"label": "DA9 shuffled-session placebo (20 seeds)", "kind": "registered", "mean": float(pl.mean()),
                "sd_seeds": float(pl.std(ddof=1)), "min": float(pl.min()), "max": float(pl.max()),
                "n_mean": float(np.mean(pl_n)), "share_pseudo_flag_truly_flagged": float(np.nanmean(pl_overlap)),
                "ratio_to_A1": (float(pl.mean() / R["A1"]["mean"]) if R["A1"]["mean"] else None)}
    print(f"DA9 shuffled-session placebo, 20 seeds: mean {pl.mean():+.4f} (sd over seeds {pl.std(ddof=1):.4f}, "
          f"range {pl.min():+.4f}..{pl.max():+.4f}), names a seed {np.mean(pl_n):.0f}, "
          f"{100 * np.nanmean(pl_overlap):.0f}% of placebo names are truly flagged that day; "
          f"placebo / A1 = {R['DA9']['ratio_to_A1']:.2f}")
    print("DA10 control against control                                   ", fmt(r10))

    # DA11 rank bands, DA12 D bucket and spread list, DA14 fund classes
    key = pd.MultiIndex.from_frame(gA1[["session", "symbol"]])
    rk = ov["rank"].reindex(key).to_numpy()
    for lo_, hi_ in P["rank_bands"]:
        print(f"DA11 A1, rank {lo_}-{hi_:<3}                                          ",
              fmt(reg(f"DA11_{lo_}_{hi_}", gA1[(rk >= lo_) & (rk <= hi_)], f"DA11 rank {lo_}-{hi_}")))
    db = ov.D_bucket.reindex(key).to_numpy()
    for b in ("0", "1-2", "3+"):
        print(f"DA12 A1, sessions to expiry {b:<4}                                ",
              fmt(reg(f"DA12_D_{b}", gA1[db == b], f"DA12 D bucket {b}")))
    ls = ov["list"].reindex(key).fillna("").to_numpy()
    lg = np.where(np.isin(ls, ["A", "B", "C"]), "A-C", np.where(ls == "D", "D", "none"))
    for b in ("A-C", "D", "none"):
        print(f"DA12 A1, spread list {b:<5}                                      ",
              fmt(reg(f"DA12_list_{b}", gA1[lg == b], f"DA12 spread list {b}")))
    xl = x.where(~ov.lev_inv.astype(bool))
    print("DA14a A1 without leveraged / inverse funds (both sides)        ",
          fmt(reg("DA14_nolev", diff_names(main_p, xl), "DA14 no leveraged / inverse")))
    xc = x.where(ov.common.astype(bool))
    print("DA14b A1, class-known common stocks only (both sides)          ",
          fmt(reg("DA14_common", diff_names(main_p, xc), "DA14 common stocks only")))

    # DA13 earnings (HOLDOUT only), DA15 tier (HOLDOUT only)
    if ho:
        if a.selftest:
            print("[selftest: HOLDOUT-only rows run on DEV as a code test - DEV has no earnings calendar, one tier]")
        ne = ~(ov.earn_today.fillna(False).astype(bool) | ov.earn_to_exp.fillna(False).astype(bool))
        print(f"DA13 names with an earnings flag among OPTV: {int((~ne).sum())}; flagged {int((~ne & ov.flag).sum())}")
        print("DA13 A1 without earnings names (both sides)                    ",
              fmt(reg("DA13_A1", diff_names(main_p, x.where(ne)), "DA13 A1 without earnings names")))
        g = fl[ne.reindex(fl.index)][["session", "symbol", "X"]].rename(columns={"X": "d"}).reset_index(drop=True)
        print("DA13 A4 without earnings names                                 ",
              fmt(reg("DA13_A4", g, "DA13 A4 without earnings names")))
        tier = ov.groupby("session").tier.first()
        for tname in sorted(tier.unique()):
            ss = set(tier.index[tier == tname])
            print(f"DA15 A1, bar tier {tname:<12}                                  ",
                  fmt(reg(f"DA15_A1_{tname}", gA1[gA1.session.isin(ss)], f"DA15 A1 tier {tname}")))
            print(f"DA15 A4, bar tier {tname:<12}                                  ",
                  fmt(reg(f"DA15_A4_{tname}", g4[g4.session.isin(ss)], f"DA15 A4 tier {tname}")))
    else:
        print("DA13 (earnings) and DA15 (bar tier): HOLDOUT only - DEV has no earnings calendar and one bar tier.")
        R["DA13"] = {"label": "DA13 holdout only", "kind": "registered", "note": "not available on DEV"}
        R["DA15"] = {"label": "DA15 holdout only", "kind": "registered", "note": "not available on DEV"}

    # DA16 salvage window
    sv = d[d.sv_valid]
    xsv = sv.sv_X.astype(float)
    r16 = reg("DA16", diff_names(sal_p, xsv), "DA16 salvage window, sv_X flagged - salvage controls")
    print("DA16 salvage window (first straddle 09:50-10:29), flagged - ctl", fmt(r16))
    g16 = sv[sv.flag][["session", "symbol", "sv_X"]].rename(columns={"sv_X": "d"}).dropna().reset_index(drop=True)
    print("DA16 salvage level: mean sv_X of flagged salvage names         ",
          fmt(reg("DA16_level", g16, "DA16 salvage level", kind="registered-line")))

    # ---- post-hoc (labelled, counted, never a finalist) ----
    if a.posthoc:
        print("\n== exploratory, post-hoc (counted; none can be a finalist) ==")
        m2 = P["posthoc_A2_min_names"]
        print(f"PH1 A2 with min {m2} names a session (the INFRA counting basis)   ",
              fmt(reg("PH1_A2_min2", gA2, "PH1 A2 min 2 names", m2, kind="post-hoc")))
        # PH2: stale re-match - cells and distance from yesterday's volatility
        st = ovr[np.isfinite(ovr.im_stale) & (ovr.im_stale > 0)].reset_index(drop=True).copy()
        st["t3s"] = st.groupby("session", sort=False).im_atr_stale.transform(t3).astype(int)
        st["lnS"] = np.log(st.im_stale)
        sp = match_pairs(st, st.flag.to_numpy(), st.unflag.to_numpy(), ["session", "D_bucket", "t3s"], "lnS",
                         P["controls_k"])
        print("PH2 matched on YESTERDAY's implied move: X_stale flagged - ctl ",
              fmt(reg("PH2_stale_rematch", diff_names(sp, xs), "PH2 stale re-match, X_stale", kind="post-hoc")))
        print("PH2' same pairs, today's X                                     ",
              fmt(reg("PH2_stale_rematch_todayX", diff_names(sp, x), "PH2 stale re-match, today's X", kind="post-hoc-line")))
        print("PH2'' same pairs, repricing ln(sigma / sigma yesterday)        ",
              fmt(reg("PH2_stale_rematch_repr", diff_names(sp, lr), "PH2 stale re-match, repricing", kind="post-hoc-line")))
        m1 = P["posthoc_min_names"]
        print(f"PH3 A1 with min {m1} name a session                               ",
              fmt(reg("PH3_A1_min1", gA1, "PH3 A1 min 1", m1, kind="post-hoc")))
        for k_ in [k for k in list(R) if k.startswith(("DA11_", "DA12_"))]:
            print(f"PH3 {k_:<14} min {m1} name                                   ",
                  fmt(reg("PH3_" + k_, names[k_], "PH3 " + R[k_]["label"] + " min 1", m1, kind="post-hoc-line")))
        # PH4: decomposition of A1 - the move and the price separately, in ATR units and in %
        ma = (V("absr") * V("s0") / V("atr14"))
        print("PH4a realised move / ATR, flagged - controls                   ",
              fmt(reg("PH4_absr_atr", diff_names(main_p, ma), "PH4 realised move in ATR", kind="post-hoc")))
        print("PH4b implied move / ATR, flagged - controls (matching quality) ",
              fmt(reg("PH4_im_atr", diff_names(main_p, V("im_atr")), "PH4 implied move in ATR", kind="post-hoc-line")))
        print("PH4c ln IM, flagged - controls (matching quality)              ",
              fmt(reg("PH4_lnIM", diff_names(main_p, np.log(V("IM"))), "PH4 ln IM gap", kind="post-hoc-line")))
        # PH5: median-type robust line: share Q > 1 is A3; here the capped-at-2 version of A1
        print("PH5 A1 with Q capped at 2 (tail check)                         ",
              fmt(reg("PH5_cap2", diff_names(main_p, np.minimum(V("Q_raw"), 2.0) - 1.0), "PH5 A1 cap 2", kind="post-hoc")))

    # ---- pre-registered bars, printed mechanically ----
    tb = P["t_bar_dev"] if blk == "dev" else P["t_bar_holdout"]
    print(f"\n== bars ({blk}; day-clustered t and carry t must both clear {tb}) ==")
    chk = {}
    for k in ("A1", "A2", "A3", "A4"):
        r = R[k]
        chk[k] = {"mean_gt0": bool(r["mean"] is not None and r["mean"] > 0),
                  "t_clears": bool(r["mean"] is not None and r["day_t"] >= tb and r["nw_t"] >= tb)}
        print(f"{k}: mean > 0 {chk[k]['mean_gt0']}; t bar cleared {chk[k]['t_clears']} "
              f"(day t {r['day_t']:+.2f}, carry t {r['nw_t']:+.2f})")
    r = R["A1"]
    chk["A1_floor"] = bool(r["mean"] >= P["A1_floor"])
    chk["A1_wo_best_gt0"] = bool(r["wo_best"] > 0)
    chk["A1_wo_top2_gt0"] = bool(r["wo_top2"] > 0)
    chk["A1_best_share_lt50"] = bool(r["best_share"] is not None and r["best_share"] < 0.5)
    chk["DA9_under_half_A1"] = bool(r["mean"] > 0 and R["DA9"]["mean"] < 0.5 * r["mean"])
    chk["DA10_inside_003"] = bool(abs(R["DA10"]["mean"]) <= 0.03)
    chk["DA1_DA2_DA3_gt0"] = [bool(R[k]["mean"] > 0) for k in ("DA1", "DA2", "DA3")]
    chk["surprise_negative_A1"] = bool(r["day_t"] <= -P["surprise_abs_t"])
    print(f"A1 >= +{P['A1_floor']} floor {chk['A1_floor']}; w/o best > 0 {chk['A1_wo_best_gt0']}; w/o top 2 > 0 "
          f"{chk['A1_wo_top2_gt0']}; best-day share < 50% {chk['A1_best_share_lt50']}")
    print(f"S6: DA9 under half of A1 {chk['DA9_under_half_A1']}; DA10 inside +-0.03 {chk['DA10_inside_003']}")
    print(f"S7 (part): DA1, DA2, DA3 > 0 {chk['DA1_DA2_DA3_gt0']}"
          + (f"; DA13 A1 > 0 {bool(R['DA13_A1']['mean'] > 0)}" if ho else ""))
    if ho:
        tiers = [k for k in R if k.startswith("DA15_A1_")]
        chk["S3_both_tiers_gt0"] = [bool(R[k]["mean"] is not None and R[k]["mean"] > 0) for k in tiers]
        print(f"S3: A1 > 0 on each bar tier {dict(zip(tiers, chk['S3_both_tiers_gt0']))}")
    R["CHECKS"] = chk
    n_reg = 20
    R["COUNTS"] = {"registered_lane_A": n_reg, "registered_scored_this_block": 18 if blk == "dev" else 20,
                   "posthoc_scored": (5 if a.posthoc else 0),
                   "note": "DA13 and DA15 are HOLDOUT-only; post-hoc = PH1..PH5"}
    R["META"] = {"block": blk, "sessions": len(sess), "first": sess[0], "last": sess[-1],
                 "files": {k: {"path": v, "sha256": sha(v)} for k, v in fn.items()},
                 "script_sha256": sha(os.path.abspath(__file__)), "frozen_sha256": sha(FROZEN),
                 "source": "bar study: 2-year history bars + Live session bars + Alpaca option bars"}
    tag = f"A_{blk}" + ("_posthoc" if a.posthoc else "") + ("_selftest" if a.selftest else "")
    with open(os.path.join(out, f"lane_{tag}.json"), "w") as f:
        json.dump(R, f, indent=1, default=lambda v: None if (isinstance(v, float) and not np.isfinite(v)) else str(v))
    rows = []
    for k, r in R.items():
        if isinstance(r, dict) and "sessions" in r and "mean" in r:
            rows.append({"cell": k, "label": r.get("label"), "kind": r.get("kind"), "min_names": r.get("min_names"),
                         **{c: r.get(c) for c in ("n", "sessions", "mean", "wo_best", "wo_top2", "best_share", "day_t",
                                                  "nw_t", "sd", "worst", "best_day", "level_flagged", "level_controls",
                                                  "sessions_left_out", "names_left_out")}})
    pd.DataFrame(rows).to_csv(os.path.join(out, f"lane_{tag}.csv"), index=False)
    print(f"\nwrote {os.path.join(out, f'lane_{tag}.json')} and .csv")


if __name__ == "__main__":
    sys.exit(main())
