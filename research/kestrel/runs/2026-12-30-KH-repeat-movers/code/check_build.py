# Educational only — not financial advice
"""Educational only — not financial advice

KH-04 build checks -> <out>/check_build.json (copied to the run folder's build/).

Prints / writes COUNTS, shares and numerical differences only — never an outcome statistic (no mean of a move,
no repeat rate, no membership rate by flag).

  counts     sessions by block, list sizes and event counts vs the PREREG INFRA floors
  structure  duplicates, split dates, clock (no entry before 09:51), footer dates, LR8 formula, sha256
  lookahead  (a) cut every later session, (b) change every bar from 09:50 on in a re-downloaded pack:
             no feature column may change
  indep      recompute a few rows from re-downloaded packs with separate, plain pandas / loop code
  dead       names eligible early and gone from the late packs (survivorship)
  overlap    rebuilt catalogue names vs the stored Live Move Hunt catalogue (names only)
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_kh04 as B  # noqa: E402

K3 = B.K3
RES: dict = {}
ET = "America/New_York"


def log(m):
    B.log(m)


def sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def n_diff(a: pd.DataFrame, b: pd.DataFrame, cols: list[str]) -> int:
    """Differing cells (NaN == NaN); -1 when the row keys differ."""
    if len(a) != len(b) or not (a.session.to_numpy() == b.session.to_numpy()).all() \
            or not (a.symbol.to_numpy() == b.symbol.to_numpy()).all():
        return -1
    n = 0
    for c in cols:
        x, y = a[c].to_numpy(), b[c].to_numpy()
        if x.dtype.kind == "f" or y.dtype.kind == "f":
            x, y = x.astype(float), y.astype(float)
            n += int((~((x == y) | (np.isnan(x) & np.isnan(y)))).sum())
        else:
            n += int((x != y).sum())
    return n


# ----------------------------------------------------------------------------------------------------------
def check_counts(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    sc = u[u.split.isin(["dev", "holdout"])]
    per = sc.groupby(["split", "session"]).agg(n_E=("symbol", "size"), n_E95=("elig95", "sum"),
                                               n_rep5=("REP5", "sum"), n_y=("y", "sum"),
                                               n_up=("y_up", "sum"), n_dn=("y_dn", "sum")).reset_index()
    blocks = st[st.good].groupby("block").size().to_dict()
    dp = st[st.good & (st.block == "dev")].groupby("dev_part").size().to_dict()
    tiers = st[st.good & (st.block == "holdout")].groupby("tier").size().to_dict()
    ev = sc[sc.REP5]
    r = {"pack_sessions": int(len(st)), "good_sessions": int(st.good.sum()),
         "excluded": st[~st.good][["session", "block", "excluded"]].to_dict("records"),
         "good_by_block": blocks, "dev_parts": dp, "holdout_by_tier": tiers,
         "rows_by_split": u.split.value_counts().to_dict(),
         "symbols": int(u.symbol.nunique()),
         "median_n_E": per.groupby("split").n_E.median().to_dict(),
         "min_n_E": per.groupby("split").n_E.min().to_dict(),
         "median_n_E95": per.groupby("split").n_E95.median().to_dict(),
         "median_rep5_list": per.groupby("split").n_rep5.median().to_dict(),
         "min_rep5_list": per.groupby("split").n_rep5.min().to_dict(),
         "sessions_with_25_up_and_25_down": int(((per.n_up == 25) & (per.n_dn == 25)).sum()),
         "movers_per_session_min_max": [int(per.n_y.min()), int(per.n_y.max())],
         "baseline_missing_cells": {f: int(sc[f"{f}_miss"].sum()) for f in B.BASE9},
         "prev_bar_not_lag1_rows": int((~sc.prev_is_lag1).sum()),
         "hist_gap_rows": sc.groupby("split").hist_gap.sum().to_dict(),
         "hist_gap_symbols": int(sc.symbol[sc.hist_gap].nunique()),
         "hist_gap_rows_that_are_catalogue_members": sc[sc.hist_gap].groupby("split").y.sum().to_dict(),
         "hist_gap_rows_with_REP5": sc[sc.hist_gap].groupby("split").REP5.sum().to_dict(),
         "hist_gap_rows_by_tier": sc[sc.hist_gap].groupby("tier").size().to_dict(),
         "beta_default_1_rows": int((sc.beta_n < 30).sum()),
         "class_unknown_rows": int((~sc.class_known).sum()), "lev_inv_rows": int(sc.lev_inv.sum())}
    cells = {}
    defs = {"B1_B2_REP5": ev.REP5, "B3_B4_lag1": ev.lag_last == 1, "B5_lag2to5": ev.lag_last >= 2,
            "B6_prior_up": ev.last_side == 1, "B7_prior_down": ev.last_side == -1,
            "B8_lag1_up": (ev.lag_last == 1) & (ev.last_side == 1),
            "B9_lag1_down": (ev.lag_last == 1) & (ev.last_side == -1),
            "B10_same": (ev.CNT5 >= 2) & (ev.pattern == "SAME"), "B11_mixed": (ev.CNT5 >= 2) & (ev.pattern == "MIXED"),
            "B12_early_agrees": np.sign(ev.fo20_signed) == ev.last_side}
    for name, m in defs.items():
        x = ev[m]
        c = {}
        for sp in ("dev", "holdout"):
            y = x[x.split == sp]
            for key in ("90", "cl"):
                ok = y[f"valid{key}"] & (y[f"ctrl_n{key}"] > 0)
                c[f"{sp}_{key}"] = {"names": int(len(y)), "no_entry": int((y.m_e < 0).sum()),
                                    "no_valid_exit": int(((y.m_e >= 0) & ~y[f"valid{key}"]).sum()),
                                    "unmatched": int((y[f"valid{key}"] & (y[f"ctrl_n{key}"] == 0)).sum()),
                                    "fewer_than_5_controls": int((y[f"valid{key}"] & y[f"ctrl_n{key}"].between(1, 4)).sum()),
                                    "events": int(ok.sum()), "sessions": int(y[ok].session.nunique())}
        cells[name] = c
    r["B_cells"] = cells
    # A6 matchable cells: rr5 quintile x or20 quintile x atr_pct tercile with >= 1 repeat and >= 3 others (CNT5 = 0)
    a6 = {}
    for sp in ("dev", "holdout"):
        y = sc[sc.split == sp]
        g = y.groupby(["session", "rr5_q5", "or20_q5", "atr_t3"]).agg(rep=("REP5", "sum"), oth=("CNT5", lambda v: int((v == 0).sum())))
        ok = g[(g.rep >= 1) & (g.oth >= 3)]
        a6[sp] = {"repeat_names": int(g.rep.sum()), "in_matchable_cells": int(ok.rep.sum()),
                  "outside_share": float(1 - ok.rep.sum() / g.rep.sum())}
    r["A6_cells"] = a6
    p0 = cells["B1_B2_REP5"]
    d90, h90 = p0["dev_90"], p0["holdout_90"]
    shock_dev = int(st[st.good & (st.session >= B.SHOCK[0]) & (st.session <= B.SHOCK[1])].shape[0])
    r["shock_sessions_in_dev"] = shock_dev
    r["trade_form_rows"] = {sp: {"REP5_valid": int((ev[ev.split == sp].tl_valid).sum()),
                                 "short_etb_not_ssr": int((ev[ev.split == sp].tl_valid & ev[ev.split == sp].etb & ~ev[ev.split == sp].ssr).sum()),
                                 "ssr": int((ev[ev.split == sp].tl_valid & ev[ev.split == sp].ssr).sum()),
                                 "cost_tier_low": int((ev[ev.split == sp].tl_valid & (ev[ev.split == sp].cost_tier == "low")).sum())}
                            for sp in ("dev", "holdout")}
    floors = {
        "dev_sessions>=250": [blocks.get("dev", 0), blocks.get("dev", 0) >= 250],
        "dev_score_sessions>=150": [dp.get("score", 0), dp.get("score", 0) >= 150],
        "holdout_sessions>=120": [blocks.get("holdout", 0), blocks.get("holdout", 0) >= 120],
        "median_rep5_list>=40": [r["median_rep5_list"], min(r["median_rep5_list"].values()) >= 40],
        "median_n_E>=800": [r["median_n_E"], min(r["median_n_E"].values()) >= 800],
        "P0_WAY_dev_events>=10000": [d90["events"], d90["events"] >= 10000],
        "P0_WAY_holdout_events>=5000": [h90["events"], h90["events"] >= 5000],
        "rep5_dropped_no_entry_or_exit<=10%": [
            {sp: round((p0[f"{sp}_90"]["no_entry"] + p0[f"{sp}_90"]["no_valid_exit"]) / p0[f"{sp}_90"]["names"], 5)
             for sp in ("dev", "holdout")},
            all((p0[f"{sp}_90"]["no_entry"] + p0[f"{sp}_90"]["no_valid_exit"]) / p0[f"{sp}_90"]["names"] <= 0.10
                for sp in ("dev", "holdout"))],
        "rep5_unmatched<=20%": [
            {sp: round(p0[f"{sp}_90"]["unmatched"] / p0[f"{sp}_90"]["names"], 5) for sp in ("dev", "holdout")},
            all(p0[f"{sp}_90"]["unmatched"] / p0[f"{sp}_90"]["names"] <= 0.20 for sp in ("dev", "holdout"))],
        "A6_outside_matchable_cell<=20%": [{sp: round(a6[sp]["outside_share"], 5) for sp in a6},
                                          all(a6[sp]["outside_share"] <= 0.20 for sp in a6)],
        "other_B_cells_dev>=2000_events_on_150_sessions": [
            {k: [v["dev_90"]["events"], v["dev_90"]["sessions"]] for k, v in cells.items()},
            all(v["dev_90"]["events"] >= 2000 and v["dev_90"]["sessions"] >= 150 for v in cells.values())],
        "min_footer_ts>=2025-03-01": [str(pd.to_datetime(st.footer_min_utc).min()),
                                     bool(pd.to_datetime(st.footer_min_utc).min() >= pd.Timestamp("2025-03-01", tz="UTC"))],
    }
    r["infra_floors"] = floors
    r["infra_all_pass"] = bool(all(v[1] for v in floors.values()))
    RES["counts"] = r


def check_structure(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    r = {}
    r["duplicate_rows"] = int(u.duplicated(["session", "symbol"]).sum())
    r["rows_in_excluded_or_warmup1_sessions"] = int((~u.session.isin(st[st.good & (st.block != "warmup1")].session)).sum())
    d = pd.read_parquet(os.path.join(out, "universe_dev.parquet"), columns=["session"])
    h = pd.read_parquet(os.path.join(out, "universe_holdout.parquet"), columns=["session"])
    r["dev_copy_range"] = [d.session.min(), d.session.max()]
    r["holdout_copy_range"] = [h.session.min(), h.session.max()]
    cd = pd.read_parquet(os.path.join(out, "controls_dev.parquet"), columns=["session"])
    r["controls_dev_max_session"] = cd.session.max()
    e = u[u.m_e >= 0]
    r["entry_minute_min_max"] = [K3.hhmm(int(e.m_e.min())), K3.hhmm(int(e.m_e.max()))]
    r["entry_before_0951"] = int((e.m_e < 21).sum())
    r["exit90_before_entry"] = int((u.valid90 & (u.mx90 < u.m_e)).sum())
    r["stop_before_entry"] = int((u.tl_stop_min < u.m_e).sum() + (u.ts_stop_min < u.m_e).sum())
    r["spy_entry_not_open_rows"] = int(((u.m_e >= 0) & ~u.spy_e_is_open).sum())
    r["flags_use_only_prior_sessions"] = "lag k = good index - k (k = 1..5); H = sessions <= good index - 6"
    r["rep5_rows_with_lag_session_before_warmup2"] = int((u.REP5 & (u.gidx - u.lag_last < 20)).sum())
    r["both_day_rows"] = int(u.both_day.sum())
    # LR8 formula against mcf.costs.lot_costs (market in / out at one price, one share)
    import yaml
    from mcf import costs as MC
    model = yaml.safe_load(open(os.path.join(B.ROOT, "config", "default.yaml")))["costs"]["live_model"]
    worst = 0.0
    for day in ("2025-04-07", "2025-12-01", "2026-06-01", "2026-12-23"):
        dd = dt.date.fromisoformat(day)
        for p in (5.5, 23.17, 99.0, 250.0, 1234.5):
            a = float(K3.lr8_cost_per_share(np.array([p]), dd)[0])
            b = MC.lot_costs(1, p, 1.0, [(1.0, p, "timestop")], None, dd, model)["total"]
            worst = max(worst, abs(a - b))
    r["lr8_formula_vs_mcf_costs_lot_costs_max_gap_per_share"] = worst
    x = u[u.tl_valid].sample(2000, random_state=1)
    strict = 2 * (0.01 + 1e-4 * x.p_e) + 1.4e-4 * x.p_e
    r["strict_formula_max_gap_R"] = float((strict / x.one_r - x.cost_strict_R).abs().max())
    r["pass"] = bool(r["duplicate_rows"] == 0 and r["rows_in_excluded_or_warmup1_sessions"] == 0
                     and r["entry_before_0951"] == 0 and r["dev_copy_range"][1] <= "2026-05-21"
                     and r["holdout_copy_range"][0] >= "2026-06-01" and r["controls_dev_max_session"] <= "2026-05-21"
                     and worst < 1e-12 and r["stop_before_entry"] == 0 and r["exit90_before_entry"] == 0)
    RES["structure"] = r
    files = {}
    for stem in ("universe", "controls", "catalogue"):
        for sfx in ("", "_dev", "_holdout"):
            p = os.path.join(out, f"{stem}{sfx}.parquet")
            files[f"{stem}{sfx}.parquet"] = {"rows": int(len(pd.read_parquet(p, columns=["session"]))), "sha256": sha(p),
                                             "bytes": os.path.getsize(p)}
    files["sessions.csv"] = {"rows": int(len(st)), "sha256": sha(os.path.join(out, "sessions.csv"))}
    for f in ("build_kh04.py", "check_build.py"):
        files[f"code/{f}"] = {"sha256": sha(os.path.join(HERE, f))}
    RES["files"] = files


# ----------------------------------------------------------------------------------------------------------
def perturb(arr: dict, rng) -> dict:
    """Change every bar starting at or after 09:50 (prices x 0.5..1.5, volume x 0..3) and delete 10% of them."""
    a = {k: v.copy() for k, v in arr.items()}
    shape = a["close"][:, 20:].shape
    f = rng.uniform(0.5, 1.5, shape)
    for k in ("open", "high", "low", "close"):
        a[k][:, 20:] *= f * rng.uniform(0.98, 1.02, shape)
    hi = np.fmax(np.fmax(a["open"][:, 20:], a["close"][:, 20:]), np.fmax(a["high"][:, 20:], a["low"][:, 20:]))
    lo = np.fmin(np.fmin(a["open"][:, 20:], a["close"][:, 20:]), np.fmin(a["high"][:, 20:], a["low"][:, 20:]))
    a["high"][:, 20:], a["low"][:, 20:] = hi, lo
    a["volume"][:, 20:] *= rng.uniform(0, 3, shape)
    kill = rng.uniform(size=shape) < 0.10
    for k in a:
        a[k][:, 20:][kill] = np.nan
    return a


def check_lookahead(out: str, u: pd.DataFrame, st: pd.DataFrame, W: dict, feats: list[str]) -> None:
    assets = K3.list_assets(out)
    good = st[st.good].session.tolist()
    classes = B.load_classes()
    rng = np.random.default_rng(4)
    tests = ["2025-04-07", "2025-09-09", "2026-02-11", "2026-06-01", "2026-09-17", "2026-11-10", "2026-12-23"]
    os.makedirs(os.path.join(out, "chk"), exist_ok=True)
    res, tot_cells, tot_diff, tot_earlier = [], 0, 0, 0
    pre_cols = ["symbol", "n20", "has_late5", "m_o930", "o930", "hi20", "lo20", "vol20", "c950"]
    for d in tests:
        assert d in good
        i = good.index(d)
        day = dt.date.fromisoformat(d)
        p = K3.download(assets, day, os.path.join(out, "chk", f"1min-{d}.parquet"))
        syms, arr, _ = K3.load_minute_grid(p, day)
        os.remove(p)
        daily0, _, _, _ = B.reduce_arrays(syms, arr)
        same_reduce = bool(daily0[list(W["daily"][d].columns)].equals(W["daily"][d]))   # the stored reduce reproduces
        daily1, cat1, _, spy1 = B.reduce_arrays(syms, perturb(arr, rng))
        pre_changed = int((~((daily0[pre_cols] == daily1[pre_cols]) | (daily0[pre_cols].isna() & daily1[pre_cols].isna()))).to_numpy().sum())
        post_changed = int((daily0.close.to_numpy() != daily1.close.to_numpy()).sum())
        # world cut after d (every later session removed), with d's reduced data replaced by the perturbed one
        W2 = {"daily": {s: W["daily"][s] for s in good[:i + 1]}, "cat": {s: W["cat"][s] for s in good[:i + 1]},
              "spy": {s: W["spy"][s] for s in good[:i + 1]}}
        W2["daily"][d], W2["cat"][d], W2["spy"][d] = daily1, cat1, spy1
        st2 = st[st.session <= d]
        u2, _ = B.build_universe(W2, st2, classes)
        a = u[u.session == d].reset_index(drop=True)
        b = u2[u2.session == d].reset_index(drop=True)
        nd = n_diff(a, b, feats)
        a0 = u[u.session < d].reset_index(drop=True)
        b0 = u2[u2.session < d].reset_index(drop=True)
        tcols = feats + ["y", "y_up", "y_dn", "y_pct", "y95", "yfull", "rank_u", "rank_d"]
        nd0 = n_diff(a0, b0, tcols)
        tgt_changed = int((a.y.to_numpy() != b.y.to_numpy()).sum()) if len(a) == len(b) else -1
        res.append({"session": d, "block": B.block_of(d), "stored_reduce_reproduced": same_reduce,
                    "rows": int(len(a)), "feature_cells": int(len(a) * len(feats)), "feature_cells_changed": nd,
                    "pre_0950_reduce_cells_changed": pre_changed, "symbols_whose_close_changed": post_changed,
                    "target_y_rows_changed_by_the_perturbation": tgt_changed,
                    "earlier_rows": int(len(a0)), "earlier_cells_changed_after_cut": nd0})
        tot_cells += len(a) * len(feats)
        tot_diff += nd if nd >= 0 else 10 ** 9
        tot_earlier += nd0 if nd0 >= 0 else 10 ** 9
        log(f"lookahead {d}: {res[-1]}")
    RES["lookahead"] = {"tests": res, "feature_columns": len(feats), "feature_cells_checked": int(tot_cells),
                        "feature_cells_changed": int(tot_diff), "earlier_cells_changed_after_cut": int(tot_earlier),
                        "pass": bool(tot_diff == 0 and tot_earlier == 0 and all(t["stored_reduce_reproduced"] for t in res)
                                     and all(t["pre_0950_reduce_cells_changed"] == 0 for t in res)
                                     and all(t["symbols_whose_close_changed"] > 0 for t in res))}


# ----------------------------------------------------------------------------------------------------------
# Independent recomputation (separate, plain pandas / loop code; nothing imported from build_kh04 except paths)
# ----------------------------------------------------------------------------------------------------------
def read_pack_plain(path: str) -> pd.DataFrame:
    m = pd.read_parquet(path)
    assert m.ts.min() >= pd.Timestamp("2025-03-01", tz="UTC")
    et = m.ts.dt.tz_convert(ET)
    m["m"] = et.dt.hour * 60 + et.dt.minute - 570
    m = m[(m.m >= 0) & (m.m < 390)]
    m = m.drop_duplicates(["symbol", "ts"], keep="last")
    m = m[m.low > 0]
    return m[["symbol", "m", "open", "high", "low", "close", "volume"]].sort_values(["symbol", "m"])


def plain_daily(m: pd.DataFrame) -> pd.DataFrame:
    g = m.groupby("symbol")
    d = pd.DataFrame({"open": g.open.first(), "high": g.high.max(), "low": g.low.min(), "close": g.close.last(),
                      "dv": (m.close * m.volume).groupby(m.symbol).sum()})
    e = m[m.m < 20]
    d["vol20"] = e.groupby("symbol").volume.sum().reindex(d.index).fillna(0.0)
    return d


def plain_best_moves(m: pd.DataFrame, syms: list[str]) -> pd.DataFrame:
    """Best 90-minute move per symbol and side from 09:50, price units (loop over decision points, wide frames)."""
    x = m[m.symbol.isin(syms)]
    H = x.pivot(index="m", columns="symbol", values="high").reindex(range(390))
    L = x.pivot(index="m", columns="symbol", values="low").reindex(range(390))
    C = x.pivot(index="m", columns="symbol", values="close").reindex(range(390))
    Cf = C.ffill()
    bu = pd.Series(-np.inf, index=C.columns)
    bd = pd.Series(-np.inf, index=C.columns)
    for m0 in range(20, 331, 5):
        c = Cf.loc[m0 - 1]
        k = min(m0 + 89, 384)
        ok = (C.loc[m0:k].notna().sum() >= 5) & c.notna()
        up = (H.loc[m0:k].max() - c).where(ok)
        dn = (c - L.loc[m0:k].min()).where(ok)
        bu = bu.where(~(up > bu), up)
        bd = bd.where(~(dn > bd), dn)
    return pd.DataFrame({"up": bu.replace(-np.inf, np.nan), "dn": bd.replace(-np.inf, np.nan)})


def indep_target(out: str, assets: dict, good: list[str], target: str, u: pd.DataFrame, picks: list[str]) -> list[dict]:
    from mcf.features import atr as mcf_atr
    i = good.index(target)
    win = good[i - 61:i + 1]
    dly, minute = {}, {}
    for s in win:
        day = dt.date.fromisoformat(s)
        p = K3.download(assets, day, os.path.join(out, "chk", f"1min-{s}.parquet"))
        m = read_pack_plain(p)
        os.remove(p)
        dly[s] = plain_daily(m)
        if s in win[-6:]:
            minute[s] = m
    panel = pd.concat([dly[s].assign(session=s) for s in win]).reset_index().sort_values(["symbol", "session"])

    def facts(sym: str, s: str) -> dict | None:
        """Everything known before the open of s for one symbol, from its own daily rows before s."""
        h = panel[(panel.symbol == sym) & (panel.session < s)]
        if len(h) < 20:
            return None
        hh = h.set_index("session")[["open", "high", "low", "close"]]
        a14 = float(mcf_atr(hh, 14).iloc[-1])
        pc = float(h.close.iloc[-1])
        prevc = h.close.shift()
        tr = pd.concat([h.high - h.low, (h.high - prevc).abs(), (h.low - prevc).abs()], axis=1).max(axis=1)
        return {"n": len(h), "pc": pc, "atr": a14, "adv": float(h.dv.iloc[-20:].mean()), "tr": tr, "h": h}

    def eligible(s: str) -> pd.DataFrame:
        """E(s) with independent code: floors, price-break hold (14 sessions), 09:50 coverage."""
        j = good.index(s)
        m = minute[s]
        e = m[m.m < 20].groupby("symbol").m.agg(n20="size", late=lambda v: (v >= 15).any())
        rows = []
        for sym, g in panel[panel.session <= s].groupby("symbol"):
            if g.session.iloc[-1] != s or len(g) < 21:
                continue
            h = g.iloc[:-1]
            pc = h.close.iloc[-1]
            prevc = h.close.shift()
            tr = pd.concat([h.high - h.low, (h.high - prevc).abs(), (h.low - prevc).abs()], axis=1).max(axis=1)
            a14 = tr.iloc[-14:].mean()
            if not (pc >= 5 and a14 / pc >= 0.01 and h.dv.iloc[-20:].mean() >= 75e6):
                continue
            gg = g[g.session >= good[j - 14]]
            ratio = np.log(gg.open / g.close.shift().reindex(gg.index)).abs()
            if (ratio >= np.log(1.5)).any():
                continue
            if sym not in e.index or e.n20[sym] < 15 or not e.late[sym]:
                continue
            rows.append((sym, a14, h.dv.iloc[-20:].mean()))
        return pd.DataFrame(rows, columns=["symbol", "atr", "adv"]).set_index("symbol")

    members = {}
    for k in range(0, 6):
        s = good[i - k]
        E = eligible(s)
        mv = plain_best_moves(minute[s], list(E.index)).reindex(E.index)
        mv["up_atr"], mv["dn_atr"] = mv.up / E.atr, mv.dn / E.atr
        mv["sym"] = mv.index
        top_u = mv.dropna(subset=["up_atr"]).sort_values(["up_atr", "sym"], ascending=[False, True]).index[:25]
        top_d = mv.dropna(subset=["dn_atr"]).sort_values(["dn_atr", "sym"], ascending=[False, True]).index[:25]
        members[k] = {"E": E, "mv": mv, "up": set(top_u), "dn": set(top_d)}
    out_rows = []
    # whole-list comparison for the target session and its 5 lags (names only)
    for k in range(0, 6):
        s = good[i - k]
        b = u[u.session == s]
        # the plain code sees 62 sessions only: a name whose last 20 daily bars reach further back (packs with
        # gaps, column span20) cannot be rebuilt here; it is counted and left out of the comparison, and the
        # build's lists are re-cut among the names the plain code can see (first 25 by the build's own rank)
        seen = b.span20 <= 61 - k
        bs = b[seen]
        exp_u = set(bs[bs.rank_u >= 1].sort_values("rank_u").symbol.iloc[:25])
        exp_d = set(bs[bs.rank_d >= 1].sort_values("rank_d").symbol.iloc[:25])
        out_rows.append({"kind": "list", "session": s, "lag": k, "E_indep": int(len(members[k]["E"])),
                         "E_build": int(len(b)), "E_build_not_rebuildable_in_62_sessions": int((~seen).sum()),
                         "of_them_catalogue_members": int(b.y[~seen].sum()),
                         "E_symmetric_difference": int(len(set(members[k]["E"].index) ^ set(bs.symbol))),
                         "up25_symmetric_difference": int(len(members[k]["up"] ^ exp_u)),
                         "dn25_symmetric_difference": int(len(members[k]["dn"] ^ exp_d))})
    spy_t = minute[target][minute[target].symbol == "SPY"].set_index("m")
    spy_hist = panel[panel.symbol == "SPY"].set_index("session").close
    import yaml
    from mcf import costs as MC
    model = yaml.safe_load(open(os.path.join(B.ROOT, "config", "default.yaml")))["costs"]["live_model"]
    day = dt.date.fromisoformat(target)
    for sym in picks:
        row = u[(u.session == target) & (u.symbol == sym)].iloc[0]
        f = facts(sym, target)
        bars = minute[target][minute[target].symbol == sym].set_index("m")
        o = {}
        atr14, pc = f["atr"], f["pc"]
        o["prev_close"], o["atr14"], o["adv20"] = pc, atr14, f["adv"]
        o["atr_pct"], o["ladv"] = atr14 / pc, np.log(f["adv"])
        o["prng"], o["rr5"] = f["tr"].iloc[-1] / atr14, f["tr"].iloc[-5:].mean() / atr14
        o["pdv"] = f["h"].dv.iloc[-1] / f["adv"]
        early = bars[bars.index < 20]
        o930 = early.open.iloc[0]
        o["gap"] = abs(o930 - pc) / atr14
        o["or20"] = (early.high.max() - early.low.min()) / atr14
        o["rvol20"] = early.volume.sum() / f["h"].vol20.iloc[-20:].mean()
        o["fo20"] = abs(early.close.iloc[-1] - o930) / atr14
        # beta: prior 60 good sessions, both closes on consecutive good sessions
        cl = f["h"].set_index("session").close.reindex(win[:-1])
        rn, rs = np.log(cl / cl.shift()), np.log(spy_hist.reindex(win[:-1]) / spy_hist.reindex(win[:-1]).shift())
        ok = (rn.notna() & rs.notna()).to_numpy().copy()
        ok[:len(ok) - 60] = False
        if ok.sum() >= 30:
            o["beta"] = float(np.clip(np.polyfit(rs.to_numpy()[ok], rn.to_numpy()[ok], 1)[0], -3, 4))
        else:
            o["beta"] = 1.0
        # flags
        cnt, lag_last, last_side = 0, 0, 0
        for k in range(1, 6):
            mu, md = sym in members[k]["up"], sym in members[k]["dn"]
            o[f"mem_{k}"] = float(mu or md)
            if mu or md:
                cnt += 1
                if lag_last == 0:
                    lag_last = k
                    mv = members[k]["mv"].loc[sym]
                    last_side = (1 if mv.up_atr >= mv.dn_atr else -1) if (mu and md) else (1 if mu else -1)
                    o["last_move_atr"] = float(mv.up_atr if last_side > 0 else mv.dn_atr)
        o["CNT5"], o["lag_last"], o["last_side"] = float(cnt), float(lag_last), float(last_side)
        o["y"] = float(sym in members[0]["up"] or sym in members[0]["dn"])
        mv0 = members[0]["mv"].loc[sym]
        o["mv_u_atr"], o["mv_d_atr"] = float(mv0.up_atr), float(mv0.dn_atr)
        # entry, exits, adjusted moves
        eb = bars[(bars.index >= 21) & (bars.index <= 25)]
        if len(eb):
            m_e, p_e = int(eb.index[0]), float(eb.open.iloc[0])
            o["m_e"], o["p_e"] = float(m_e), p_e
            s_e = float(spy_t.open[m_e])
            one_r = 0.25 * atr14
            for key, k_end in (("60", m_e + 59), ("90", m_e + 89), ("cl", 384)):
                xb = bars[(bars.index >= m_e) & (bars.index <= k_end)]
                if not len(xb) or xb.index[-1] < k_end - 4:
                    continue
                p_h = float(xb.close.iloc[-1])
                s_h = float(spy_t.close[spy_t.index <= xb.index[-1]].iloc[-1])
                o[f"raw{key}"] = np.log(p_h / p_e) * p_e / atr14
                o[f"adj{key}"] = (np.log(p_h / p_e) - o["beta"] * np.log(s_h / s_e)) * p_e / atr14
                if key != "90":
                    continue
                for tag, sd in (("tl", 1), ("ts", -1)):
                    stop = p_e - sd * one_r
                    exit_px, why = p_h, "timestop"
                    for mm, bar in bars[(bars.index >= m_e) & (bars.index <= k_end)].iterrows():
                        if (sd > 0 and bar.low <= stop) or (sd < 0 and bar.high >= stop):
                            exit_px = min(bar.open, stop) if sd > 0 else max(bar.open, stop)
                            why = "stop"
                            break
                    gross = sd * (exit_px - p_e)
                    fees = sum(MC.fees(-1, p_e, 1.0, [(1.0, p_e, why)], day, model).values())
                    lr8 = p_e * float(model["entry_bps"]) / 1e4 + fees + (
                        max(0.02, 4e-4 * exit_px) if why == "stop" else max(0.01, p_e / 1e4))
                    strict = 2 * (0.01 + p_e / 1e4) + 1.4 * p_e / 1e4
                    o[f"{tag}_stopped"] = float(why == "stop")
                    o[f"{tag}_gross_R"] = gross / one_r
                    o[f"{tag}_R_lr8"] = (gross - lr8) / one_r
                    o[f"{tag}_R_strict"] = (gross - strict - (max(0.02, 4e-4 * exit_px) if why == "stop" else 0.0)) / one_r
            o["cost_lr8_R"] = MC.lot_costs(1, p_e, 1.0, [(1.0, p_e, "timestop")], None, day, model)["total"] / one_r
            o["cost_strict_R"] = (2 * (0.01 + p_e / 1e4) + 1.4 * p_e / 1e4) / one_r
        worst, bad = 0.0, []
        for k, v in o.items():
            bv = float(row[k])
            dlt = 0.0 if (np.isnan(v) and np.isnan(bv)) else abs(v - bv) / max(1.0, abs(bv))
            if not dlt <= 1e-9:
                bad.append(k)
            worst = max(worst, dlt if np.isfinite(dlt) else 9e9)
        out_rows.append({"kind": "row", "session": target, "symbol": sym, "fields": len(o), "max_rel_diff": worst,
                         "fields_off": bad, "rep5": bool(row.REP5), "stopped_long": bool(row.tl_stopped),
                         "stopped_short": bool(row.ts_stopped)})
    return out_rows


def check_indep(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    assets = K3.list_assets(out)
    good = st[st.good].session.tolist()
    rng = np.random.default_rng(11)
    res = []
    for target in ("2025-10-22", "2026-11-12"):                 # one DEV (2-year history bars), one HOLDOUT (Live session bars)
        b = u[(u.session == target) & u.valid90 & u.valid60 & u.validcl & (u.beta_n >= 30) & ~u.hist_gap]
        gi = st[st.good].set_index("session").gidx[target]
        ok5 = np.ones(len(b), bool)                       # flags must be rebuildable: no gappy lag-session member
        for k in range(1, 6):
            lagset = set(u.symbol[(u.gidx == gi - k) & (u.span20 > 61 - k) & u.y])
            ok5 &= ~b.symbol.isin(lagset).to_numpy()
        b = b[ok5]
        picks = []
        for mask in (b.REP5 & (b.CNT5 >= 2), b.REP5 & (b.lag_last == 1) & (b.last_side == 1),
                     b.REP5 & (b.last_side == -1) & (b.lag_last >= 2), b.REP5 & b.tl_stopped & ~b.ts_stopped,
                     ~b.REP5 & b.ts_stopped & ~b.tl_stopped, ~b.REP5 & ~b.tl_stopped & ~b.ts_stopped,
                     ~b.REP5 & b.lev_inv):
            c = sorted(set(b.symbol[mask]) - set(picks))
            if c:
                picks.append(str(rng.choice(c)))
        res += indep_target(out, assets, good, target, u, picks)
        log(f"indep {target}: {res[-len(picks):]}")
    rows = [r for r in res if r["kind"] == "row"]
    lists = [r for r in res if r["kind"] == "list"]
    # H recomputed with a plain loop on 300 random rows of the universe file
    mem = {(s, y) for s, y in zip(u.symbol[u.y], u.gidx[u.y])}
    el = u.groupby("symbol").gidx.apply(set).to_dict()
    smp = u.sample(300, random_state=5)
    hbad = 0
    for r in smp.itertuples():
        n = sum(1 for g in el[r.symbol] if g <= r.gidx - 6)
        k = sum(1 for g in el[r.symbol] if g <= r.gidx - 6 and (r.symbol, g) in mem)
        hbad += abs((k + 2) / (n + 50) - r.H) > 1e-12
    RES["indep"] = {"rows": rows, "lists": lists, "rows_checked": len(rows),
                    "fields_per_row": sorted({r["fields"] for r in rows}),
                    "max_rel_diff": max(r["max_rel_diff"] for r in rows),
                    "list_symmetric_differences_total": int(sum(r["E_symmetric_difference"] + r["up25_symmetric_difference"]
                                                               + r["dn25_symmetric_difference"] for r in lists)),
                    "H_rows_checked": 300, "H_rows_off": int(hbad),
                    "pass": bool(max(r["max_rel_diff"] for r in rows) < 1e-9 and hbad == 0
                                 and all(r["up25_symmetric_difference"] == 0 and r["dn25_symmetric_difference"] == 0
                                         and r["E_symmetric_difference"] == 0 for r in lists))}


# ----------------------------------------------------------------------------------------------------------
def check_dead(out: str, u: pd.DataFrame, st: pd.DataFrame, W: dict) -> None:
    good = st[st.good].session.tolist()
    scored = st[st.scored].session.tolist()
    first60, last60 = scored[:60], scored[-60:]
    early = u[u.session.isin(first60)]
    names = set(early.symbol)
    late_pack = set().union(*[set(W["daily"][s].symbol) for s in last60])
    last_seen = {}
    for s in good:
        for x in W["daily"][s].symbol:
            last_seen[x] = s
    gone = sorted(names - late_pack)
    late_E = set(u[u.session.isin(last60)].symbol)
    rep_early = set(early.symbol[early.REP5])
    mem_early = set(early.symbol[early.y])
    allp = [len(W["daily"][s]) for s in good]
    r = {"eligible_names_first_60_scored_sessions": len(names),
         "of_them_absent_from_every_pack_of_last_60_scored_sessions": len(gone),
         "share_gone": round(len(gone) / len(names), 4),
         "gone_names_last_seen": {x: last_seen[x] for x in gone},
         "gone_that_were_repeat_flagged_in_first_60": len(set(gone) & rep_early),
         "gone_that_were_catalogue_members_in_first_60": len(set(gone) & mem_early),
         "repeat_flagged_names_first_60": len(rep_early),
         "eligible_first_60_still_in_packs_but_never_eligible_in_last_60": len((names & late_pack) - late_E),
         "pack_symbols_first_good_session": allp[0], "pack_symbols_last_good_session": allp[-1],
         "pack_symbols_min_max": [min(allp), max(allp)],
         "symbols_ever_in_good_packs": len(last_seen),
         "symbols_whose_last_pack_is_before_the_final_20_good_sessions": int(sum(v < good[-20] for v in last_seen.values())),
         "eligible_symbols_ever": int(u.symbol.nunique()),
         "eligible_symbols_whose_last_pack_is_before_the_final_20_good_sessions":
             int(sum(last_seen[x] < good[-20] for x in set(u.symbol))),
         "round9_symbol_list": "not found as a symbol file in the repo (research/steady_1201/round9 holds code and "
                               "trade files only; the trade files were NOT opened: they may hold locked-block dates)"}
    RES["dead_tickers"] = r


def check_overlap(out: str, u: pd.DataFrame) -> None:
    mv = pd.read_csv(os.path.join(B.ROOT, "research", "bdi", "moves", "moves.csv"),
                     usecols=["date", "side", "symbol", "decision", "set"])       # names, sides and clock only
    mv = mv[mv["set"] == "all"]
    r = {}
    for key, cu, cd in (("CAT75", "y_up", "y_dn"), ("CAT95", "y95_up", "y95_dn"), ("CATFULL", "yfull_up", "yfull_dn")):
        sh, rb, f50, n50, per = 0, 0, 0, 0, []
        for dd, g in mv.groupby("date"):
            b = u[u.session == dd]
            if not len(b):
                continue
            a_s, a_r = 0, 0
            for side, col in (("long", cu), ("short", cd)):
                t = set(b.symbol[b[col]])
                gs = g[g.side == side]
                a_s += len(t & set(gs.symbol))
                a_r += len(t)
                g2 = gs[gs.decision >= "09:50"]
                f50 += len(set(g2.symbol) & t)
                n50 += g2.symbol.nunique()
            sh, rb = sh + a_s, rb + a_r
            per.append(a_s / a_r)
        r[key] = {"shared_sessions": len(per), "share_of_rebuilt_top25_names_in_stored_all_set": round(sh / rb, 4),
                  "per_session_min": round(min(per), 3), "per_session_median": round(float(np.median(per)), 3),
                  "share_of_stored_names_decided_from_0950_found_in_rebuilt": round(f50 / n50, 4)}
    r["stored_sessions_all_set"] = int(mv.date.nunique())
    r["stored_rows_decided_before_0950_share"] = round(float((mv.decision < "09:50").mean()), 4)
    r["bar_55pct_CAT75"] = bool(r["CAT75"]["share_of_rebuilt_top25_names_in_stored_all_set"] >= 0.55)
    RES["overlap_stored_catalogue"] = r


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="counts,structure,dead,overlap,lookahead,indep")
    a = ap.parse_args()
    out = a.out
    path = os.path.join(out, "check_build.json")
    if os.path.exists(path):
        RES.update(json.load(open(path)))
    st = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False)
    u = pd.read_parquet(os.path.join(out, "universe.parquet"))
    feats = json.load(open(os.path.join(out, "build_counts.json")))["feature_cols"]
    only = a.only.split(",")
    W = B.load_world(out, st[st.good].session.tolist()) if set(only) & {"dead", "lookahead"} else None
    for name, fn in (("counts", lambda: check_counts(out, u, st)), ("structure", lambda: check_structure(out, u, st)),
                     ("dead", lambda: check_dead(out, u, st, W)), ("overlap", lambda: check_overlap(out, u)),
                     ("lookahead", lambda: check_lookahead(out, u, st, W, feats)),
                     ("indep", lambda: check_indep(out, u, st))):
        if name in only:
            fn()
            log(f"check {name} done")
            json.dump(RES, open(path, "w"), indent=1, default=str)
    RES["configurations_scored_so_far"] = 0
    json.dump(RES, open(path, "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
