"""Re-pick cadence study for the Primary candidates group (owner question 2026-12-18: "how frequently are we changing the
picks ... what if the picks were re-picked every 2, 3, 4, 5 nights?"). REPORT ONLY: no live config, setup or trading
change.

Engine: "Live lots, walk-forward re-selection" - closed live lots of every non-Graveyard account (LR8 R after costs,
identical signals once), loaded and ranked with mcf/report/primary_candidates.py's own functions (C20.read_journals,
C20.lots_frame, _wf_proven, graveyard_origin). No new simulator: every session is scored with the real lots of the
setups that were members going into it. The "live now" filter of the live card cannot be known back in time and is NOT
applied (same as the module's own `pit_members` rebuild); Graveyard-origin uses today's assignments.

Pre-registered variants (all reported, none dropped):
  A  cadence k = 1..5 sessions: re-pick with _wf_proven on the night before the first session of each block, hold k
     sessions; every phase offset 0..k-1 is run and reported, plus the mean across offsets. k = 1 = the nightly rebuild.
  B  buffer (hysteresis), nightly: a member stays while its rank among eligible setups is <= B (and still eligible);
     empty seats fill from the top ranks. B = 15 (main), 12 and 20 (sensitivity).
  C  recent form (EXPLORATORY; sits near rule-26 guardrails "day-type switches" / "live filters from short samples"):
     same eligibility, ranked by avg R over the last L sessions before the pick (L = 5, 10; >= 5 lots in that window),
     re-picked nightly; seats left when fewer than 10 qualify are filled in C20 order (count reported).
Scoring per session: group R = sum of the members' closed lots that session. Windows: ARENA 12-02..12-18; the longest
clean window (from the first session with >= 10 eligible setups) with and without 11-25.

    python research/repick_cadence_1218/run.py [--trades lots.pkl] [--spy spy_days.csv] [--assign assignments.json]
      -> research/repick_cadence_1218/results.csv, daily.csv, membership.json
Educational only - not financial advice."""
from __future__ import annotations

import argparse
import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from mcf.analytics.robust import day_t  # noqa: E402
from mcf.report import c20 as C20  # noqa: E402
from mcf.report import primary_candidates as PC  # noqa: E402

N = 10
ENGINE = "Live lots, walk-forward re-selection"
END = "2026-12-18"
ARENA = "2026-12-02"
BIG_DAY = "2026-11-25"


# ------------------------------------------------------------------------------------------------- picks per night
def ranked_lists(lots: pd.DataFrame, dates: list[str], assign: dict) -> dict[str, list[str]]:
    """{session d: eligible setups ranked by C20 from the lots BEFORE d} (the module's _wf_proven + Graveyard-origin)."""
    ent = (assign or {}).get("setups") or {}
    out = {}
    for d in dates:
        el = PC._wf_proven(lots, d)
        out[d] = [s for s in (el.index if len(el) else []) if not PC.graveyard_origin(ent.get(s))]
    return out


def cadence(rank: dict, dates: list[str], k: int, off: int) -> tuple[dict, list[int]]:
    """Re-pick on sessions with (index - off) % k == 0, hold until the next re-pick. Before the first re-pick of this
    phase the group is the nightly pick of the first session (warm-up; outside every scoring window)."""
    mem, cur, turn = {}, None, {}
    for i, d in enumerate(dates):
        if cur is None or (i - off) % k == 0:
            new = rank[d][:N]
            if cur is not None:
                turn[d] = len(set(new) - set(cur))
            cur = new
        mem[d] = list(cur)
    return mem, turn


def buffer(rank: dict, dates: list[str], b: int) -> tuple[dict, list[int]]:
    mem, cur, turn = {}, [], {}
    for i, d in enumerate(dates):
        rk = {s: j + 1 for j, s in enumerate(rank[d])}
        keep = [s for s in cur if s in rk and rk[s] <= b]
        new = keep + [s for s in rank[d] if s not in keep][: N - len(keep)]
        if i:
            turn[d] = len(set(new) - set(cur))
        cur = new
        mem[d] = list(cur)
    return mem, turn


def recent(rank: dict, lots: pd.DataFrame, dates: list[str], look: int, min_lots: int = 5):
    mem, cur, turn, fill = {}, [], {}, []
    for i, d in enumerate(dates):
        win = dates[max(0, i - look):i]
        x = lots[lots["date"].isin(win) & lots["setup"].isin(rank[d])]
        g = x.groupby("setup")["r"].agg(["size", "mean"])
        g = g[g["size"] >= min_lots]
        c20pos = {s: j for j, s in enumerate(rank[d])}
        q = sorted(g.index, key=lambda s: (-g.at[s, "mean"], c20pos[s]))[:N]
        f = [s for s in rank[d] if s not in q][: N - len(q)]
        new = q + f
        if i:
            turn[d] = len(set(new) - set(cur))
        fill.append(len(f))
        cur = new
        mem[d] = list(cur)
    return mem, turn, fill


# ------------------------------------------------------------------------------------------------- scoring
def daily(lots: pd.DataFrame, mem: dict, dates: list[str]) -> pd.DataFrame:
    rows = []
    for d in dates:
        x = lots[(lots["date"] == d) & lots["setup"].isin(mem.get(d, []))]
        rows.append((d, len(x), float(x["r"].sum())))
    return pd.DataFrame(rows, columns=["date", "trades", "r"]).set_index("date")


def stats(dd: pd.DataFrame, spy: pd.Series) -> dict:
    r, n = dd["r"], int(dd["trades"].sum())
    tot = float(r.sum())
    bd = r.idxmax()
    means = [v.r / v.trades for v in dd.itertuples() if v.trades]
    up = spy.reindex(dd.index) > 0
    return {"sessions": len(dd), "total_r": tot, "trades": n, "avg_r": tot / n if n else np.nan,
            "green_pct": 100.0 * float((r > 0).mean()), "median_day": float(r.median()), "worst_day": float(r.min()),
            "best_day": float(r.max()), "r_wo_best": tot - float(r.max()),
            "best_share": float(r.max()) / tot if tot > 0 else np.nan,
            "day_t": day_t(means) if len(means) > 2 else np.nan,
            "up_days": int(up.sum()), "up_r": float(r[up].sum()), "down_days": int((~up).sum()),
            "down_r": float(r[~up].sum())}


def paired(a: pd.Series, b: pd.Series) -> tuple[float, float, float, float]:
    """mean daily diff, its t, sum of diff, sessions needed for |t| = 2 at the observed mean / sd."""
    d = (a - b).astype(float)
    n = len(d)
    m, sd = float(d.mean()), float(d.std(ddof=1)) if n > 1 else 0.0
    t = m / (sd / math.sqrt(n)) if sd > 0 else (0.0 if m == 0 else np.nan)
    need = math.ceil((2 * sd / abs(m)) ** 2) if m != 0 and sd > 0 else np.nan
    return m, t, float(d.sum()), need


# ------------------------------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--trades", help="pickle of C20.read_journals()['trades'] (default: read the mcf-data* branches)")
    ap.add_argument("--spy", default=str(HERE / "spy_days.csv"))
    ap.add_argument("--assign", default=str(ROOT / "docs" / "live" / "assignments.json"))
    a = ap.parse_args(argv)
    t = pd.read_pickle(a.trades) if a.trades else C20.read_journals("origin")["trades"]
    t = t[t["date"] <= END]
    side = t.groupby("strategy")["side"].agg(lambda s: "long" if s.astype(int).mode().iat[0] > 0 else "short").to_dict()
    lots = C20.lots_frame(t)
    lots = lots[lots["account"] != PC.GRAVEYARD].reset_index(drop=True)
    assign = json.loads(Path(a.assign).read_text())
    spy = pd.read_csv(a.spy).set_index("date")["from950_pct"]
    dates = sorted(lots["date"].unique())
    rank = ranked_lists(lots, dates, assign)
    first10 = next(d for d in dates if len(rank[d]) >= N)

    variants = {}  # name -> list of (offset, mem, turnover, extra)
    variants["A k=1"] = [(0, *cadence(rank, dates, 1, 0), None)]
    for k in range(2, 6):
        variants[f"A k={k}"] = [(o, *cadence(rank, dates, k, o), None) for o in range(k)]
    for b in (15, 12, 20):
        variants[f"B buffer<={b}"] = [(0, *buffer(rank, dates, b), None)]
    for L in (5, 10):
        m, tu, fi = recent(rank, lots, dates, L)
        variants[f"C recent{L} (exploratory)"] = [(0, m, tu, fi)]
    n_configs = len(variants)
    n_runs = sum(len(v) for v in variants.values())

    wins = {"W1 ARENA 12-02..12-18": [d for d in dates if ARENA <= d <= END],
            f"W2 {first10}..12-18": [d for d in dates if first10 <= d <= END]}
    wins[f"W2 {first10}..12-18 ex 11-25"] = [d for d in wins[f"W2 {first10}..12-18"] if d != BIG_DAY]

    rows, dly = [], []
    for wname, wd in wins.items():
        base = daily(lots, variants["A k=1"][0][1], wd)["r"]
        for vname, runs in variants.items():
            per, series = [], []
            for off, mem, turn, extra in runs:
                dd = daily(lots, mem, wd)
                s = stats(dd, spy)
                # turnover: seats changed at each re-pick made for a session inside the window
                ti = [v for d, v in turn.items() if d in wd]
                s["repicks"] = len(ti)
                s["turnover_per_repick"] = float(np.mean(ti)) if ti else 0.0
                s["seats_changed_per_session"] = float(np.sum(ti)) / len(wd)
                s["long_seats_avg"] = float(np.mean([sum(side.get(x, "") == "long" for x in mem[d]) for d in wd]))
                if extra is not None:
                    s["fallback_seats_avg"] = float(np.mean([f for f, d in zip(extra, dates) if d in wd]))
                m, tp, sm, need = paired(dd["r"], base)
                s.update(diff_vs_k1_mean=m, diff_vs_k1_t=tp, diff_vs_k1_sum=sm, sessions_for_t2=need)
                per.append(s)
                series.append(dd["r"])
                rows.append({"window": wname, "variant": vname, "offset": off, "engine": ENGINE, **s})
                for d, v in dd.iterrows():
                    dly.append({"window": wname, "variant": vname, "offset": off, "date": d, "trades": int(v.trades),
                                "r": round(float(v.r), 3)})
            if len(runs) > 1:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    mean = {k2: float(np.nanmean([p[k2] for p in per])) for k2 in per[0]}
                ms = pd.concat(series, axis=1).mean(axis=1)
                m, tp, sm, need = paired(ms, base)
                mean.update(diff_vs_k1_mean=m, diff_vs_k1_t=tp, diff_vs_k1_sum=sm, sessions_for_t2=need,
                            offset_min_total=min(p["total_r"] for p in per),
                            offset_max_total=max(p["total_r"] for p in per))
                rows.append({"window": wname, "variant": vname, "offset": "mean", "engine": ENGINE, **mean})
    res = pd.DataFrame(rows)
    res.round(4).to_csv(HERE / "results.csv", index=False)
    pd.DataFrame(dly).to_csv(HERE / "daily.csv", index=False)

    # membership detail for the 12-16 .. 12-18 sessions + rank / score moves after the 12-16 and 12-17 up days
    show = ["2026-12-16", "2026-12-17", "2026-12-18"]
    memb = {v: {d: runs[0][1][d] for d in show} for v, runs in variants.items()}
    memb.update({f"{v} offset {o}": {d: mem[d] for d in show} for v, runs in variants.items() if len(runs) > 1
                 for o, mem, _, _ in runs[1:]})
    moves = {}
    for d in ("2026-12-16", "2026-12-17", "2026-12-18", "2026-12-21"):
        el = PC._wf_proven(lots, d)
        ids = rank.get(d) or [s for s in el.index if not PC.graveyard_origin(((assign or {}).get("setups") or {}).get(s))]
        moves[d] = {s: {"rank": i + 1, "c20": round(float(el.at[s, "c20"]), 4), "n": int(el.at[s, "n"]),
                        "side": side.get(s)} for i, s in enumerate(ids[:25])}
    longs = {}
    for v, runs in variants.items():
        longs[v] = {f"offset {o}": sorted({s for d in wins["W1 ARENA 12-02..12-18"] for s in mem[d]
                                           if side.get(s) == "long"}) for o, mem, _, _ in runs}
    json.dump({"engine": ENGINE, "configs": n_configs, "runs_incl_offsets": n_runs, "first_10_eligible": first10,
               "membership_1216_1218": memb, "pick_before_session_top25": moves, "longs_in_W1": longs,
               "note": "Educational only — not financial advice."}, open(HERE / "membership.json", "w"), indent=1)
    print(f"configs {n_configs}, runs {n_runs}, first session with >= {N} eligible: {first10}")
    cols = ["window", "variant", "offset", "total_r", "avg_r", "green_pct", "worst_day", "r_wo_best", "day_t", "up_r",
            "down_r", "turnover_per_repick", "diff_vs_k1_sum", "diff_vs_k1_t"]
    with pd.option_context("display.width", 250, "display.max_rows", 500):
        print(res[cols].round(3).to_string(index=False))
    print("Educational only — not financial advice.")


if __name__ == "__main__":
    main()
