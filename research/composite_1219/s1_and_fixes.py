"""COMP1219 S1 (Session replay as a substitute early record) + D1 fix table.

    python research/composite_1219/s1_and_fixes.py --run RUN_DIR --live PARQUET --out research/composite_1219
Educational only - not financial advice."""
from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("rcs", ROOT / "research" / "replay_cal" / "score.py")
rcs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rcs)
ACCTS = ["primary", "testing", "testing2", "gen", "livelab", "explore1", "testingd", "testinge", "testingf"]


def fixes(out: Path):
    D = pd.read_csv(out / "replay_unmatched.csv")
    T = pd.read_csv(out / "replay_totals.csv")
    rows = []
    for scope, d, t in (("pooled", D, T), ("Testing H (primary)", D[D.account == "primary"], T[T.account == "primary"])):
        L, R, M = t.live.sum(), t.replay.sum(), t.matched.sum()
        for why, g in d.groupby("why"):
            mi, ex = int((g.kind == "missing").sum()), int((g.kind == "extra").sum())
            rows.append(dict(scope=scope, cause=why, missing_lots=mi, extra_lots=ex, total=mi + ex,
                             days=g.day.nunique(), top_day=g.day.value_counts().index[0],
                             top_day_share=g.day.value_counts().iloc[0] / len(g),
                             match_now=M / L, match_if_fixed=(M + mi) / L, extra_now=(R - M) / L,
                             extra_if_fixed=(R - M - ex) / L, extra_R=g[g.kind == "extra"].r.sum(),
                             missing_R=g[g.kind == "missing"].r.sum()))
    F = pd.DataFrame(rows).sort_values(["scope", "total"], ascending=[False, False])
    F.to_csv(out / "replay_fixes.csv", index=False, float_format="%.4f")
    print(F.to_string(index=False))


def s1(run: Path, live_pq: Path, out: Path):
    days = [str(d) for d in rcs.store.sessions("2026-11-17", "2026-12-18")]
    rl = []
    for a in ACCTS:
        _, rt, have = rcs.load_run(run, a, days)
        L = rcs.lots(rt)
        L["account"] = a
        rl.append(L)
    rp = pd.concat(rl, ignore_index=True).dropna(subset=["r"])
    lv = pd.read_parquet(live_pq)
    lv = lv[(lv.date >= "2026-11-17")]
    lv = lv[~lv.account.isin(["graveyard"])]
    early = lambda d: d <= "2026-12-03"  # noqa: E731
    res = {}
    for name, src, dcol, scol in (("replay", rp, "day", "setup"), ("live", lv, "date", "strategy")):
        e = src[src[dcol].map(early)]
        res[name] = e.groupby(scol).agg(avg=("r", "mean"), days=(dcol, "nunique"))
    later = lv[~lv.date.map(early)].groupby("strategy").agg(avg=("r", "mean"), days=("date", "nunique"))
    ok = [s for s in later.index if later.loc[s, "days"] >= 5 and s in res["replay"].index and s in res["live"].index
          and res["replay"].loc[s, "days"] >= 5 and res["live"].loc[s, "days"] >= 5]
    y = later.loc[ok, "avg"].to_numpy()
    xr = res["replay"].loc[ok, "avg"].to_numpy() - 0.02
    xl = res["live"].loc[ok, "avg"].to_numpy()
    rng = np.random.default_rng(1219)
    bs = rng.integers(0, len(ok), size=(2000, len(ok)))
    out_rows = []
    for nm, x in (("Session replay early (-0.02)", xr), ("Live early", xl)):
        br = [spearmanr(x[b], y[b]).statistic for b in bs]
        out_rows.append(dict(source=nm, n=len(ok), rho=spearmanr(x, y).statistic, lo=np.nanpercentile(br, 2.5),
                             hi=np.nanpercentile(br, 97.5), same_window_rho_vs_live_early=spearmanr(x, xl).statistic))
    S = pd.DataFrame(out_rows)
    S.to_csv(out / "s1_replay_substitute.csv", index=False, float_format="%.4f")
    print(S.to_string(index=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--live", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    fixes(out)
    s1(Path(a.run), Path(a.live), out)


if __name__ == "__main__":
    main()
