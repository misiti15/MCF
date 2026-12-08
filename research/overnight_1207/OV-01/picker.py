"""OV-01 "Better picker": walk-forward bake-off of ranking keys for the weekly Monday pick (PREREG.md).
Engine: mcf.report.primary_candidates (_wf_proven gate, per_setup, _sim_book) loaded read-only from witis4.
    python research/overnight_1207/OV-01/picker.py  -> research/overnight_1207/OV-01/results.json
Educational only - not financial advice."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as CM  # noqa: E402
from mcf.analytics import robust as RB  # noqa: E402

C20, PC = CM.engines()
PRIOR, NS, SEED, DRAWS = -0.10, (5, 10), 7, 200
RULES = ["R0_c20", "R1_shrunk50", "R2_shrunk150", "R3_exbest", "R4_dayt", "R5_recency10", "R6_min_whole_last20"]


def keys(prior: pd.DataFrame, el: pd.DataFrame) -> pd.DataFrame:
    """Ranking keys for the eligible setups `el` (PC.per_setup rows) from the prior lots."""
    k = pd.DataFrame(index=el.index)
    n, avg = el["n"].astype(float), el["avg_r"].astype(float)
    k["R0_c20"] = el["c20"]
    k["R1_shrunk50"] = (n * avg + 50 * PRIOR) / (n + 50)
    k["R2_shrunk150"] = (n * avg + 150 * PRIOR) / (n + 150)
    k["R3_exbest"] = el["exbest_avg_r"]
    p = prior[prior["setup"].isin(el.index)]
    dm = p.groupby(["setup", "date"])["r"].mean()
    k["R4_dayt"] = pd.Series({s: RB.day_t(dm.loc[s].values) for s in el.index})
    cal = sorted(prior["date"].unique())
    age = {d: len(cal) - i for i, d in enumerate(cal)}          # last prior session = 1
    w = 0.5 ** (p["date"].map(age) / 10.0)
    k["R5_recency10"] = (p["r"] * w).groupby(p["setup"]).sum() / w.groupby(p["setup"]).sum()
    last20 = set(cal[-20:])
    q = p[p["date"].isin(last20)].groupby("setup")["r"].agg(["size", "mean"])
    rec = q["mean"].where(q["size"] >= 5).reindex(el.index)
    k["R6_min_whole_last20"] = np.fmin(avg, rec.fillna(avg))
    k["_n"] = n
    return k


def weekly_picks(lots: pd.DataFrame, weeks: list[str]) -> dict:
    """{week: {rule: ordered eligible list}} - picked from lots before that Monday only (PC._wf_proven gate)."""
    out = {}
    for wk in weeks:
        prior = lots[lots["date"] < wk].reset_index(drop=True)
        el = PC._wf_proven(lots, wk)
        if not len(el):
            out[wk] = {r: [] for r in RULES}
            continue
        k = keys(prior, el)
        out[wk] = {r: list(k.assign(_s=k.index).sort_values([r, "_n", "_s"], ascending=[False, False, True],
                                                            kind="mergesort", na_position="last").index)
                   for r in RULES}
        out[wk]["_eligible"] = list(el.index)
    return out


def prep(trades: pd.DataFrame) -> pd.DataFrame:
    """Same preparation as PC.account_sim (non-Graveyard, entry/exit times, risk per share)."""
    t = trades[trades["account"].astype(str) != C20.GRAVEYARD].copy()
    t["date"] = t["date"].astype(str).str[:10]
    t["et"] = pd.to_datetime(t["entry_time"].astype(str).str[:19], errors="coerce")
    t["xt"] = pd.to_datetime(t["exit_time"].astype(str).str[:19], errors="coerce")
    t["rps"] = (t["entry"].astype(float) - t["stop"].astype(float)).abs()
    t = t[t["et"].notna() & t["xt"].notna() & (t["rps"] > 0) & t["r"].notna()]
    t["week"] = PC._week(t["date"])
    return t


def book_stats(tr: pd.DataFrame, weeks: list[str], sim: bool = True) -> dict:
    wr = tr.groupby("week")["r"].sum().reindex(weeks, fill_value=0.0)
    out = {"trades": int(len(tr)), "total_r": round(float(tr["r"].sum()), 1),
           "r_per_trade": round(float(tr["r"].mean()), 4) if len(tr) else None,
           "green_weeks": int((wr > 0).sum()), "weeks": len(weeks),
           "best_week_share": round(float(wr.max() / wr.sum()), 3) if wr.sum() > 0 else None}
    if len(tr):
        d = tr.groupby("date")["r"].agg(["size", "sum"])
        days = {k: [int(v["size"]), float(v["sum"])] for k, v in d.iterrows()}
        out["day_t"] = round(RB.day_t((d["sum"] / d["size"]).values), 2)
        out["avg_r_wo_best_day"] = RB.wo_top_days(days, 1)
        out["avg_r_wo_top2_days"] = RB.wo_top_days(days, 2)
        out["best_day_share"] = round(float(d["sum"].max() / d["sum"].sum()), 3) if d["sum"].sum() > 0 else None
        for c in ("avg_r_wo_best_day", "avg_r_wo_top2_days"):
            out[c] = None if out[c] is None else round(out[c], 4)
    if sim:
        s = PC._sim_book(tr, 1.0)
        out.update(final_equity=s.get("final"), max_dd_pct=s.get("max_dd_pct"),
                   green_weeks_equity=int(np.sum(np.diff([100000] + [w["eq"] for w in s.get("weekly", [])]) > 0)))
    return out, wr


def paired(a: pd.Series, b: pd.Series) -> dict:
    d = (a - b).astype(float)
    n = len(d)
    sd = d.std(ddof=1) if n > 1 else float("nan")
    t = float(d.mean() / (sd / math.sqrt(n))) if n > 1 and sd > 0 else 0.0
    return {"mean_weekly_diff_r": round(float(d.mean()), 2), "t": round(t, 2), "weeks": n,
            "weeks_better": int((d > 0).sum()), "weeks_worse": int((d < 0).sum())}


def run(source: str, trades: pd.DataFrame, min_eligible: int = 1) -> dict:
    lots = C20.lots_frame(trades)
    lots = lots[lots["account"] != C20.GRAVEYARD].reset_index(drop=True)
    t = prep(trades)
    allw = sorted(t["week"].unique())
    picks = weekly_picks(lots, allw)
    weeks = [w for w in allw if len(picks[w].get("_eligible", [])) >= min_eligible]
    t = t[t["week"] >= weeks[0]]
    weeks = [w for w in allw if w >= weeks[0]]
    res, wser = {}, {}
    for n in NS:
        for r in RULES:
            tr = t[[s in picks[w][r][:n] for s, w in zip(t["strategy"], t["week"])]]
            st, wr = book_stats(tr, weeks)
            res[f"{r}|top{n}"], wser[f"{r}|top{n}"] = st, wr
        for r in RULES[1:]:
            res[f"{r}|top{n}"]["paired_vs_R0"] = paired(wser[f"{r}|top{n}"], wser[f"R0_c20|top{n}"])
        # base rate: random N of the eligible set
        rng = np.random.default_rng(SEED + n)
        draws, fin = [], []
        for i in range(DRAWS):
            pk = {w: list(rng.permutation(picks[w].get("_eligible", [])))[:n] for w in weeks}
            tr = t[[s in pk[w] for s, w in zip(t["strategy"], t["week"])]]
            draws.append(tr.groupby("week")["r"].sum().reindex(weeks, fill_value=0.0))
            if i < 30:
                fin.append(PC._sim_book(tr, 1.0).get("final"))
        D = pd.concat(draws, axis=1)
        tot = D.sum()
        res[f"random|top{n}"] = {"draws": DRAWS, "mean_total_r": round(float(tot.mean()), 1),
                                 "p10_total_r": round(float(tot.quantile(.1)), 1),
                                 "p90_total_r": round(float(tot.quantile(.9)), 1),
                                 "median_final_equity_30draws": int(np.median([f for f in fin if f])),
                                 "R0_percentile": round(float((tot < wser[f"R0_c20|top{n}"].sum()).mean()), 3)}
        r0 = wser[f"R0_c20|top{n}"]
        bw = r0.idxmax()
        tot_x = D.drop(index=bw).sum()
        res[f"random|top{n}"].update(excl_week=bw, mean_total_r_excl_R0_best_week=round(float(tot_x.mean()), 1),
                                     R0_total_r_excl_best_week=round(float(r0.drop(bw).sum()), 1),
                                     R0_percentile_excl_best_week=round(float((tot_x < r0.drop(bw).sum()).mean()), 3))
    allbook, _ = book_stats(t, weeks)
    return {"source": source, "start_week": weeks[0], "weeks": len(weeks), "last_date": str(t["date"].max()),
            "eligible_per_week": {w: len(picks[w].get("_eligible", [])) for w in weeks},
            "every_setup_book": allbook, "configs": res,
            "weekly_r": {k: [round(float(v), 2) for v in s.values] for k, s in wser.items()}, "week_list": weeks}


def bt_trades() -> pd.DataFrame:
    b = pd.read_pickle(CM.CACHE / "bt2y.pkl")
    assert not b["date"].between(*CM.LOCK).any()
    hm = lambda v: (v // 100).astype(int).astype(str).str.zfill(2) + ":" + (v % 100).astype(int).astype(str).str.zfill(2)
    return pd.DataFrame({"strategy": b["setup"], "symbol": b["symbol"], "date": b["date"],
                         "entry_time": b["date"] + " " + hm(b["tod"]), "exit_time": b["date"] + " " + hm(b["xt"]),
                         "entry": b["entry"], "stop": b["stop"], "r": b["r"], "account": "bt2y"})


if __name__ == "__main__":
    live = CM.live_trades()
    out = {"live": run("Live (10 journals run_id=1, non-Graveyard, LR8 R after costs)", live)}
    # reproduction check vs the published card (C20 top 10 / top 5 at 1% risk)
    out["repro"] = {k: out["live"]["configs"][f"R0_c20|top{n}"]["final_equity"] for k, n in (("top10", 10), ("top5", 5))}
    out["repro"]["all"] = out["live"]["every_setup_book"]["final_equity"]
    print("repro", out["repro"])
    out["bt2y"] = run("2-year backtest (WB-TOP30-1204 parent run, bench10 engine, LR8 + borrow, testing book; 58 setups)",
                      bt_trades(), min_eligible=10)
    (HERE / "raw_scores.json").write_text(json.dumps(out, indent=1, default=str))
    for src in ("live", "bt2y"):
        print("==", src, out[src]["start_week"], out[src]["weeks"])
        for k, v in out[src]["configs"].items():
            print(k, {x: v.get(x) for x in ("final_equity", "max_dd_pct", "total_r", "r_per_trade", "green_weeks",
                                            "day_t", "avg_r_wo_best_day", "best_week_share", "mean_total_r",
                                            "R0_percentile")}, v.get("paired_vs_R0"))
