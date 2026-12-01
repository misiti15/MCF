"""TAGS2 score - run ONCE, on or after rules.json score_on_or_after (2026-12-29, after the close), with >= 15 tagged
sessions. Refuses earlier (pre-registered; no peeking verdicts). Per rule (RULES.md section 4): would-skip lots, their R
after costs vs untagged, the rule's own control (2,000 draws, seed 1201), day-clustered t vs the bar (2.0), avg R w/o
best day and best-day share, per-setup / per-family better / worse, lots per day, the 12-24 half day separately.
Graveyard lots are scored where the rule's scope says "all" but are never quoted in owner-facing text.
Educational only - not financial advice.

    python research/forward/tags2/score.py [--tags research/forward/tags2/tags]"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import fwdlib as F  # noqa: E402

RULES = json.loads((HERE / "rules.json").read_text())
BAR_T = 2.0
MIN_SESSIONS = 15


def load(tags: Path) -> pd.DataFrame:
    fs = sorted(Path(tags).glob("*.csv.gz"))
    t = pd.concat([pd.read_csv(f, dtype={"date": str}) for f in fs], ignore_index=True) if fs else pd.DataFrame()
    if len(t):
        t = t[(t.date >= RULES["first_session"]) & t.R.notna()].reset_index(drop=True)
    return t


def family(s: str) -> str:
    return str(s).split("-", 1)[0]


def _common(base: pd.DataFrame, k: np.ndarray, sims: np.ndarray) -> dict:
    dR = pd.Series(np.where(k, -base.R, 0.0), index=base.index)
    ses = sorted(base.date.unique())
    per_day = dR.groupby(base.date).sum().reindex(ses, fill_value=0.0)
    fam = dR.groupby(base.strategy.map(family)).sum()
    fam = fam[fam != 0]
    half = base.half_day.astype(int) == 1 if "half_day" in base else pd.Series(False, index=base.index)
    t = F.tstat(per_day)
    pct = float((sims < dR.sum()).mean() * 100)
    return dict(n=int(k.sum()), lots_per_day=round(float(k.sum()) / max(len(ses), 1), 1),
                tagged_avgR=round(float(base.R[k].mean()), 3) if k.any() else None,
                untagged_avgR=round(float(base.R[~k].mean()), 3) if (~k).any() else None,
                skip_dR=round(float(dR.sum()), 2), t_day=round(t, 2) if t == t else None,
                control_pct=round(pct, 1),
                control_mean=round(float(sims.mean()), 2), **F.one_big_day(per_day),
                setups=F.per_setup(base, dR), families_better=int((fam > 0).sum()), families_worse=int((fam < 0).sum()),
                primary_dR=round(float(dR[base.acct == "primary"].sum()), 2),
                half_day_dR=round(float(dR[half].sum()), 2), passes_bar=bool(t == t and t >= BAR_T and pct >= 95.0))


def day_block(base: pd.DataFrame, n: int, rng, draws: int) -> np.ndarray:
    """exposure-matched random cut drawn by whole setup-days: random setup-days removed until >= n lots."""
    g = base.groupby(["acct", "strategy", "date"]).R.agg(["sum", "size"]).reset_index()
    out = np.empty(draws)
    for d in range(draws):
        o = rng.permutation(len(g))
        c = np.cumsum(g["size"].to_numpy()[o])
        m = int(np.searchsorted(c, n)) + 1
        out[d] = -float(g["sum"].to_numpy()[o[:m]].sum())
    return out


def first_n(base: pd.DataFrame, n: int) -> float:
    lt = base.sort_values(["acct", "date", "em"])
    rank = lt.groupby(["acct", "date"]).cumcount()
    for cap in range(int(rank.max()) + 1, -1, -1):
        if (rank >= cap).sum() >= n:
            return -float(lt.R[rank >= cap].sum())
    return 0.0


def score(t: pd.DataFrame, draws: int = 2000, seed: int = 1201) -> dict:
    rng = np.random.default_rng(seed)
    out = {}
    ng = t[t.acct != "graveyard"].reset_index(drop=True)
    # BASKET5X
    k = ng.BASKET5X.astype(bool).to_numpy()
    out["BASKET5X"] = _common(ng, k, day_block(ng, int(k.sum()), rng, draws))
    # GAPU: same-day random switch
    for r in ("GAPU_GD25", "GAPU_GD50"):
        k = t[r].astype(bool).to_numpy()
        sims = F.random_skip(t, k, by=("date",), draws=draws, seed=int(rng.integers(1 << 30))) if k.any() else np.zeros(1)
        out[r] = _common(t, k, sims)
    # PLOCK25: random same-count skip per account-day + first-N path control + green-day size
    k = t.PLOCK25.astype(bool).to_numpy()
    sims = F.random_skip(t, k, draws=draws, seed=int(rng.integers(1 << 30))) if k.any() else np.zeros(1)
    c = _common(t, k, sims)
    day = t.groupby(["acct", "date"]).R.sum()
    aft = t[~k].groupby(["acct", "date"]).R.sum().reindex(day.index, fill_value=0.0)
    c.update(first_n_dR=round(first_n(t, int(k.sum())), 2), red_days=f"{int((day < 0).sum())} -> {int((aft < 0).sum())}",
             avg_green_day=f"{day[day > 0].mean():+.2f} -> {aft[aft > 0].mean():+.2f}")
    out["PLOCK25"] = c
    # LONGF1: F1 lots vs F5 lots and a within-day random draw of long lots; would-skip = longs NOT F1
    L = t[t.side == 1].reset_index(drop=True)
    f1 = L.LONGF1.astype(bool).to_numpy()
    sims = -F.random_skip(L, f1, by=("date",), draws=draws, seed=int(rng.integers(1 << 30))) if f1.any() else np.zeros(1)
    c = _common(L, ~f1, F.random_skip(L, ~f1, by=("date",), draws=draws, seed=int(rng.integers(1 << 30))) if (~f1).any() else np.zeros(1))
    stock = L.inst_class.eq("long_beta").to_numpy()
    per = L[f1].groupby("strategy").R.sum()
    c.update(F1_avgR=round(float(L.R[f1].mean()), 3) if f1.any() else None,
             F1_single_stock_avgR=round(float(L.R[f1 & stock].mean()), 3) if (f1 & stock).any() else None,
             F1_inverse_vol_avgR=round(float(L.R[f1 & ~stock].mean()), 3) if (f1 & ~stock).any() else None,
             F5_avgR=round(float(L.R[L.F5.astype(bool)].mean()), 3) if L.F5.astype(bool).any() else None,
             F1_vs_random_pct=round(float((sims < float(L.R[f1].sum())).mean() * 100), 1),
             F1_setups_up_down=f"{int((per > 0).sum())}:{int((per < 0).sum())}")
    out["LONGF1"] = c
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", default=str(HERE / "tags"))
    a = ap.parse_args(argv)
    t = load(Path(a.tags))
    sessions = int(t.date.nunique()) if len(t) else 0
    now = pd.Timestamp.now(tz="America/New_York")
    today = now.date().isoformat()
    after_close = today > RULES["score_on_or_after"] or (today == RULES["score_on_or_after"] and now.hour >= 17)
    if not after_close or sessions < MIN_SESSIONS:
        raise SystemExit(f"TAGS2 is scored once, after the close on {RULES['score_on_or_after']} with >= {MIN_SESSIONS} "
                         f"sessions; {sessions} tagged so far - no score.")
    print(json.dumps({"sessions": sessions, "bar_t": BAR_T, "configs": RULES["score"]["configs"],
                      "rules": score(t)}, indent=1, default=str))
    print("Educational only - not financial advice.")


if __name__ == "__main__":
    main()
