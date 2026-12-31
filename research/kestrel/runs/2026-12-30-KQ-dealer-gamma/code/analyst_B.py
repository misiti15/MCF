"""KQ-05 dealer gamma, analyst B: Block B of PREREG.md (MCF-anchored afternoon: continue or reverse).

Educational only - not financial advice.

Usage (from anywhere):
    python code/analyst_B.py dev       # DEV block only; writes results/B_dev.md + results/B_dev.json
    python code/analyst_B.py holdout   # ONCE: scores the HOLDOUT (and re-prints DEV beside it);
                                       # writes results/B_holdout.md + .json + B_tables.md; refuses to run twice

Inputs (read-only): data/signal.csv (as given), data/spy_1min.csv.gz, data/facts.csv (not needed: every
decision-time input used here is already in signal.csv), /home/user/MCF/config/default.yaml + mcf.costs (LR8).
In `dev` mode the minute bars of HOLDOUT sessions are dropped at load, before any outcome is computed.

Configurations (numbering of PREREG section 8): 14 B1, 15 B2, 16 B3, 17 B4, 18 B5, 19 B6, 20 B7, 21 B8, 22 B9,
23 B10. Nothing else is run. Seeds: session bootstrap 10,000 resamples, seed 20261230 (fresh generator per
estimate, so results do not depend on the order of the tests).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, "/home/user/MCF")
from mcf.costs import lot_costs  # noqa: E402  (read-only import, LR8)

RUN = Path(__file__).resolve().parents[1]
DATA, RES = RUN / "data", RUN / "results"
SEED, NBOOT, NW_LAG = 20261230, 10_000, 5
LOCK_A, LOCK_B = "2024-11-01", "2025-02-28"
H_MIN = 235  # planned holding minutes 12:00 -> 15:55


# ------------------------------------------------------------------------------------------------ helpers
def norm_p(t: float) -> float:
    """Two-sided p from the normal distribution."""
    if t is None or not np.isfinite(t):
        return float("nan")
    return math.erfc(abs(t) / math.sqrt(2.0))


def ols(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    return np.linalg.lstsq(X, y, rcond=None)[0]


def nw_fit(X: np.ndarray, y: np.ndarray, lag: int = NW_LAG):
    """OLS with Newey-West (Bartlett) standard errors; rows must be in date order."""
    n, k = X.shape
    b = ols(X, y)
    e = y - X @ b
    xe = X * e[:, None]
    S = xe.T @ xe
    for l in range(1, lag + 1):
        w = 1.0 - l / (lag + 1.0)
        G = xe[l:].T @ xe[:-l]
        S += w * (G + G.T)
    XtXi = np.linalg.inv(X.T @ X)
    V = XtXi @ S @ XtXi
    se = np.sqrt(np.diag(V))
    return b, se, b / se


def boot_idx(n: int) -> np.ndarray:
    return np.random.default_rng(SEED).integers(0, n, size=(NBOOT, n))


def boot_coef(X: np.ndarray, y: np.ndarray, j: int):
    idx = boot_idx(len(y))
    out = np.empty(NBOOT)
    for r in range(NBOOT):
        ii = idx[r]
        out[r] = ols(X[ii], y[ii])[j]
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def boot_mean(x: np.ndarray):
    idx = boot_idx(len(x))
    m = x[idx].mean(axis=1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def boot_diff(mask: np.ndarray, x: np.ndarray):
    """Session bootstrap of mean(x | mask) - mean(x | ~mask); sessions resampled jointly."""
    n = len(x)
    idx = boot_idx(n)
    mk, xv = mask[idx], x[idx]
    a = (xv * mk).sum(axis=1) / np.maximum(mk.sum(axis=1), 1)
    b = (xv * ~mk).sum(axis=1) / np.maximum((~mk).sum(axis=1), 1)
    d = a - b
    return [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]


def six(x: np.ndarray) -> dict:
    """The six fixed figures of a per-session series (one row per session)."""
    x = np.asarray(x, float)
    n = len(x)
    if n == 0:
        return {"n": 0}
    tot, avg = float(x.sum()), float(x.mean())
    sd = float(x.std(ddof=1)) if n > 1 else float("nan")
    t = avg / (sd / math.sqrt(n)) if n > 1 and sd > 0 else float("nan")
    srt = np.sort(x)
    wo1 = float(srt[:-1].mean()) if n > 1 else float("nan")
    wo2 = float(srt[:-2].mean()) if n > 2 else float("nan")
    share = float(srt[-1] / tot) if tot > 0 else None  # "n/a" when the total is not positive
    return {"n": n, "avg": avg, "wo_best": wo1, "best_share": share, "day_t": t, "wo_top2": wo2, "total": tot,
            "p": norm_p(t), "ci": boot_mean(x) if n > 1 else [float("nan")] * 2}


def reg_row(X: np.ndarray, y: np.ndarray, j: int, dates: np.ndarray) -> dict:
    """Regression row with the prereg's fixed meanings (section 6)."""
    b, se, t = nw_fit(X, y)
    coef = float(b[j])
    sgn = 1.0 if coef >= 0 else -1.0

    def drop_one(Xc, yc):
        best_i, best_v = None, None
        for i in range(len(yc)):
            keep = np.ones(len(yc), bool)
            keep[i] = False
            v = float(ols(Xc[keep], yc[keep])[j])
            if best_v is None or sgn * v < sgn * best_v:
                best_i, best_v = i, v
        return best_i, best_v

    i1, c1 = drop_one(X, y)
    k1 = np.ones(len(y), bool)
    k1[i1] = False
    i2, c2 = drop_one(X[k1], y[k1])
    d1 = str(dates[i1])
    d2 = str(dates[k1][i2])
    return {"n": int(len(y)), "coef": coef, "se": float(se[j]), "t": float(t[j]), "p": norm_p(float(t[j])),
            "ci": boot_coef(X, y, j), "wo_best": c1, "best_share": (1.0 - c1 / coef) if coef != 0 else None,
            "wo_top2": c2, "dropped": [d1, d2], "all_coefs": [float(v) for v in b], "all_t": [float(v) for v in t]}


# ------------------------------------------------------------------------------------------------ data
def load(blocks: list[str]):
    sig = pd.read_csv(DATA / "signal.csv", dtype={"session": str})
    sig = sig[(sig["valid"] == 1) & (sig["block"].isin(blocks))].copy()
    assert not ((sig["session"] >= LOCK_A) & (sig["session"] <= LOCK_B)).any(), "locked block in signal rows"
    keep = set(sig["session"])
    parts = []
    for ch in pd.read_csv(DATA / "spy_1min.csv.gz", dtype={"session": str, "minute": str}, chunksize=50_000):
        ch = ch[ch["session"].isin(keep)]  # other blocks / invalid sessions are dropped before any use
        if len(ch):
            parts.append(ch)
    bars = pd.concat(parts, ignore_index=True)
    assert not ((bars["session"] >= LOCK_A) & (bars["session"] <= LOCK_B)).any(), "locked block in bars"
    return sig.sort_values("session").reset_index(drop=True), bars


def lr8_model():
    cfg = yaml.safe_load(open("/home/user/MCF/config/default.yaml"))
    return cfg["costs"]["live_model"]


def outcomes(sig: pd.DataFrame, bars: pd.DataFrame, model: dict) -> pd.DataFrame:
    rows = []
    for ses, g in bars.groupby("session", sort=True):
        g = g.set_index("minute")
        assert len(g) == 391, (ses, len(g))
        s = sig.loc[sig["session"] == ses].iloc[0]
        o0950 = g.at["09:50", "o"]
        p1200, p1300, p1555 = g.at["11:59", "c"], g.at["12:59", "c"], g.at["15:54", "c"]
        m12, a12 = math.log(p1200 / o0950) * 1e4, math.log(p1555 / p1200) * 1e4
        m13, a13 = math.log(p1300 / o0950) * 1e4, math.log(p1555 / p1300) * 1e4
        sigma = float(s["sigma_used"])
        g_s = math.log(s["px_0950"] / s["prior_close"]) / (sigma / math.sqrt(252.0))
        row = {"session": ses, "block": s["block"], "regime": s["ngr_regime"], "ngr_z": s["ngr_z"],
               "alt1_z": s["alt1_z"], "alt2_z": s["alt2_z"], "g_s": g_s, "m12": m12, "a12": a12, "m13": m13,
               "a13": a13, "weekday": s["weekday"]}
        # ---- trade (decision 12:00 on sign(m12); entry open of 12:00 bar; exit open of 15:55 bar; stop 1R)
        entry, exit_t = float(g.at["12:00", "o"]), float(g.at["15:55", "o"])
        dist = entry * sigma / math.sqrt(252.0) * math.sqrt(H_MIN / 390.0)
        win = g.loc["12:00":"15:54"]
        assert len(win) == 235, (ses, len(win))
        for name, side in (("mom", np.sign(m12)), ("fade", -np.sign(m12))):
            if side == 0:
                row.update({f"{name}_r": np.nan, f"{name}_bp": np.nan, f"{name}_stop": np.nan, f"{name}_cost_bp": np.nan})
                continue
            side = int(side)
            stop = entry - side * dist
            px, why = exit_t, "timestop"
            lo, hi, op = win["l"].values, win["h"].values, win["o"].values
            for i in range(len(win)):
                if (side == 1 and lo[i] <= stop) or (side == -1 and hi[i] >= stop):
                    beyond = (side == 1 and op[i] < stop) or (side == -1 and op[i] > stop)
                    px, why = (float(op[i]) if beyond else stop), "stop"
                    break
            cost = lot_costs(side, entry, 100, [(100, px, why)], None, ses, model)["total"] / 100.0
            gross = side * (px - entry)
            row.update({f"{name}_r": (gross - cost) / dist, f"{name}_bp": gross / entry * 1e4,
                        f"{name}_stop": 1.0 if why == "stop" else 0.0, f"{name}_cost_bp": cost / entry * 1e4,
                        f"{name}_r_gross": gross / dist})
        row["stop_bp"] = dist / entry * 1e4
        rows.append(row)
    out = pd.DataFrame(rows).sort_values("session").reset_index(drop=True)
    assert len(out) == len(sig), (len(out), len(sig))
    return out


# ------------------------------------------------------------------------------------------------ tests
def agree_reg(d: pd.DataFrame, mcol: str, acol: str, zcol: str) -> dict:
    u = d[(d[mcol] != 0) & (d[acol] != 0)]
    y = (np.sign(u[mcol]) == np.sign(u[acol])).astype(float).values
    X = np.column_stack([np.ones(len(u)), u[zcol].values, u["g_s"].values])
    r = reg_row(X, y, 1, u["session"].values)
    r["base_rate"] = float(y.mean())
    r["dropped_zero"] = int(len(d) - len(u))
    return r


def b3_reg(d: pd.DataFrame) -> dict:
    m, z, g = d["m12"].values, d["ngr_z"].values, d["g_s"].values
    X = np.column_stack([np.ones(len(d)), m, z, m * z, g, m * g])
    return reg_row(X, d["a12"].values, 3, d["session"].values)


def b4(d: pd.DataFrame) -> dict:
    u = d[(d["m12"] != 0) & (d["a12"] != 0)].copy()
    u["agree"] = (np.sign(u["m12"]) == np.sign(u["a12"])).astype(float)
    out = {"base_rate": float(u["agree"].mean()), "n": int(len(u)), "terciles": {}}
    for reg in ("low", "mid", "high"):
        v = u[u["regime"] == reg]
        prod = (np.sign(v["m12"]) * v["a12"]).values
        out["terciles"][reg] = {"n": int(len(v)), "agree_rate": float(v["agree"].mean()), "prod_bp": six(prod)}
    lo, hi = u[u["regime"] == "low"]["agree"], u[u["regime"] == "high"]["agree"]
    p1, p2, n1, n2 = lo.mean(), hi.mean(), len(lo), len(hi)
    pp = (lo.sum() + hi.sum()) / (n1 + n2)
    z = (p1 - p2) / math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    out.update({"diff_low_minus_high": float(p1 - p2), "z": float(z), "p": norm_p(float(z))})
    # bootstrap CI of the difference (sessions resampled jointly over low + high)
    w = u[u["regime"].isin(["low", "high"])]
    out["ci"] = boot_diff((w["regime"] == "low").values, w["agree"].values)
    allprod = (np.sign(u["m12"]) * u["a12"]).values
    out["prod_all_bp"] = six(allprod)
    return out


def trade_row(d: pd.DataFrame, name: str, regime: str | None) -> dict:
    t = d[d[f"{name}_r"].notna()]
    sel = t if regime is None else t[t["regime"] == regime]
    r = six(sel[f"{name}_r"].values)
    r.update({"win_rate": float((sel[f"{name}_r"] > 0).mean()), "bp_before": float(sel[f"{name}_bp"].mean()),
              "cost_bp": float(sel[f"{name}_cost_bp"].mean()), "stop_rate": float(sel[f"{name}_stop"].mean()),
              "r_before": float(sel[f"{name}_r_gross"].mean()), "stop_bp_median": float(sel["stop_bp"].median())})
    if regime is not None:
        oth = t[t["regime"] != regime][f"{name}_r"].values
        x = sel[f"{name}_r"].values
        se = math.sqrt(x.var(ddof=1) / len(x) + oth.var(ddof=1) / len(oth))
        wt = (x.mean() - oth.mean()) / se
        r.update({"other_n": int(len(oth)), "other_avg": float(oth.mean()), "diff": float(x.mean() - oth.mean()),
                  "welch_t": float(wt), "welch_p": norm_p(float(wt)),
                  "diff_ci": boot_diff((t["regime"] == regime).values, t[f"{name}_r"].values)})
    return r


def run_block(d: pd.DataFrame) -> dict:
    res = {"n_sessions": int(len(d)), "first": d["session"].min(), "last": d["session"].max(),
           "regime_counts": {k: int(v) for k, v in d["regime"].value_counts().items()},
           "zero_m12": int((d["m12"] == 0).sum()), "zero_a12": int((d["a12"] == 0).sum())}
    res["B1"] = agree_reg(d, "m12", "a12", "ngr_z")
    res["B2"] = agree_reg(d, "m13", "a13", "ngr_z")
    res["B3"] = b3_reg(d)
    res["B4"] = b4(d)
    res["B5"] = agree_reg(d, "m12", "a12", "alt1_z")
    res["B6"] = agree_reg(d, "m12", "a12", "alt2_z")
    res["B7"] = trade_row(d, "mom", None)
    res["B8"] = trade_row(d, "mom", "low")
    res["B9"] = trade_row(d, "mom", "high")
    res["B10"] = trade_row(d, "fade", "high")
    return res


# ------------------------------------------------------------------------------------------------ output
def f(x, nd=3, plus=True):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "n/a"
    return f"{x:+.{nd}f}" if plus else f"{x:.{nd}f}"


def pct(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{100 * x:.0f}%"


REG = [("B1", 14, "PRIMARY", "agree12 on ngr_z (+ g_s)", "NGR"), ("B2", 15, "secondary", "agree13 on ngr_z (+ g_s)", "NGR"),
       ("B3", 16, "secondary", "a12 on m12 x ngr_z (controls)", "NGR"), ("B5", 18, "secondary", "agree12 on alt1_z (+ g_s)", "ALT1"),
       ("B6", 19, "secondary", "agree12 on alt2_z (+ g_s)", "ALT2")]
TRD = [("B7", 20, "reference", "momentum, all days"), ("B8", 21, "secondary", "momentum, low NGR"),
       ("B9", 22, "secondary", "momentum, high NGR"), ("B10", 23, "secondary", "fade, high NGR")]


def md_block(res: dict, label: str) -> list[str]:
    L = []
    L.append(f"Sessions: **{res['n_sessions']}** ({res['first']}..{res['last']}); regimes low / mid / high = "
             f"{res['regime_counts'].get('low', 0)} / {res['regime_counts'].get('mid', 0)} / {res['regime_counts'].get('high', 0)}; "
             f"sessions with m12 exactly zero: {res['zero_m12']}, a12 exactly zero: {res['zero_a12']}.")
    L.append("")
    L.append(f"### Regression rows — {label} (measurement; coefficient on the gamma term; Newey-West lag 5)")
    L.append("")
    L.append("Units: B1, B2, B5, B6 = change in the agreement rate (1.00 = 100 points) per 1 sd of the signal; "
             "B3 = change in the slope of a12 on m12 per 1 sd of NGR.")
    L.append("")
    L.append("| # | id | kind | what | n | base rate | coefficient | day-clustered t (NW) | p | bootstrap 95% CI | w/o best day | best-day share | w/o top 2 days |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for k, num, kind, what, _ in REG:
        r = res[k]
        br = pct(r.get("base_rate")) if "base_rate" in r else "-"
        L.append(f"| {num} | {k} | {kind} | {what} | {r['n']} | {br} | {f(r['coef'], 4)} | {f(r['t'], 2)} | {f(r['p'], 3, False)} | "
                 f"{f(r['ci'][0], 4)} .. {f(r['ci'][1], 4)} | {f(r['wo_best'], 4)} | {pct(r['best_share'])} | {f(r['wo_top2'], 4)} |")
    L.append("")
    b = res["B4"]
    L.append(f"### B4 (# 17, reference, no control) — {label} (measurement)")
    L.append("")
    L.append(f"Base rate of agree12: **{pct(b['base_rate'])}** of {b['n']} sessions. Low minus high tercile: "
             f"**{f(100 * b['diff_low_minus_high'], 1)} points**, two-proportion z {f(b['z'], 2)}, p {f(b['p'], 3, False)}, "
             f"bootstrap 95% CI {f(100 * b['ci'][0], 1)} .. {f(100 * b['ci'][1], 1)} points.")
    L.append("")
    L.append("Descriptive table (not a configuration): sign(m12) x a12 in bp, one row per session.")
    L.append("")
    L.append("| NGR tercile | n | agreement rate | avg bp | w/o best day | best-day share | day-clustered t | w/o top 2 days | bootstrap 95% CI |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for reg in ("low", "mid", "high"):
        t = b["terciles"][reg]
        s = t["prod_bp"]
        L.append(f"| {reg} | {t['n']} | {pct(t['agree_rate'])} | {f(s['avg'], 2)} | {f(s['wo_best'], 2)} | {pct(s['best_share'])} | "
                 f"{f(s['day_t'], 2)} | {f(s['wo_top2'], 2)} | {f(s['ci'][0], 2)} .. {f(s['ci'][1], 2)} |")
    s = b["prod_all_bp"]
    L.append(f"| all | {s['n']} | {pct(b['base_rate'])} | {f(s['avg'], 2)} | {f(s['wo_best'], 2)} | {pct(s['best_share'])} | "
             f"{f(s['day_t'], 2)} | {f(s['wo_top2'], 2)} | {f(s['ci'][0], 2)} .. {f(s['ci'][1], 2)} |")
    L.append("")
    L.append(f"### Trade rows — {label} (2-year backtest; engine: this run's bar script `code/analyst_B.py`; LR8 costs in)")
    L.append("")
    L.append("Decision 12:00 on sign(m12); entry open of the 12:00 bar; exit open of the 15:55 bar; stop 1R = one-sigma move "
             "over 235 minutes; one trade per session. The six figures are on after-cost R.")
    L.append("")
    L.append("| # | id | kind | what | n | avg R after LR8 | w/o best day | best-day share | day-clustered t | w/o top 2 days | bootstrap 95% CI | win rate | bp before costs | cost bp | stopped | total R |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for k, num, kind, what in TRD:
        r = res[k]
        L.append(f"| {num} | {k} | {kind} | {what} | {r['n']} | {f(r['avg'])} | {f(r['wo_best'])} | {pct(r['best_share'])} | {f(r['day_t'], 2)} | "
                 f"{f(r['wo_top2'])} | {f(r['ci'][0])} .. {f(r['ci'][1])} | {pct(r['win_rate'])} | {f(r['bp_before'], 2)} | "
                 f"{f(r['cost_bp'], 2, False)} | {pct(r['stop_rate'])} | {f(r['total'], 1)} |")
    L.append("")
    L.append("Registered test statistic of the regime trades (regime days minus the same-direction trade on all other valid days, Welch t):")
    L.append("")
    L.append("| id | regime avg R | other days n | other days avg R | difference | Welch t | p | bootstrap 95% CI of the difference |")
    L.append("|---|---|---|---|---|---|---|---|")
    for k in ("B8", "B9", "B10"):
        r = res[k]
        L.append(f"| {k} | {f(r['avg'])} | {r['other_n']} | {f(r['other_avg'])} | {f(r['diff'])} | {f(r['welch_t'], 2)} | "
                 f"{f(r['welch_p'], 3, False)} | {f(r['diff_ci'][0])} .. {f(r['diff_ci'][1])} |")
    L.append(f"| B7 (reference: mean vs 0) | {f(res['B7']['avg'])} | - | - | - | {f(res['B7']['day_t'], 2)} | {f(res['B7']['p'], 3, False)} | - |")
    L.append("")
    L.append(f"Median stop distance {f(res['B7']['stop_bp_median'], 1, False)} bp; avg R before costs of B7 {f(res['B7']['r_before'])}.")
    L.append("")
    return L


def side_by_side(dev: dict, ho: dict) -> list[str]:
    L = ["### Regressions, DEV vs HOLDOUT (measurement)", "",
         "| # | id | block | n | coefficient | day-clustered t (NW) | p | bootstrap 95% CI | w/o best day | best-day share | w/o top 2 days |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, num, kind, what, _ in REG:
        for lab, res in (("DEV", dev), ("HOLDOUT", ho)):
            r = res[k]
            L.append(f"| {num} | {k} | {lab} | {r['n']} | {f(r['coef'], 4)} | {f(r['t'], 2)} | {f(r['p'], 3, False)} | "
                     f"{f(r['ci'][0], 4)} .. {f(r['ci'][1], 4)} | {f(r['wo_best'], 4)} | {pct(r['best_share'])} | {f(r['wo_top2'], 4)} |")
    L += ["", "### B4 agreement rates, DEV vs HOLDOUT (measurement, reference, no control)", "",
          "| block | base rate | low | mid | high | low − high (points) | z | p | bootstrap 95% CI (points) |", "|---|---|---|---|---|---|---|---|---|"]
    for lab, res in (("DEV", dev), ("HOLDOUT", ho)):
        b = res["B4"]
        t = b["terciles"]
        L.append(f"| {lab} | {pct(b['base_rate'])} (n {b['n']}) | {pct(t['low']['agree_rate'])} (n {t['low']['n']}) | {pct(t['mid']['agree_rate'])} (n {t['mid']['n']}) | "
                 f"{pct(t['high']['agree_rate'])} (n {t['high']['n']}) | {f(100 * b['diff_low_minus_high'], 1)} | {f(b['z'], 2)} | {f(b['p'], 3, False)} | "
                 f"{f(100 * b['ci'][0], 1)} .. {f(100 * b['ci'][1], 1)} |")
    L += ["", "### sign(m12) x a12 in bp by NGR tercile, DEV vs HOLDOUT (measurement, descriptive)", "",
          "| tercile | block | n | avg bp | w/o best day | best-day share | day-clustered t | w/o top 2 days | bootstrap 95% CI |", "|---|---|---|---|---|---|---|---|---|"]
    for reg in ("low", "mid", "high", "all"):
        for lab, res in (("DEV", dev), ("HOLDOUT", ho)):
            s = res["B4"]["prod_all_bp"] if reg == "all" else res["B4"]["terciles"][reg]["prod_bp"]
            L.append(f"| {reg} | {lab} | {s['n']} | {f(s['avg'], 2)} | {f(s['wo_best'], 2)} | {pct(s['best_share'])} | {f(s['day_t'], 2)} | "
                     f"{f(s['wo_top2'], 2)} | {f(s['ci'][0], 2)} .. {f(s['ci'][1], 2)} |")
    L += ["", "### Trades, DEV vs HOLDOUT (2-year backtest, engine: this run's bar script, LR8 costs in; R after costs)", "",
          "| # | id | block | n | avg R | w/o best day | best-day share | day-clustered t | w/o top 2 days | bootstrap 95% CI | win rate | bp before costs | total R | regime − other days | Welch t | p |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, num, kind, what in TRD:
        for lab, res in (("DEV", dev), ("HOLDOUT", ho)):
            r = res[k]
            wt = (f(r["diff"]), f(r["welch_t"], 2), f(r["welch_p"], 3, False)) if "welch_t" in r else ("-", f(r["day_t"], 2) + " (vs 0)", f(r["p"], 3, False))
            L.append(f"| {num} | {k} | {lab} | {r['n']} | {f(r['avg'])} | {f(r['wo_best'])} | {pct(r['best_share'])} | {f(r['day_t'], 2)} | {f(r['wo_top2'])} | "
                     f"{f(r['ci'][0])} .. {f(r['ci'][1])} | {pct(r['win_rate'])} | {f(r['bp_before'], 2)} | {f(r['total'], 1)} | {wt[0]} | {wt[1]} | {wt[2]} |")
    L.append("")
    return L


def verdict(dev: dict, ho: dict) -> dict:
    d1, h1 = dev["B1"], ho["B1"]
    same = (d1["coef"] > 0) == (h1["coef"] > 0)
    des = "B8" if d1["coef"] < 0 else "B9"
    tr = ho[des]
    trade_ok = tr["avg"] > 0 and tr["wo_best"] > 0
    is_pass = h1["p"] < 0.05 / 3 and same and trade_ok
    prom_i = same and abs(h1["t"]) >= 1.96
    sec = {}
    for k in ("B2", "B3", "B5", "B6"):
        sec[k] = {"p": ho[k]["p"], "same_sign": (dev[k]["coef"] > 0) == (ho[k]["coef"] > 0), "own_ok": True}
    for k in ("B8", "B9", "B10"):
        sec[k] = {"p": ho[k]["welch_p"], "same_sign": (dev[k]["diff"] > 0) == (ho[k]["diff"] > 0),
                  "own_ok": ho[k]["avg"] > 0 and ho[k]["wo_best"] > 0}
    # Benjamini-Hochberg over the 18 gamma secondaries needs the other blocks' p-values. Bounds from this block alone:
    # rank k of 18 needs p <= 0.10 * k / 18; a B secondary can never survive with p > 0.10 and always survives with
    # p <= 0.10 / 18 (plus the sign / own-R conditions).
    for k, s in sec.items():
        ok = s["same_sign"] and s["own_ok"]
        s["bh_possible"] = bool(ok and s["p"] <= 0.10)
        s["bh_certain"] = bool(ok and s["p"] <= 0.10 / 18)
    any_possible = any(s["bh_possible"] for s in sec.values())
    any_certain = any(s["bh_certain"] for s in sec.values())
    if is_pass:
        v = "PASS"
    elif prom_i or any_certain:
        v = "PROMISING"
    elif any_possible:
        v = "FAIL unless the 18-test Benjamini-Hochberg family (all blocks) keeps a Block B secondary: see 'secondaries'"
    else:
        v = "FAIL"
    return {"verdict": v, "primary_same_sign": bool(same), "designated_trade": des, "designated_trade_ok": bool(trade_ok),
            "primary_holdout_t": h1["t"], "primary_holdout_p": h1["p"], "promising_i": bool(prom_i), "secondaries": sec}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    model = lr8_model()
    RES.mkdir(exist_ok=True)
    if mode == "dev":
        sig, bars = load(["DEV"])
        assert len(sig) == 352, len(sig)
        d = outcomes(sig, bars, model)
        res = run_block(d)
        (RES / "B_dev.json").write_text(json.dumps(res, indent=1, default=float))
        des = "B8" if res["B1"]["coef"] < 0 else "B9"
        L = ["Educational only — not financial advice", "", "# KQ-05 Block B — DEV results (analyst B, run 2026-12-30-KQ)", "",
             "DEV block only (2024-03-01..2024-10-31 and 2025-03-03..2025-12-31). The HOLDOUT bars were dropped at load; no "
             "HOLDOUT outcome exists at the time this file is written. Configurations run: 10 (prereg # 14-23), no others.", "",
             "## Numbers first", "",
             f"- B1 PRIMARY (measurement): base rate of agree12 **{pct(res['B1']['base_rate'])}**; coefficient on ngr_z "
             f"**{f(100 * res['B1']['coef'], 1)} points per 1 sd**, Newey-West t **{f(res['B1']['t'], 2)}**, p {f(res['B1']['p'], 3, False)}.",
             f"- Sign of the DEV b: {'negative' if res['B1']['coef'] < 0 else 'positive'} -> designated trade for the PASS bar = **{des}** (frozen).",
             f"- B7 base-rate trade (2-year backtest, LR8 in): n {res['B7']['n']}, avg **{f(res['B7']['avg'])}R**, day t {f(res['B7']['day_t'], 2)}.",
             ""]
        L += md_block(res, "DEV")
        L += ["## Notes", "",
              "- 'w/o best day' for a regression row = the coefficient after dropping the one session whose removal moves it most toward zero; "
              "'w/o top 2 days' drops a second session chosen the same way from the remaining sample (greedy, one after the other).",
              "- Newey-West rows are in date order; sessions dropped for a zero return and the gap over the locked block are treated as adjacent.",
              "- Costs: `mcf.costs.lot_costs` with `costs.live_model` of /home/user/MCF/config/default.yaml, the exact call of prereg section 5.",
              "- Nothing here proposes a live switch or gate (rule 26)."]
        (RES / "B_dev.md").write_text("\n".join(L) + "\n")
        print("\n".join(L))
    elif mode == "holdout":
        marker = RES / "B_holdout.json"
        if marker.exists():
            sys.exit("HOLDOUT already scored once (results/B_holdout.json exists). Refusing to run again.")
        if not (RES / "B_dev.json").exists() or not (RES / "B_dev.md").exists():
            sys.exit("DEV results must be written first.")
        dev_saved = json.loads((RES / "B_dev.json").read_text())
        sig, bars = load(["DEV", "HOLDOUT"])
        d = outcomes(sig, bars, model)
        dev = run_block(d[d["block"] == "DEV"].reset_index(drop=True))
        assert abs(dev["B1"]["coef"] - dev_saved["B1"]["coef"]) < 1e-12 and abs(dev["B8"]["avg"] - dev_saved["B8"]["avg"]) < 1e-12
        hd = d[d["block"] == "HOLDOUT"].reset_index(drop=True)
        assert len(hd) == 247, len(hd)
        ho = run_block(hd)
        v = verdict(dev, ho)
        marker.write_text(json.dumps({"holdout": ho, "verdict": v}, indent=1, default=float))
        L = ["Educational only — not financial advice", "", "# KQ-05 Block B — HOLDOUT results (analyst B, run 2026-12-30-KQ)", "",
             "HOLDOUT = 2026-01-02..2026-12-29, 247 valid sessions, scored ONCE in a single script run after `results/B_dev.md` was written. "
             "Cut points, scaling and the designated trade are frozen from DEV. Configurations: the same 10 (prereg # 14-23).", "",
             "## Numbers first", "",
             f"- B1 PRIMARY (measurement): base rate {pct(ho['B1']['base_rate'])}; coefficient **{f(100 * ho['B1']['coef'], 1)} points per 1 sd of NGR**, "
             f"Newey-West t **{f(ho['B1']['t'], 2)}**, p {f(ho['B1']['p'], 3, False)} (bar: p < 0.0167). DEV was {f(100 * dev['B1']['coef'], 1)} points, t {f(dev['B1']['t'], 2)}; "
             f"same sign: {'yes' if v['primary_same_sign'] else 'no'}.",
             f"- Designated trade {v['designated_trade']} (2-year backtest, LR8 in): n {ho[v['designated_trade']]['n']}, avg {f(ho[v['designated_trade']]['avg'])}R, "
             f"w/o best day {f(ho[v['designated_trade']]['wo_best'])}R.",
             f"- Block B verdict by the prereg bars: **{v['verdict']}**.", ""]
        L += md_block(ho, "HOLDOUT")
        L += ["## Secondaries for the Benjamini-Hochberg family (18 tests over all blocks, q = 0.10)", "",
              "| id | HOLDOUT p | same sign as DEV | own avg R and w/o best day > 0 (trades) | can survive (p <= 0.10) | survives whatever the other blocks show (p <= 0.0056) |",
              "|---|---|---|---|---|---|"]
        for k, s in v["secondaries"].items():
            L.append(f"| {k} | {f(s['p'], 4, False)} | {'yes' if s['same_sign'] else 'no'} | {('yes' if s['own_ok'] else 'no') if k in ('B8', 'B9', 'B10') else '-'} | "
                     f"{'yes' if s['bh_possible'] else 'no'} | {'yes' if s['bh_certain'] else 'no'} |")
        L.append("")
        (RES / "B_holdout.md").write_text("\n".join(L) + "\n")
        (RES / "B_tables.md").write_text("\n".join(["Educational only — not financial advice", "",
                                                    "# KQ-05 Block B — DEV vs HOLDOUT side by side (generated by code/analyst_B.py)", ""]
                                                   + side_by_side(dev, ho)) + "\n")
        print("\n".join(L))
        print("\n".join(side_by_side(dev, ho)))
        print(json.dumps(v, indent=1, default=float))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
