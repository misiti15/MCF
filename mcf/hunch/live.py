"""Hunch live shadow: real guesses on live 3-min bars, scored and learned from, no orders (owner 2026-11-04).

Each trading day (.github/workflows/hunch.yml, one light job, concurrency group `hunch`):
  * start-of-day model = state/model.npz on branch mcf-data-hunch (the end of the previous day), or the seed from
    the replay (research/hunch/u200/state/M1_model.npz) on the first day
  * every 3 minutes (35 s after each 3-min bar closes) it reads 1-min bars for the universe from Alpaca market data
    (read-only GETs with the existing data keys; this module imports no order / trading code), rebuilds the
    point-in-time features (mcf.hunch.data), and walks today's bars from the start-of-day model in the same order as
    the replay: guess bar b, then - once bar b+1 has closed - score it and update every Hunch (one logistic learner
    per ticker, each on its own guesses) and the pooled model (all tickers), then guess bar b+1
  * a guess is written to guesses/<day>.csv the first time it is made and never revised (`guessed_at`); outcomes
    and hits are filled in when the next bar closes. scoreboard.csv / scoreboard.md keep the running record.
  * after the session's last scored bar (15:54 ET; 12:54 on a 13:00 half day) the end-of-day model is saved as
    state/model.npz (+ state/model_<day>.npz) for the next day.
  * half days (inspector 11-27): the session ends at the market-calendar close (mcf.data.bars.close_min), not a fixed
    16:00. Bars at / after the close are dropped (Alpaca prints after-hours trades until 16:00), the last guessed bar
    is the one closing 9 minutes before the close (as 15:51 on a regular day) and the day completes at close - 6 min,
    so after-hours bars are never guessed, scored, learned or saved into the model.
HUNCH-V2 (owner 12-09 "make it happen", research/hunch/v2_1209/REPORT.md): by default every guess row also carries
the v2 guesser (mcf/hunch/v2.py, frozen CMB2 model): p_v2 / guess_v2 / top40_v2 (one of the 40 most confident names of
that bar) and `model` = the guesser in use ("v2-cmb2", or "v1" with MCF_HUNCH_MODEL=v1 / --model v1). The v1 learners
(p_pooled / p_own, learned online as before) keep running unchanged next to it, so the two are compared on the same
live bars. Still no orders, ever.
Restart-safe: each tick recomputes today from the start-of-day model, so a crash or the 6-hour job hand-over costs
nothing but the minutes it was down. Live shadow results are labelled as such and kept apart from replay results
(RESEARCH_RULES 7). Educational only - not financial advice.
"""
from __future__ import annotations

import os
import subprocess
import time
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from mcf.data.bars import close_min

from . import data as D
from . import learners as Lr
from . import metrics as M
from . import v2 as V2

ET = D.TZ
LAG_S = 35          # seconds after a bar's close before it counts as closed
GUESS_COLS = ["date", "b", "bar_close", "symbol", "guessed_at", "p_pooled", "guess_pooled", "p_own", "guess_own",
              "same_last", "mom20", "base_rate", "model", "p_v2", "guess_v2", "top40_v2"]
HIT_COLS = ("guess_pooled", "guess_own", "same_last", "mom20", "base_rate", "guess_v2")
BOARD = ("pooled", "own", "same_last", "mom20", "base_rate", "v2", "v2_top40")
DISCLAIMER = "Educational only — not financial advice."


# ------------------------------------------------------------------------------------------------ model state


def load_model(path: Path) -> dict:
    z = np.load(path, allow_pickle=False)
    feats = [str(f) for f in z["feats"]]
    syms = [str(s) for s in z["symbols"]]
    tod = feats.index("tod")
    pooled = Lr.LogReg(len(feats), tod, n_groups=len(syms))
    pooled.w, pooled.wg = z["p_w"].copy(), z["p_wg"].copy()
    pooled.sc.mu, pooled.sc.m2, pooled.sc.n = z["p_mu"].copy(), z["p_m2"].copy(), z["p_n"].copy()
    pooled.rows = int(z["p_rows"])
    tick = Lr.PerTicker(len(syms), len(feats), tod)
    tick.W, tick.mu, tick.m2, tick.n, tick.rows = (z["t_W"].copy(), z["t_mu"].copy(), z["t_m2"].copy(),
                                                   z["t_n"].copy(), z["t_rows"].copy())
    return {"metric": str(z["metric"]), "last_date": str(z["last_date"]), "symbols": syms, "feats": feats,
            "pooled": pooled, "ticker": tick, "yes_n": float(z["yes_n"]), "tot_n": float(z["tot_n"])}


def save_model(m: dict, path: Path, last_date: str) -> None:
    p, t = m["pooled"], m["ticker"]
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, metric=m["metric"], last_date=last_date, symbols=np.array(m["symbols"]),
                        feats=np.array(m["feats"]), yes_n=m["yes_n"], tot_n=m["tot_n"],
                        p_w=p.w, p_wg=p.wg, p_mu=p.sc.mu, p_m2=p.sc.m2, p_n=p.sc.n, p_rows=p.rows,
                        t_W=t.W, t_mu=t.mu, t_m2=t.m2, t_n=t.n, t_rows=t.rows)
    tmp.replace(path)


def extend_model(m: dict, feats: list) -> dict:
    """LEARN1 (owner 2026-11-17): append input columns the model does not have yet (D.EXTRA) with ZERO weight and an
    empty running scaler, so today's guesses start exactly as before and the learners pick the new inputs up online
    from the next scored bar. Existing columns, weights and order are unchanged. Returns a new dict (input unchanged)."""
    new = [f for f in feats if f not in m["feats"]]
    if not new:
        return m
    m = _copy_model(m)
    k, F = len(new), len(m["feats"])
    p, t = m["pooled"], m["ticker"]
    p.w = np.r_[p.w[:F], np.zeros(k), p.w[F:]]
    p.sc.mu, p.sc.m2, p.sc.n = (np.r_[a, np.zeros(k)] for a in (p.sc.mu, p.sc.m2, p.sc.n))
    S = t.W.shape[0]
    t.W = np.hstack([t.W[:, :F], np.zeros((S, k)), t.W[:, F:]])
    t.mu, t.m2, t.n = (np.hstack([a, np.zeros((S, k))]) for a in (t.mu, t.m2, t.n))
    t.F = F + k
    m["feats"] = list(m["feats"]) + new
    return m


def catch_up(model: dict, panel: pd.DataFrame, today: str, close_for=close_min) -> tuple[dict, list]:
    """Learn every session in `panel` after the model's last_date and before `today` that was never finalised (e.g. a
    run that died before 16:00, as 2026-11-11): walk it as the live shadow would have, all bars closed. Point in time:
    those sessions are complete before today's first guess. Returns (model, days learned)."""
    days = sorted({str(d) for d in panel["date"].astype(str) if model["last_date"] < str(d) < today})
    done = []
    for d in days:
        _, m2, complete = walk_day(model, panel, d, bar_close(d, D.GUESS_LAST + 2) + pd.Timedelta(minutes=5),
                                   close_for=close_for)
        if complete and m2["tot_n"] > model["tot_n"]:
            model = {**m2, "last_date": d}
            done.append(d)
    return model, done


def _copy_model(m: dict) -> dict:
    import copy

    return {**m, "pooled": copy.deepcopy(m["pooled"]), "ticker": copy.deepcopy(m["ticker"])}


# ------------------------------------------------------------------------------------------------ one day


def bar_close(day: str, b: int) -> pd.Timestamp:
    return pd.Timestamp(f"{day} 09:30", tz=ET) + pd.Timedelta(minutes=3 * (b + 1))


def guess_last(day: str, close_for=close_min) -> int:
    """The last guessed bar of `day`: D.GUESS_LAST (closes 15:51) on a regular day, the bar closing 9 min before an
    early close otherwise (12:51 on a 13:00 half day: b = 66)."""
    return D.GUESS_LAST - (D.N_BUCKETS - D.n_buckets(close_for(day)))


def walk_day(model: dict, panel: pd.DataFrame, day: str, now: pd.Timestamp,
             close_for=close_min, v2_p: dict | None = None) -> tuple[pd.DataFrame, dict, bool]:
    """Walk today's closed bars from the start-of-day `model` (copied; the input is not changed). The session ends at
    its calendar close (`close_for`): on a half day no bar at / after the close is guessed or learned.
    `v2_p` = {(symbol, b): p_up} from the v2 guesser (HUNCH-V2; None = v1 only: the v2 columns stay empty).
    Returns (guesses with outcomes so far, the model after the last scored bar, whether the day is complete)."""
    last = guess_last(day, close_for)
    m = _copy_model(model)
    met, feats, syms = m["metric"], m["feats"], m["symbols"]
    sidx = {s: i for i, s in enumerate(syms)}
    p = panel[panel["symbol"].isin(sidx)].sort_values(["symbol", "date", "b"], kind="mergesort").reset_index(drop=True)
    p["y"] = M.label(p, met)
    p["same_last"] = M.same_last(p, met)
    p["mom20"] = M.mom20(p, met)
    p["next_filled"] = p.groupby(["symbol", "date"], sort=False)["filled"].shift(-1).fillna(1).to_numpy()
    t = p[p["date"].astype(str) == day]
    closed_b = [b for b in range(D.GUESS_FIRST, last + 1) if bar_close(day, b) + pd.Timedelta(seconds=LAG_S) <= now]
    out = []
    pending = None  # (rows, X, idx) guessed at the previous bar, waiting for their answer
    for b in closed_b:
        r = t[(t["b"] == b) & (t["filled"] == 0) & (t["warmup"] == 0) & np.isfinite(t["atr"].to_numpy())]
        if pending is not None:
            pr, pX, pidx = pending
            known = bar_close(day, b) + pd.Timedelta(seconds=LAG_S) <= now  # bar b (= previous b + 1) has closed
            if known:
                y = pr["y"].to_numpy(dtype=float)
                ok = np.isfinite(y) & (pr["next_filled"].to_numpy() == 0)
                if ok.any():
                    m["pooled"].update(pX[ok], y[ok], pidx[ok])
                    m["ticker"].update(pX[ok], y[ok], pidx[ok])
                    m["yes_n"] += float(y[ok].sum())
                    m["tot_n"] += float(ok.sum())
        if not len(r):
            pending = None
            continue
        X = r[feats].to_numpy(dtype=float)
        idx = r["symbol"].map(sidx).to_numpy()
        pp = m["pooled"].proba(X, idx)
        po = m["ticker"].proba(X, idx)
        syms_b = r["symbol"].to_numpy()
        pv2 = np.array([v2_p.get((s, b), np.nan) for s in syms_b], float) if v2_p is not None else np.full(len(r), np.nan)
        g = pd.DataFrame({"date": day, "b": b, "bar_close": bar_close(day, b).strftime("%H:%M"),
                          "symbol": r["symbol"].to_numpy(), "p_pooled": pp.round(4), "guess_pooled": (pp > 0.5).astype(int),
                          "p_own": po.round(4), "guess_own": (po > 0.5).astype(int),
                          "same_last": r["same_last"].to_numpy(), "mom20": r["mom20"].to_numpy(),
                          "base_rate": int(m["tot_n"] > 0 and m["yes_n"] / m["tot_n"] > 0.5),
                          "model": V2.NAME if v2_p is not None else "v1", "p_v2": pv2.round(4),
                          "guess_v2": np.where(np.isfinite(pv2), (pv2 > 0.5).astype(float), np.nan),
                          "top40_v2": V2.topk_mask(pv2, np.zeros(len(pv2), int)).astype(int),
                          "_y": r["y"].to_numpy(), "_nf": r["next_filled"].to_numpy()})
        out.append(g)
        pending = (r, X, idx)
    # the last guessed bar's answer arrives when the bar after it closes
    if pending is not None and closed_b:
        nb = closed_b[-1] + 1
        if bar_close(day, nb) + pd.Timedelta(seconds=LAG_S) <= now:
            pr, pX, pidx = pending
            y = pr["y"].to_numpy(dtype=float)
            ok = np.isfinite(y) & (pr["next_filled"].to_numpy() == 0)
            if ok.any():
                m["pooled"].update(pX[ok], y[ok], pidx[ok])
                m["ticker"].update(pX[ok], y[ok], pidx[ok])
                m["yes_n"] += float(y[ok].sum())
                m["tot_n"] += float(ok.sum())
    g = pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=GUESS_COLS + ["_y", "_nf"])
    known_until = now - pd.Timedelta(seconds=LAG_S)
    if len(g):
        ans = np.array([bar_close(day, int(b) + 1) <= known_until for b in g["b"]], bool)
        yk = np.where(ans & (g["_nf"].to_numpy() == 0), g["_y"].to_numpy(dtype=float), np.nan)
    else:
        yk = np.zeros(0)
    g["outcome"] = yk
    _hits(g, yk)
    g = g.drop(columns=["_y", "_nf"])
    complete = bar_close(day, last + 1) + pd.Timedelta(seconds=LAG_S) <= now
    return g, m, complete


def _hits(g: pd.DataFrame, yk: np.ndarray) -> None:
    """hit_<guesser> = 1 / 0 once the outcome is known (NaN before, and NaN where that guesser made no guess)."""
    for c in HIT_COLS:
        if c not in g:
            continue
        gv = g[c].to_numpy(dtype=float)
        g[f"hit_{c.replace('guess_', '')}"] = np.where(np.isfinite(yk) & np.isfinite(gv), (gv == yk).astype(float), np.nan)
    if "top40_v2" in g and "hit_v2" in g:
        g["hit_v2_top40"] = np.where(g["top40_v2"].fillna(0).to_numpy() == 1, g["hit_v2"].to_numpy(), np.nan)


def merge_frozen(old: pd.DataFrame | None, new: pd.DataFrame, now: pd.Timestamp) -> pd.DataFrame:
    """Keep every guess exactly as first written; take outcomes / hits from the newest computation."""
    new = new.copy()
    new["guessed_at"] = now.strftime("%H:%M:%S")
    # a guess first written more than one bar after its bar closed (a restart catching up) is a backfill: kept in
    # the file for the record but left out of the live scoreboard
    if len(new):
        close = pd.to_datetime(new["date"].astype(str) + " " + new["bar_close"]).dt.tz_localize(ET)
        new["backfill"] = ((now - close).dt.total_seconds() > 180 + LAG_S).astype(int).to_numpy()
    else:
        new["backfill"] = []
    if old is None or not len(old):
        return new
    key = ["b", "symbol"]
    frozen = ["guessed_at", "backfill", "p_pooled", "guess_pooled", "p_own", "guess_own", "same_last", "mom20",
              "base_rate", "model", "p_v2", "guess_v2", "top40_v2"]
    frozen = [c for c in frozen if c in old.columns and c in new.columns]  # files written before HUNCH-V2 lack v2
    o = old.set_index(key)
    n = new.set_index(key)
    both = n.index.intersection(o.index)
    n.loc[both, frozen] = o.loc[both, frozen]
    # re-score the frozen guesses against the newest outcome
    yk = n["outcome"].to_numpy(dtype=float)
    _hits(n, yk)
    gone = o.index.difference(n.index)  # a guess already written stays in the record even if a recompute drops it
    out = pd.concat([n, o.loc[gone]]).reset_index()
    return out.sort_values(["b", "symbol"]).reset_index(drop=True)


def scoreboard(state: Path) -> pd.DataFrame:
    rows = []
    for f in sorted((state / "guesses").glob("*.csv")):
        g = pd.read_csv(f)
        bf = int(g["backfill"].sum()) if "backfill" in g else 0
        s = g[np.isfinite(g["outcome"]) & (g.get("backfill", 0) == 0)] if len(g) else g
        r = {"date": f.stem, "guesses": len(g), "scored": len(s), "backfill": bf,
             "tickers": g["symbol"].nunique() if len(g) else 0}
        for c in BOARD:
            col = s[f"hit_{c}"] if f"hit_{c}" in s else pd.Series(dtype=float)
            r[f"hit_{c}"] = round(float(col.mean()), 4) if col.notna().any() else np.nan
        rows.append(r)
    sb = pd.DataFrame(rows)
    if len(sb):
        sb.to_csv(state / "scoreboard.csv", index=False)
        tot = {}
        for c in BOARD:
            ok = sb[f"hit_{c}"].notna() & (sb["scored"] > 0)
            tot[c] = np.average(sb.loc[ok, f"hit_{c}"], weights=sb.loc[ok, "scored"]) if ok.any() else np.nan
        lines = ["# Hunch live shadow scoreboard", "",
                 f"*{DISCLAIMER} Live shadow guesses only — no orders. Metric M1: {M.DESCRIBE['M1']}. Hit rates "
                 "count live guesses only (a guess first written > 1 bar after its bar closed, after a restart, is a "
                 "backfill and is left out). Replay results are in research/hunch/ and are not mixed in. v2 = the "
                 "HUNCH-V2 guesser (from 2026-12-10, research/hunch/v2_1209/REPORT.md); v2 top-40 = its 40 most "
                 "confident names per bar only (the all-guesses day weights are used for the totals).*", "",
                 "| day | tickers | scored | pooled | own (per ticker) | same_last | mom20 | base_rate | v2 | v2 top-40 |",
                 "|---|---|---|---|---|---|---|---|---|---|"]
        for _, r in sb.iterrows():
            lines.append(f"| {r['date']} | {r['tickers']} | {r['scored']:,} | " + " | ".join(
                "—" if not np.isfinite(r[f'hit_{c}']) else f"{r[f'hit_{c}'] * 100:.2f}%"
                for c in BOARD) + " |")
        lines.append(f"| **all** | | {int(sb['scored'].sum()):,} | " + " | ".join(
            f"**{tot[c] * 100:.2f}%**" if np.isfinite(tot[c]) else "—"
            for c in BOARD) + " |")
        (state / "scoreboard.md").write_text("\n".join(lines) + "\n")
    return sb


# ------------------------------------------------------------------------------------------------ data + loop


class Bars:
    """1-min bars for the universe from Alpaca market data (read-only), fetched incrementally."""

    def __init__(self, symbols, feed: str | None = None, fetch=None):
        self.symbols = list(dict.fromkeys(list(symbols) + D.CONTEXT))
        self.feed = feed or os.environ.get("ALPACA_DATA_FEED", "sip")
        self.data: dict[str, pd.DataFrame] = {}
        self.since: pd.Timestamp | None = None
        self._fetch = fetch

    def _get(self, syms, start, end):
        if self._fetch:
            return self._fetch(syms, start, end)
        from mcf.data.alpaca_data import fetch_bars  # StockHistoricalDataClient: market data only

        return fetch_bars(syms, start.to_pydatetime(), end.to_pydatetime(), feed=self.feed)

    def refresh(self, now: pd.Timestamp, days_back: int = 7):
        start = self.since - pd.Timedelta(minutes=5) if self.since is not None else now.normalize() - pd.Timedelta(days=days_back)
        end = now
        for i in range(0, len(self.symbols), 100):
            chunk = self.symbols[i:i + 100]
            for attempt in range(3):
                try:
                    got = self._get(chunk, start, end)
                    break
                except Exception as e:  # network hiccup: retry, then carry on with what we have
                    print(f"  fetch failed ({type(e).__name__}): retry {attempt + 1}", flush=True)
                    time.sleep(5)
            else:
                got = {}
            for s, df in got.items():
                old = self.data.get(s)
                df = pd.concat([old, df]) if old is not None else df
                self.data[s] = df[~df.index.duplicated(keep="last")].sort_index()
        self.since = now

    def loader(self, s):
        return self.data.get(s)


def _git(state: Path, *args) -> bool:
    return subprocess.run(["git", "-C", str(state), *args], capture_output=True, text=True).returncode == 0


def push(state: Path, msg: str, branch: str = "mcf-data-hunch") -> None:
    ident = ["-c", "user.name=mcf-bot", "-c", "user.email=mcf-bot@users.noreply.github.com"]
    _git(state, "add", "-A")
    if subprocess.run(["git", "-C", str(state), "diff", "--cached", "--quiet"]).returncode == 0:
        return
    _git(state, *ident, "commit", "-q", "-m", msg)
    for _ in range(3):
        if _git(state, "push", "-q", "origin", f"HEAD:{branch}"):
            return
        _git(state, *ident, "pull", "-q", "--rebase", "--depth", "1", "origin", branch) or _git(state, "rebase", "--abort")
    print("  push failed (will retry next save)", flush=True)


def use_v2(choice: str | None = None) -> bool:
    """HUNCH-V2 switch: --model / MCF_HUNCH_MODEL = v2 (default) or v1 (the online learners only)."""
    return (choice or os.environ.get("MCF_HUNCH_MODEL") or "v2").strip().lower() != "v1"


class V2Guesser:
    """Per-day cache of v2 guesses {(symbol, b): p_up}: a bar's guess is computed once, after it has closed."""

    def __init__(self, model: V2.Model):
        self.model = model
        self.p: dict = {}

    def update(self, panel: pd.DataFrame, bars: "Bars", day: str, now: pd.Timestamp, close_for=close_min) -> dict:
        last = guess_last(day, close_for)
        closed = {b for b in range(D.GUESS_FIRST, last + 1) if bar_close(day, b) + pd.Timedelta(seconds=LAG_S) <= now}
        t = panel[(panel["date"].astype(str) == day) & panel["b"].isin(closed) & (panel["filled"] == 0)
                  & (panel["warmup"] == 0) & np.isfinite(panel["atr"].to_numpy())]
        todo = t[[(s, b) not in self.p for s, b in zip(t["symbol"], t["b"])]]
        if len(todo):
            m1 = {s: bars.data.get(s) for s in self.model.symbols if bars.data.get(s) is not None}
            m1 = {s: m[m.index < now.normalize() + pd.Timedelta(days=1)] for s, m in m1.items()}
            b3 = V2.panel_bars3(m1, close_for)
            p = V2.predict(self.model, b3, m1, todo)
            self.p.update({(s, int(b)): float(v) for s, b, v in zip(todo["symbol"], todo["b"], p)})
        return self.p


def run_live(state: Path, seed: Path | None, do_push: bool = False, max_minutes: float = 340, bars: Bars | None = None,
             clock=None, sleep=time.sleep, model_choice: str | None = None) -> str:
    """The shadow loop for one trading day. Returns why it stopped."""
    clock = clock or (lambda: pd.Timestamp.now(tz=ET))
    t0 = clock()
    day = t0.strftime("%Y-%m-%d")
    if t0.dayofweek >= 5:
        return "weekend"
    mp = state / "state" / "model.npz"
    if mp.exists():
        model = load_model(mp)
    elif seed and Path(seed).exists():
        model = load_model(Path(seed))
    else:
        return "no model state (state/model.npz or --seed)"
    if model["last_date"] >= day:
        return f"day {day} already finalized"
    model = extend_model(model, D.ALL_FEATURES)
    caught = False
    v2g = None
    if use_v2(model_choice):
        try:
            v2m = V2.load()
            v2g = V2Guesser(v2m) if v2m is not None else None
        except Exception as e:  # a broken v2 file never stops the v1 shadow
            print(f"  v2 model not loaded ({type(e).__name__}: {e}); v1 only", flush=True)
        if v2g is None:
            print("  v2 model file missing: v1 only", flush=True)
    syms_all = list(dict.fromkeys(list(model["symbols"]) + (v2g.model.symbols if v2g else [])))
    bars = bars or Bars(syms_all)
    days_back = V2.HISTORY_DAYS if v2g else 7
    v1_from = t0.normalize() - pd.Timedelta(days=7)  # v1's panel keeps its 7-day window (unchanged by v2's history)

    def v1_loader(s):
        m = bars.loader(s)
        return m[m.index >= v1_from] if m is not None else None
    gpath = state / "guesses" / f"{day}.csv"
    gpath.parent.mkdir(parents=True, exist_ok=True)
    tick = 0
    while True:
        now = clock()
        if (now - t0).total_seconds() / 60 > max_minutes:
            push(state, f"hunch {day} hand-over") if do_push else None
            return "max minutes (hand-over to the next queued run)"
        first_close = bar_close(day, D.GUESS_FIRST) + pd.Timedelta(seconds=LAG_S)
        if now < first_close:
            sleep(min(60.0, (first_close - now).total_seconds()))
            continue
        bars.refresh(now, days_back=days_back)
        spy = bars.data.get("SPY")
        if (spy is None or not (spy.index.strftime("%Y-%m-%d") == day).any()) and now.hour * 60 + now.minute > 10 * 60 + 15:
            return "no SPY bars today after 10:15 ET (market holiday?)"
        syms = [s for s in model["symbols"] if s in bars.data]
        panel = D.build_panel(syms, loader=v1_loader, close_for=close_min)   # half days end at the calendar close
        if not caught:  # a missed day (job died before the close) is learned before today's first guess
            model, missed = catch_up(model, panel, day)
            caught = True
            for d in missed:
                save_model(model, state / "state" / f"model_{d}.npz", d)
                print(f"  caught up {d}: learned the missed session before today", flush=True)
        v2_p = None
        if v2g is not None:
            try:
                v2_p = v2g.update(panel, bars, day, now)
            except Exception as e:  # v2 trouble never stops the v1 shadow; the row says model "v1"
                print(f"  v2 guess failed ({type(e).__name__}: {e}); v1 only this tick", flush=True)
        g, m_after, complete = walk_day(model, panel, day, now, v2_p=v2_p)
        old = pd.read_csv(gpath) if gpath.exists() else None
        g = merge_frozen(old, g, now)
        g.to_csv(gpath, index=False)
        scoreboard(state)
        tick += 1
        sc = g[np.isfinite(g["outcome"])]
        print(f"  {now:%H:%M:%S} guesses {len(g)} scored {len(sc)} hit pooled "
              f"{sc['hit_pooled'].mean() if len(sc) else float('nan'):.4f} own "
              f"{sc['hit_own'].mean() if len(sc) else float('nan'):.4f} v2 "
              f"{sc['hit_v2'].mean() if len(sc) and 'hit_v2' in sc else float('nan'):.4f}", flush=True)
        if complete:
            save_model(m_after, mp, day)
            save_model(m_after, state / "state" / f"model_{day}.npz", day)
            push(state, f"hunch {day} final") if do_push else None
            return "day complete"
        if do_push and tick % 5 == 0:
            push(state, f"hunch {day} {now:%H:%M}")
        nxt = now.floor("3min") + pd.Timedelta(minutes=3)
        sleep(max(1.0, (nxt + pd.Timedelta(seconds=LAG_S) - clock()).total_seconds()))
