"""KQ-05 analyst A — Block A of PREREG.md (Baltussen replication, last half hour, gamma interaction, LR8 trades).

Educational only — not financial advice.

Usage (PYTHONPATH=/home/user/MCF so mcf.costs is importable, read-only):
    python code/analyst_A.py dev        # DEV block only; writes results/A_dev.json + results/A_dev.md
    python code/analyst_A.py holdout    # HOLDOUT, ONCE (refuses to run twice); needs A_dev.json first
    python code/analyst_A.py report     # side-by-side tables from the two json files (no data read)

Nothing here is a free choice: signal, cuts, price points, costs, stop, statistics are those of PREREG.md sections
4-7. The script never reads a bar outside the sessions of the block it scores, and never a locked-block date.
Deterministic: every bootstrap uses seed 20261230.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

RUN = Path(__file__).resolve().parents[1]
MCF = Path("/home/user/MCF")
SEED = 20261230
NBOOT = 10_000
NW_LAG = 5
H_MIN = 29
LOCK_LO, LOCK_HI = "2024-11-01", "2025-02-28"
SRC_T = "2-year backtest (engine: this run's 1-minute bar script, LR8 costs)"
SRC_M = "measurement"


# ------------------------------------------------------------------------------------------------------- statistics
def norm_p(t: float) -> float:
    return float(math.erfc(abs(t) / math.sqrt(2.0))) if np.isfinite(t) else float("nan")


def ols_nw(X: np.ndarray, y: np.ndarray, lag: int = NW_LAG):
    """OLS coefficients and Newey-West (Bartlett, lag 5) standard errors; rows are sessions in date order."""
    n, k = X.shape
    xtx_inv = np.linalg.inv(X.T @ X)
    b = xtx_inv @ X.T @ y
    e = y - X @ b
    xe = X * e[:, None]
    s = xe.T @ xe
    for l in range(1, min(lag, n - 1) + 1):
        w = 1.0 - l / (lag + 1.0)
        g = xe[l:].T @ xe[:-l]
        s += w * (g + g.T)
    v = xtx_inv @ s @ xtx_inv
    se = np.sqrt(np.diag(v))
    r2 = 1.0 - float(e @ e) / float(((y - y.mean()) ** 2).sum())
    return b, se, r2


def boot_coef(X: np.ndarray, y: np.ndarray, j: int) -> tuple[float, float]:
    """Session bootstrap (10,000 resamples with replacement, percentile) of coefficient j."""
    rng = np.random.default_rng(SEED)
    n = len(y)
    out = np.empty(NBOOT)
    for a in range(0, NBOOT, 1000):
        idx = rng.integers(0, n, size=(1000, n))
        xb, yb = X[idx], y[idx]
        xtx = np.einsum("bni,bnj->bij", xb, xb)
        xty = np.einsum("bni,bn->bi", xb, yb)
        try:
            out[a:a + 1000] = np.linalg.solve(xtx, xty[..., None])[:, j, 0]
        except np.linalg.LinAlgError:
            for q in range(1000):
                out[a + q] = np.linalg.lstsq(xb[q], yb[q], rcond=None)[0][j]
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


def boot_mean(x: np.ndarray) -> tuple[float, float]:
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(x), size=(NBOOT, len(x)))
    m = x[idx].mean(axis=1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def boot_diff(r: np.ndarray, in_regime: np.ndarray) -> tuple[float, float]:
    """Session bootstrap of mean(R | regime) - mean(R | other valid days); sessions resampled together."""
    rng = np.random.default_rng(SEED)
    n = len(r)
    out = np.empty(NBOOT)
    for a in range(0, NBOOT, 1000):
        idx = rng.integers(0, n, size=(1000, n))
        rb, mb = r[idx], in_regime[idx]
        n1 = mb.sum(axis=1)
        n0 = n - n1
        with np.errstate(invalid="ignore", divide="ignore"):
            out[a:a + 1000] = (rb * mb).sum(axis=1) / n1 - (rb * (~mb)).sum(axis=1) / n0
    return float(np.nanpercentile(out, 2.5)), float(np.nanpercentile(out, 97.5))


def six(x: np.ndarray) -> dict:
    """n, avg, avg w/o best day, best-day share, day-clustered t, avg w/o top 2 days (one row per session)."""
    x = np.asarray(x, float)
    n = len(x)
    tot = float(x.sum())
    srt = np.sort(x)
    sd = float(x.std(ddof=1)) if n > 1 else float("nan")
    return {
        "n": int(n),
        "avg": float(x.mean()),
        "avg_wo_best": float(srt[:-1].mean()) if n > 1 else float("nan"),
        "best_share": float(srt[-1] / tot) if tot > 0 else None,
        "day_t": float(x.mean() / (sd / math.sqrt(n))) if n > 1 and sd > 0 else float("nan"),
        "avg_wo_top2": float(srt[:-2].mean()) if n > 2 else float("nan"),
        "total": tot,
    }


def reg_row(cfg: str, label: str, X: np.ndarray, y: np.ndarray, j: int, names: list[str], sessions: list[str]) -> dict:
    """A regression row with the prereg's fixed meanings for the six figures (section 6)."""
    b, se, r2 = ols_nw(X, y)
    coef, t = float(b[j]), float(b[j] / se[j])
    lo, hi = boot_coef(X, y, j)
    # leave-out: the session whose removal moves the coefficient most toward zero, then the next one (greedy)
    keep = np.ones(len(y), bool)
    dropped, coefs = [], []
    sgn = 1.0 if coef >= 0 else -1.0
    for _ in range(2):
        best_i, best_v = None, None
        for i in np.flatnonzero(keep):
            keep[i] = False
            bi = np.linalg.lstsq(X[keep], y[keep], rcond=None)[0][j]
            keep[i] = True
            if best_v is None or sgn * bi < sgn * best_v:
                best_i, best_v = i, float(bi)
        keep[best_i] = False
        dropped.append(sessions[best_i])
        coefs.append(best_v)
    return {
        "config": cfg, "label": label, "kind": "regression", "source": SRC_M, "n": int(len(y)),
        "coef": coef, "se": float(se[j]), "t": t, "p": norm_p(t), "ci_lo": lo, "ci_hi": hi, "r2": r2,
        "coef_wo_best": coefs[0], "coef_wo_top2": coefs[1],
        "best_share": (1.0 - coefs[0] / coef) if coef != 0 else None,
        "dropped_sessions": dropped,
        "all_coefs": {nm: [float(bb), float(bb / ss)] for nm, bb, ss in zip(names, b, se)},
    }


# ----------------------------------------------------------------------------------------------------------- data
def load(block: str) -> pd.DataFrame:
    sig = pd.read_csv(RUN / "data" / "signal.csv", dtype={"session": str})
    sig = sig[(sig["valid"] == 1) & (sig["block"] == block)].copy()          # filter BEFORE any outcome
    assert not sig["session"].between(LOCK_LO, LOCK_HI).any()
    assert (sig["is_half_day"] == 0).all()
    want = set(sig["session"])
    bars = pd.read_csv(RUN / "data" / "spy_1min.csv.gz", dtype={"session": str, "minute": str})
    assert not bars["session"].between(LOCK_LO, LOCK_HI).any(), "locked block in bar file"
    bars = bars[bars["session"].isin(want)]                                    # only this block's valid sessions
    by = {s: g.set_index("minute") for s, g in bars.groupby("session")}
    model = yaml.safe_load((MCF / "config" / "default.yaml").read_text())["costs"]["live_model"]
    from mcf.costs import lot_costs

    rows = []
    for r in sig.itertuples(index=False):
        g = by[r.session]
        p1530, pcl, o0950 = float(g.at["15:29", "c"]), float(g.at["15:59", "c"]), float(g.at["09:50", "o"])
        sigma = float(r.sigma_used)
        d = {
            "session": r.session,
            "rod_pc": 1e4 * math.log(p1530 / float(r.prior_close)),
            "rod_50": 1e4 * math.log(p1530 / o0950),
            "lh": 1e4 * math.log(pcl / p1530),
            "g_s": math.log(float(r.px_0950) / float(r.prior_close)) / (sigma / math.sqrt(252.0)),
        }
        # trade: decision 15:30 on sign(ROD_pc); entry open 15:30; exit open 15:59; stop 1R live from the entry bar
        entry, exit_t = float(g.at["15:30", "o"]), float(g.at["15:59", "o"])
        dist = entry * sigma / math.sqrt(252.0) * math.sqrt(H_MIN / 390.0)
        win = g.loc["15:30":"15:58"]
        assert len(win) == 29
        sgn = int(np.sign(d["rod_pc"]))
        for name, side in (("mom", sgn), ("fade", -sgn)):
            if side == 0:
                d[f"{name}_r"], d[f"{name}_bp"], d[f"{name}_stop"] = np.nan, np.nan, np.nan
                continue
            stop_px = entry - side * dist
            px, why = exit_t, "timestop"
            for o, h, l in zip(win["o"].to_numpy(), win["h"].to_numpy(), win["l"].to_numpy()):
                if (side > 0 and l <= stop_px) or (side < 0 and h >= stop_px):
                    beyond = (side > 0 and o < stop_px) or (side < 0 and o > stop_px)
                    px, why = (float(o) if beyond else stop_px), "stop"
                    break
            cost = lot_costs(side, entry, 100, [(100, px, why)], None, r.session, model)["total"] / 100.0
            d[f"{name}_r"] = (side * (px - entry) - cost) / dist
            d[f"{name}_bp"] = 1e4 * side * (px - entry) / entry
            d[f"{name}_stop"] = float(why == "stop")
            d[f"{name}_cost_bp"] = 1e4 * cost / entry
        rows.append(d)
    out = sig.merge(pd.DataFrame(rows), on="session").sort_values("session").reset_index(drop=True)
    return out


# ------------------------------------------------------------------------------------------------------- the block
def trade_row(cfg: str, label: str, df: pd.DataFrame, kind: str, regime: str | None) -> dict:
    d = df[df[f"{kind}_r"].notna()]
    r_all = d[f"{kind}_r"].to_numpy()
    mask = np.ones(len(d), bool) if regime is None else (d["ngr_regime"] == regime).to_numpy()
    r = r_all[mask]
    row = {"config": cfg, "label": label, "kind": "trade", "source": SRC_T, **six(r)}
    lo, hi = boot_mean(r)
    row.update({
        "ci_lo": lo, "ci_hi": hi,
        "win_rate": float((r > 0).mean()),
        "bp_before_cost": float(d.loc[mask, f"{kind}_bp"].mean()),
        "cost_bp": float(d.loc[mask, f"{kind}_cost_bp"].mean()),
        "stop_rate": float(d.loc[mask, f"{kind}_stop"].mean()),
        "best_session": str(d.loc[mask, "session"].iloc[int(np.argmax(r))]),
    })
    if regime is None:                       # reference row: its own day t against zero
        row["test"] = "day-clustered t of the mean after-cost R vs 0"
        row["t"], row["p"] = row["day_t"], norm_p(row["day_t"])
    else:                                    # Welch t: regime days minus the same trade on all other valid days
        o = r_all[~mask]
        diff = float(r.mean() - o.mean())
        se = math.sqrt(r.var(ddof=1) / len(r) + o.var(ddof=1) / len(o))
        dlo, dhi = boot_diff(r_all, mask)
        row.update({"test": "Welch t: regime days minus same trade on other valid days", "other_n": int(len(o)),
                    "other_avg": float(o.mean()), "diff": diff, "t": diff / se, "p": norm_p(diff / se),
                    "diff_ci_lo": dlo, "diff_ci_hi": dhi})
    return row


def run_block(df: pd.DataFrame, block: str) -> dict:
    ses = df["session"].tolist()
    one = np.ones(len(df))
    lh = df["lh"].to_numpy()
    g = df["g_s"].to_numpy()
    rows, desc = [], []

    def inter(cfg, label, rod_col, z_col, control=True, sub=None):
        d = df if sub is None else df[sub]
        rod, z, gg = d[rod_col].to_numpy(), d[z_col].to_numpy(), d["g_s"].to_numpy()
        cols = [np.ones(len(d)), rod, z, rod * z] + ([gg, rod * gg] if control else [])
        names = ["const", rod_col, z_col, f"{rod_col}x{z_col}"] + (["g_s", f"{rod_col}xg_s"] if control else [])
        return reg_row(cfg, label, np.column_stack(cols), d["lh"].to_numpy(), 3, names, d["session"].tolist())

    rows.append(inter("A1", "PRIMARY: LH on ROD_pc x ngr_z, morning-move controls", "rod_pc", "ngr_z"))
    rows.append(inter("A2", "secondary: same with ROD_50", "rod_50", "ngr_z"))
    rows.append(inter("A3", "reference: A1 without the two g_s terms", "rod_pc", "ngr_z", control=False))
    for cfg, col in (("A4", "rod_pc"), ("A5", "rod_50")):
        rows.append(reg_row(cfg, f"reference: plain slope of LH on {col}, no gamma",
                            np.column_stack([one, df[col].to_numpy()]), lh, 1, ["const", col], ses))
    rows.append(inter("A6", "secondary: A1 form with ALT1 (prior-close NGR)", "rod_pc", "alt1_z"))
    rows.append(inter("A7", "secondary: A1 form with ALT2 (OI imbalance)", "rod_pc", "alt2_z"))
    if block == "DEV":
        same = (df["oi_date_convention"] == "same day (D)").to_numpy()
        rows.append(inter("A8a", "reference, DEV only: A1 on 'same day' stamp sessions", "rod_pc", "ngr_z", sub=same))
        rows.append(inter("A8b", "reference, DEV only: A1 on 'D-1' stamp sessions", "rod_pc", "ngr_z", sub=~same))
    rows.append(trade_row("A9", "reference trade: momentum 15:30 -> 15:59, all valid days", df, "mom", None))
    rows.append(trade_row("A10", "secondary trade: momentum, low NGR", df, "mom", "low"))
    rows.append(trade_row("A11", "secondary trade: momentum, high NGR", df, "mom", "high"))
    rows.append(trade_row("A12", "secondary trade: fade, high NGR", df, "fade", "high"))

    # descriptive tables (not configurations): sign(ROD) x LH in bp by tercile of the regression's own signal
    for tag, rod_col, reg_col in (("A1/A3 sign(ROD_pc) x LH by NGR tercile", "rod_pc", "ngr_regime"),
                                  ("A2 sign(ROD_50) x LH by NGR tercile", "rod_50", "ngr_regime"),
                                  ("A6 sign(ROD_pc) x LH by ALT1 tercile", "rod_pc", "alt1_regime"),
                                  ("A7 sign(ROD_pc) x LH by ALT2 tercile", "rod_pc", "alt2_regime")):
        prod = np.sign(df[rod_col].to_numpy()) * lh
        for reg in ("low", "mid", "high", "all"):
            m = np.ones(len(df), bool) if reg == "all" else (df[reg_col] == reg).to_numpy()
            s = six(prod[m])
            s["ci_lo"], s["ci_hi"] = boot_mean(prod[m])
            desc.append({"table": tag, "regime": reg, "source": SRC_M, **s})

    extras = {
        "n_sessions": int(len(df)), "first": ses[0], "last": ses[-1],
        "regime_counts": df["ngr_regime"].value_counts().to_dict(),
        "zero_signal_days": int((np.sign(df["rod_pc"]) == 0).sum()),
        "lh_bp": {"mean": float(lh.mean()), "sd": float(lh.std(ddof=1))},
        "rod_pc_bp_sd": float(df["rod_pc"].std(ddof=1)), "rod_50_bp_sd": float(df["rod_50"].std(ddof=1)),
        "corr_rodpc_ngrz_spearman": float(df[["rod_pc", "ngr_z"]].corr(method="spearman").iloc[0, 1]),
        "corr_gs_ngrz_spearman": float(df[["g_s", "ngr_z"]].corr(method="spearman").iloc[0, 1]),
        "stop_dist_bp_median": float((1e4 * df["sigma_used"] / math.sqrt(252.0) * math.sqrt(H_MIN / 390.0)).median()),
    }
    return {"block": block, "rows": rows, "descriptive": desc, "extras": extras,
            "seed": SEED, "n_boot": NBOOT, "nw_lag": NW_LAG}


# ---------------------------------------------------------------------------------------------------------- output
def f(x, nd=3, plus=True):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "n/a"
    return f"{x:+.{nd}f}" if plus else f"{x:.{nd}f}"


def pct(x):
    return "n/a" if x is None or not np.isfinite(x) else f"{100 * x:.0f}%"


def reg_table(rows) -> str:
    out = ["| # | test | n | coefficient | NW t (lag 5) | p | bootstrap 95% CI | coef w/o best day | best-day share | coef w/o top 2 days | R-sq |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["kind"] != "regression":
            continue
        out.append(f"| {r['config']} | {r['label']} | {r['n']} | {f(r['coef'], 4)} | {f(r['t'], 2)} | {r['p']:.3f} | "
                   f"{f(r['ci_lo'], 4)} .. {f(r['ci_hi'], 4)} | {f(r['coef_wo_best'], 4)} | {pct(r['best_share'])} | "
                   f"{f(r['coef_wo_top2'], 4)} | {100 * r['r2']:.1f}% |")
    return "\n".join(out)


def trade_table(rows) -> str:
    out = ["| # | trade | n | avg R after LR8 | bootstrap 95% CI | avg R w/o best day | best-day share | day t | avg R w/o top 2 days | win rate | bp before cost | LR8 cost bp | stopped | test t (p) |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["kind"] != "trade":
            continue
        test = f"{f(r['t'], 2)} ({r['p']:.3f})" + (f"; diff {f(r['diff'])}R vs {r['other_n']} other days at {f(r['other_avg'])}R"
                                                  if "diff" in r else " (own day t)")
        out.append(f"| {r['config']} | {r['label']} | {r['n']} | {f(r['avg'])} | {f(r['ci_lo'])} .. {f(r['ci_hi'])} | "
                   f"{f(r['avg_wo_best'])} | {pct(r['best_share'])} | {f(r['day_t'], 2)} | {f(r['avg_wo_top2'])} | "
                   f"{pct(r['win_rate'])} | {f(r['bp_before_cost'], 2)} | {r['cost_bp']:.2f} | {pct(r['stop_rate'])} | {test} |")
    return "\n".join(out)


def desc_table(desc) -> str:
    out = ["| table | tercile | n | avg bp | bootstrap 95% CI | avg w/o best day | best-day share | day t | avg w/o top 2 days |",
           "|---|---|---|---|---|---|---|---|---|"]
    for d in desc:
        out.append(f"| {d['table']} | {d['regime']} | {d['n']} | {f(d['avg'], 2)} | {f(d['ci_lo'], 2)} .. {f(d['ci_hi'], 2)} | "
                   f"{f(d['avg_wo_best'], 2)} | {pct(d['best_share'])} | {f(d['day_t'], 2)} | {f(d['avg_wo_top2'], 2)} |")
    return "\n".join(out)


def write_md(res: dict, path: Path, title: str, note: str) -> None:
    e = res["extras"]
    a1 = next(r for r in res["rows"] if r["config"] == "A1")
    lines = [
        "Educational only — not financial advice", "",
        f"# {title}", "",
        note, "",
        "## Numbers first", "",
        f"- Sessions: **{e['n_sessions']}** ({e['first']} .. {e['last']}); NGR regimes low / mid / high = "
        f"{e['regime_counts'].get('low', 0)} / {e['regime_counts'].get('mid', 0)} / {e['regime_counts'].get('high', 0)}.",
        f"- A1 (primary) interaction b3 = **{f(a1['coef'], 4)}**, Newey-West t **{f(a1['t'], 2)}**, p {a1['p']:.3f}, "
        f"bootstrap 95% CI {f(a1['ci_lo'], 4)} .. {f(a1['ci_hi'], 4)} (measurement).",
        f"- Last half hour (LH): mean {f(e['lh_bp']['mean'], 2)} bp, sd {e['lh_bp']['sd']:.1f} bp; ROD_pc sd "
        f"{e['rod_pc_bp_sd']:.0f} bp; ROD_50 sd {e['rod_50_bp_sd']:.0f} bp; median 1R (stop distance) "
        f"{e['stop_dist_bp_median']:.1f} bp; days with a zero signal return (no trade): {e['zero_signal_days']}.",
        f"- Rank correlation of ngr_z with ROD_pc {f(e['corr_rodpc_ngrz_spearman'], 2)}, with the morning move g_s "
        f"{f(e['corr_gs_ngrz_spearman'], 2)} (measurement).",
        "", "## Regressions (source: measurement; outcome LH in bp; coefficient shown = the tested one)", "",
        "Tested coefficient: A1, A2, A3, A6, A7, A8 = the ROD x signal interaction (bp of LH per bp of ROD per 1 sd of "
        "the signal); A4, A5 = the plain slope of LH on ROD. 'w/o best day' / 'w/o top 2 days' = coefficient after "
        "dropping the one / two sessions whose removal moves it most toward zero (second one chosen after the first is "
        "out); best-day share = 1 − (coefficient w/o best day / coefficient).", "",
        reg_table(res["rows"]), "",
        "All coefficients of each regression (coefficient [NW t]):", "",
    ]
    for r in res["rows"]:
        if r["kind"] == "regression":
            lines.append(f"- {r['config']}: " + "; ".join(f"{k} {v[0]:+.4f} [{v[1]:+.2f}]" for k, v in r["all_coefs"].items())
                         + f". Sessions dropped for the leave-out columns: {', '.join(r['dropped_sessions'])}.")
    lines += [
        "", f"## Trades (source: {SRC_T})", "",
        "Decision 15:30 on sign(ROD_pc), entry = open of the 15:30 bar, exit = open of the 15:59 bar, stop 1R live "
        "from the entry bar (bars 15:30..15:58), 1R = entry x sigma_used / sqrt(252) x sqrt(29/390). The six figures "
        "are on after-cost R, one row per session. Test: A9 = its own day t; A10-A12 = Welch t of the regime days "
        "minus the same-direction trade on all other valid days.", "",
        trade_table(res["rows"]), "",
        "## Descriptive tables (measurement; not configurations): sign(ROD) x LH in bp, by signal tercile", "",
        desc_table(res["descriptive"]), "",
        f"Bootstrap: {res['n_boot']:,} session resamples, seed {res['seed']}, percentile. Newey-West lag {res['nw_lag']}; "
        "p-values from the normal distribution.", "",
    ]
    path.write_text("\n".join(lines))


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    res_dir = RUN / "results"
    dev_json, hold_json = res_dir / "A_dev.json", res_dir / "A_holdout.json"
    if mode == "dev":
        res = run_block(load("DEV"), "DEV")
        dev_json.write_text(json.dumps(res, indent=1))
        write_md(res, res_dir / "A_dev.md", "KQ-05 Block A — DEV results (analyst A)",
                 "DEV block only (2024-03-01..2024-10-31 and 2025-03-03..2025-12-31, valid sessions). 13 Block A "
                 "configurations run (A1-A7, A8a, A8b, A9-A12), exactly as registered in PREREG.md. The HOLDOUT had "
                 "not been scored when this file was written.")
    elif mode == "holdout":
        if not dev_json.exists():
            sys.exit("DEV results must exist before the HOLDOUT is scored")
        if hold_json.exists():
            sys.exit("HOLDOUT already scored once: refusing to run again")
        res = run_block(load("HOLDOUT"), "HOLDOUT")
        hold_json.write_text(json.dumps(res, indent=1))
        write_md(res, res_dir / "A_holdout.md", "KQ-05 Block A — HOLDOUT results (analyst A), scored once",
                 "HOLDOUT block (2026-01-02..2026-12-29, valid sessions), scored ONCE in a single script run after "
                 "results/A_dev.md was written. Cut points and z-scaling frozen from the DEV signal (PREREG.md section "
                 "4). 11 configurations (A1-A7, A9-A12); A8a / A8b are DEV-only by registration.")
    elif mode == "report":
        dev, hold = json.loads(dev_json.read_text()), json.loads(hold_json.read_text())
        hr = {r["config"]: r for r in hold["rows"]}
        out = ["| # | block | n | estimate | t | p | bootstrap 95% CI | w/o best day | best-day share | w/o top 2 days |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        for r in dev["rows"]:
            for blk, x in (("DEV", r), ("HOLDOUT", hr.get(r["config"]))):
                if x is None:
                    out.append(f"| {r['config']} | {blk} | not scored (DEV-only diagnostic) | | | | | | | |")
                elif x["kind"] == "regression":
                    out.append(f"| {x['config']} | {blk} | {x['n']} | {f(x['coef'], 4)} | {f(x['t'], 2)} | {x['p']:.3f} | "
                               f"{f(x['ci_lo'], 4)} .. {f(x['ci_hi'], 4)} | {f(x['coef_wo_best'], 4)} | "
                               f"{pct(x['best_share'])} | {f(x['coef_wo_top2'], 4)} |")
                else:
                    out.append(f"| {x['config']} | {blk} | {x['n']} | {f(x['avg'])}R | day t {f(x['day_t'], 2)}; test t "
                               f"{f(x['t'], 2)} | {x['p']:.3f} | {f(x['ci_lo'])} .. {f(x['ci_hi'])} | "
                               f"{f(x['avg_wo_best'])} | {pct(x['best_share'])} | {f(x['avg_wo_top2'])} |")
        (res_dir / "A_side_by_side.md").write_text(
            "Educational only — not financial advice\n\n# KQ-05 Block A — DEV vs HOLDOUT side by side\n\n"
            "Regression rows: measurement. Trade rows (A9-A12): 2-year backtest, after-cost R (LR8).\n\n"
            + "\n".join(out) + "\n")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
