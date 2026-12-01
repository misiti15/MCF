"""B8 net-market-risk cap: journal-only forward shadow (owner MCF Board 2026-12-01 "B8 = shadow"). Rule frozen
2026-12-01 - see RULE.md (sha256 in RULE.sha256).

    python research/forward/b8_netbeta/shadow.py --date YYYY-MM-DD [--date ...]  # after 16:15 ET; idempotent per date
    python research/forward/b8_netbeta/shadow.py --betas-latest                  # refresh betas/latest.json (runtime format)
    python research/forward/b8_netbeta/shadow.py --score                         # status; verdict once >= 20 sessions

squeeze_1125 R1-B8 exactly as it passed on the bench (research/squeeze_1125/PREREG.md, live.py): each open lot carries
b = side x beta x 0.01 x entry / |entry - stop| (R per +1% SPY); NB = sum over the account's open lots at an entry
decision; a new SHORT would be blocked while NB <= -8, a new LONG while NB >= +8. beta = the SHRUNK 60-session daily beta
(mcf.execution.safety.shrunk_beta: 0.67 b + 0.33, clipped [-3, 3], >= 20 obs else 1.0) from split-adjusted SIP daily
closes strictly before the session (betas/<date>.json, written by this script; point in time). The would-be book is
sequential: a lot the cap would block is not in the book afterwards (as the bench). Accounts: Testing H (was Primary),
Testing G (was On Deck), Testing A. Nothing is blocked live: no order, no config, no runner input. Educational only -
not financial advice.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[2]))
import fwdlib as F  # noqa: E402

OUT, DAYS, BETAS = HERE / "forward.csv", HERE / "days.csv", HERE / "betas"
FROZEN = "2026-12-01"
FIRST = "2026-12-02"
SESSIONS = 20
BUDGET = 8.0
ACCOUNTS = ["primary", "testing", "testing2"]
COLS = ["date", "acct", "setup", "symbol", "trade_id", "side", "entry_et", "exit_et", "beta", "b", "nb_before",
        "would_block", "R", "frozen"]
DCOLS = ["date", "lots", "blocked", "blocked_R", "min_nb", "max_nb", "betas_file", "beta_default_share", "half_day",
         "status", "frozen"]


def shrunk(closes: pd.Series, spy: pd.Series) -> float:
    from mcf.execution.safety import shrunk_beta
    return shrunk_beta(closes, spy)


def build_betas(day: str, syms: list[str]) -> dict[str, float]:
    """symbol -> shrunk 60-session beta from daily closes strictly before `day` (point in time)."""
    F.assert_open(day)
    start = (pd.Timestamp(day) - pd.Timedelta(days=130)).strftime("%Y-%m-%d")
    end = (pd.Timestamp(day) - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    d = F.alpaca_bars(sorted(set(syms) | {"SPY"}), start, end, "1Day", adjustment="split")
    d = d[d.date < day]
    px = d.pivot_table(index="date", columns="symbol", values="close").sort_index()
    if "SPY" not in px:
        return {}
    spy = px["SPY"]
    return {s: round(float(shrunk(px[s], spy)), 4) if s in px else 1.0 for s in syms}


def betas_for(day: str, syms: list[str]) -> tuple[dict, str]:
    BETAS.mkdir(exist_ok=True)
    p = BETAS / f"{day}.json"
    have = json.loads(p.read_text()) if p.exists() else {}
    need = [s for s in syms if s not in have]
    if need:
        have.update(build_betas(day, need))
        p.write_text(json.dumps(dict(sorted(have.items())), indent=0))
    return have, p.name


def replay(t: pd.DataFrame, beta: dict) -> pd.DataFrame:
    """Sequential B8 over one account-day's lots (entry order). Returns t with beta, b, nb_before, would_block."""
    t = t.sort_values(["em", "id"]).copy()
    t["beta"] = t.symbol.map(lambda s: float(beta.get(s, 1.0)))
    rps = (t.entry - t.stop).abs()
    t["b"] = np.where(rps > 0, t.side * t.beta * 0.01 * t.entry / rps.replace(0, np.nan), 0.0)
    book, nbs, blk = [], [], []
    em, xm, b, side = t.em.to_numpy(), t.xm.to_numpy(), t.b.to_numpy(), t.side.to_numpy()
    for i in range(len(t)):
        nb = sum(b[j] for j in book if not (xm[j] <= em[i]))       # NaN exit (still open) counts as open
        block = (side[i] == -1 and nb <= -BUDGET) or (side[i] == 1 and nb >= BUDGET)
        nbs.append(nb)
        blk.append(int(block))
        if not block:
            book.append(i)
    t["nb_before"], t["would_block"] = np.round(nbs, 3), blk
    return t


def run(day: str, fetch: bool = True) -> dict:
    F.assert_open(day)
    F.after_close_guard(day)
    if fetch:
        F.fetch_branches([F.BRANCHES[a] for a in ACCOUNTS])
    t = F.live_lots(day, ACCOUNTS)
    if t.empty:
        drow = dict(date=day, lots=0, status="no trades", frozen=FROZEN)
        F.upsert(DAYS, DCOLS, [drow], day)
        return drow
    beta, bf = betas_for(day, sorted(t.symbol.unique()))
    parts = [replay(g, beta) for _, g in t.groupby("acct")]
    x = pd.concat(parts)
    rows = []
    for r in x.itertuples():
        e = int(r.em) if np.isfinite(r.em) else 0
        xx = int(r.xm) if np.isfinite(r.xm) else None
        rows.append(dict(date=day, acct=r.acct, setup=r.strategy, symbol=r.symbol, trade_id=int(r.id), side=int(r.side),
                         entry_et=f"{e // 60:02d}:{e % 60:02d}", exit_et=f"{xx // 60:02d}:{xx % 60:02d}" if xx else "",
                         beta=r.beta, b=round(r.b, 4), nb_before=r.nb_before, would_block=r.would_block,
                         R=round(r.R, 4) if np.isfinite(r.R) else "", frozen=FROZEN))
    F.upsert(OUT, COLS, rows, day)
    blk = x[x.would_block == 1]
    drow = dict(date=day, lots=len(x), blocked=len(blk), blocked_R=round(float(blk.R.sum()), 3),
                min_nb=round(float(x.nb_before.min()), 2), max_nb=round(float(x.nb_before.max()), 2), betas_file=bf,
                beta_default_share=round(float(x.symbol.map(lambda s: s not in beta).mean()), 3),
                half_day=int(F.is_half_day(day)),
                status="done" if x.R.notna().all() else "partial: open lots (R blank)", frozen=FROZEN)
    F.upsert(DAYS, DCOLS, [drow], day)
    return drow


def betas_latest(lookback_start: str = "2026-11-02") -> Path:
    """betas/latest.json in the runtime format ({symbol: beta}, mcf.execution.safety.load_betas) for every symbol the
    three accounts traded since `lookback_start`, as of the next session. Built for a later runtime decision only; no
    config points at it (risk.netbeta_shadow stays as it is)."""
    t = F.live_lots(None, ACCOUNTS, since=lookback_start)
    day = (pd.Timestamp.now(tz=F.TZ).normalize() + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    b = build_betas(day, sorted(t.symbol.unique()))
    p = BETAS / "latest.json"
    BETAS.mkdir(exist_ok=True)
    p.write_text(json.dumps({"_asof_session": day, "_formula": "mcf.execution.safety.shrunk_beta, 60 sessions, "
                             "split-adjusted SIP daily closes before the session", **dict(sorted(b.items()))}, indent=0))
    return p


def score(start: str = FIRST, draws: int = 2000) -> dict:
    f = pd.read_csv(OUT, dtype={"date": str})
    ses = F.sessions_in(DAYS, start, status_col="status")
    f = f[f.date.isin(ses) & f.R.notna()].rename(columns={"setup": "strategy"}).reset_index(drop=True)
    k = f.would_block.astype(int).to_numpy(bool)
    dR = pd.Series(np.where(k, -f.R, 0.0), index=f.index)
    per_day = dR.groupby(f.date).sum().reindex(ses, fill_value=0.0)
    sims = F.random_skip(f, k, draws=draws) if k.any() else np.zeros(1)
    base = f.groupby(["acct", "date"]).R.sum()
    after = f[~k].groupby(["acct", "date"]).R.sum().reindex(base.index, fill_value=0.0)
    out = dict(window=f"{start}..", sessions=len(ses), lots=int(len(f)), blocked=int(k.sum()),
               blocked_share=round(float(k.mean()), 3) if len(k) else 0, dR=round(float(dR.sum()), 2),
               t_day=round(F.tstat(per_day), 2), random_mean=round(float(sims.mean()), 2),
               random_p95=round(float(np.percentile(sims, 95)), 2), random_pct=round(float((sims < dR.sum()).mean() * 100), 1),
               constant_cut=round(F.constant_cut(f, k), 2), **F.one_big_day(per_day), setups=F.per_setup(f, dR),
               by_account={a: round(float(dR[f.acct == a].sum()), 2) for a in ACCOUNTS},
               red_account_days=f"{int((base < 0).sum())} -> {int((after < 0).sum())}",
               worst5=f"{base.nsmallest(5).sum():+.1f} -> {after.nsmallest(5).sum():+.1f}",
               fires_per_session=round(float(k.sum()) / max(len(ses), 1), 1))
    bars = dict(dR_pos=out["dR"] > 0, t_day=bool(out["t_day"] >= 2.0), random_p95=out["dR"] > out["random_p95"],
                beats_constant=out["dR"] > out["constant_cut"],
                one_big_day=bool(out["total_wo_best"] > 0 and (out["best_share"] or 1) < 0.5),
                setups=out["setups"]["better"] >= out["setups"]["worse"])
    out["bars"] = bars
    out["verdict"] = (("PASS" if all(bars.values()) else "FAIL (insurance only)" if bars["dR_pos"] else "FAIL")
                      if len(ses) >= SESSIONS else f"not scored ({len(ses)}/{SESSIONS} sessions)")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", action="append", default=[])
    ap.add_argument("--betas-latest", action="store_true")
    ap.add_argument("--score", action="store_true")
    a = ap.parse_args()
    for i, d in enumerate(a.date):
        print(json.dumps(run(d, fetch=(i == 0))))
    if a.betas_latest:
        print(betas_latest())
    if a.score:
        print(json.dumps(score(), indent=1, default=str))
    print("Educational only - not financial advice.")
