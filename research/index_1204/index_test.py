"""INDEX 1204: would a Primary account run like an index (a rotating basket of setups picked by a rolling review) have
worked? Research only - no config, setup, account or order change. Grid pre-registered in prereg.json.

No hindsight: every review uses only lots dated before the review Monday. Costs in (LR8 R after costs).
    python -I index_test.py <scratch dir> <code dir (sparse checkout with mcf/)> <out dir>
Educational only - not financial advice."""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SCR, CODE, OUT = (Path(a) for a in sys.argv[1:4])
sys.path.insert(0, str(CODE))
from mcf.report import c20 as C20  # noqa: E402
from mcf.report import primary_candidates as PC  # noqa: E402
from mcf.report import winning_setups as WS  # noqa: E402

DISCLAIMER = "Educational only — not financial advice."
BLOWUP = "2026-11-25"
GY = "graveyard"
CAP_R = -2.0


def rnd(v, nd=2):
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return round(f, nd) if np.isfinite(f) else None


# ------------------------------------------------------------------------------------------------ data
tx = pd.read_pickle(SCR / "acct100k" / "tx.pkl")
tx = tx[tx["account"].astype(str) != GY].copy()
tx["date"] = tx["date"].astype(str).str[:10]
tx["setup"] = tx["strategy"].astype(str)
tx["et"] = pd.to_datetime(tx["entry_time"].astype(str).str[:19], errors="coerce")
tx["xt"] = pd.to_datetime(tx["exit_time"].astype(str).str[:19], errors="coerce")
tx["rps"] = (tx["entry"].astype(float) - tx["stop"].astype(float)).abs()
tx["week"] = PC._week(tx["date"])
lots = C20.lots_frame(tx)                                # setup, date, ord, r, account (sorted) - the review basis
chk = pd.read_pickle(SCR / "lots1204.pkl")
chk = chk[chk["account"] != GY]
assert len(chk) == len(lots) and abs(chk["r"].sum() - lots["r"].sum()) < 1e-6, "lots1204 and tx disagree"
sim_ok = tx["et"].notna() & tx["xt"].notna() & (tx["rps"] > 0) & tx["r"].notna()
spy = pd.read_pickle(SCR / "acct100k" / "spy.pkl")
spy.index = [str(i)[:10] for i in spy.index]

weeks_all = sorted(tx["week"].unique())
start = next(w for w in weeks_all if len(PC._wf_proven(lots, w)))
weeks = [w for w in weeks_all if w >= start]
T = tx[tx["week"] >= start].copy()
sessions = sorted(T["date"].unique())
ACTIVE = set(zip(T["week"], T["setup"]))


# -------------------------------------------------------------------------------- per-review pools (cached)
REV = {}
for w in weeks:
    prior = lots[lots["date"] < w].reset_index(drop=True)
    ps = PC.per_setup(prior)
    lv = WS.levels(WS.setup_stats(prior[["setup", "date", "r"]]))
    x = ps.join(lv, how="left").fillna({k: False for k in WS.LEVELS})
    REV[w] = x
supply = [{"week": w, "contender": int(REV[w]["contender"].sum()), "winning": int(REV[w]["winning"].sum()),
           "primary": int(REV[w]["primary"].sum()), "wf_proven": int(len(PC._wf_proven(lots, w)))} for w in weeks]


def pool(w: str, level: str, rank: str) -> list[str]:
    x = REV[w]
    key = ["c20", "n"] if rank == "c20" else ["exbest_avg_r", "n"]
    srt = lambda d: list(d.sort_values(key, ascending=[False, False], kind="mergesort").index)
    if level == "contender":
        return srt(x[x["contender"].astype(bool)])
    win = srt(x[x["winning"].astype(bool)])
    if level == "winning_nofill":
        return win
    return win + srt(x[x["contender"].astype(bool) & ~x["winning"].astype(bool)])


def baskets(level, n, rank, buffer, rebal):
    """{week: basket} and per-review stats."""
    out, revs, cur = {}, [], []
    for i, w in enumerate(weeks):
        if i % rebal == 0:
            p = pool(w, level, rank)
            pos = {s: k + 1 for k, s in enumerate(p)}
            if buffer:
                keep = [s for s in cur if s in pos and pos[s] <= 2 * n]
                new = keep + [s for s in p if pos[s] <= math.ceil(n / 2) and s not in keep]
                new = new[:n] if len(keep) <= n else keep
            else:
                new = p[:n]
            revs.append({"week": w, "pool": len(p), "size": len(new), "added": len(set(new) - set(cur)),
                         "removed": len(set(cur) - set(new))})
            cur = new
        out[w] = list(cur)
    return out, revs


def cap_filter(t: pd.DataFrame) -> pd.DataFrame:
    """Per setup per day: skip an entry once the setup's R closed before that entry is <= -2R."""
    taken = []
    for _, g in t.groupby(["setup", "date"], sort=False):
        g = g.sort_values("et", kind="mergesort")
        done = []  # (xt, r) of taken trades
        for idx, et, xt, r in zip(g.index, g["et"].values, g["xt"].values, g["r"].values):
            if sum(rr for xx, rr in done if xx <= et) <= CAP_R:
                continue
            done.append((xt, r))
            taken.append(idx)
    return t.loc[sorted(taken)]


# ----------------------------------------------------------------------------------------------- metrics
def metrics(t: pd.DataFrame, sess: list[str]) -> dict:
    day = t.groupby("date")["r"].agg(["size", "sum"]).reindex(sess, fill_value=0)
    wk = t.groupby("week")["r"].sum().reindex(sorted({w for w in PC._week(pd.Series(sess))}), fill_value=0.0)
    tot, n = float(t["r"].sum()), int(len(t))
    out = {"weeks": int(len(wk)), "sessions": int(len(sess)), "trades": n, "total_r": rnd(tot, 1),
           "avg_r": rnd(tot / n, 3) if n else None, "green_weeks": int((wk > 0).sum()),
           "worst_week_r": rnd(wk.min(), 1), "worst_week": str(wk.idxmin()) if len(wk) else None,
           "green_sessions": int((day["sum"] > 0).sum())}
    if n:
        bd = day["sum"].idxmax()
        rn = n - int(day.at[bd, "size"])
        out.update(best_day=str(bd), best_day_r=rnd(day.at[bd, "sum"], 1),
                   avg_r_wo_best_day=rnd((tot - day.at[bd, "sum"]) / rn, 3) if rn else None)
    ts = t[sim_ok.reindex(t.index, fill_value=False)]
    for k in (0.5, 1.0):
        s = PC._sim_book(ts, k) if len(ts) else {}
        s.pop("weekly", None)
        out[f"usd100k_{k:g}pct"] = s
    v = WS.vs_spy(day["sum"].astype(float), spy) if n else None
    out["vs_spy_matched"] = v
    return out


def score(t: pd.DataFrame) -> dict:
    full = metrics(t, sessions)
    ex = metrics(t[t["date"] != BLOWUP], [s for s in sessions if s != BLOWUP])
    return {"full": full, "ex_1125": ex}


def book_from(bk: dict) -> pd.DataFrame:
    m = T[[s in set(bk.get(w, ())) for s, w in zip(T["setup"], T["week"])]]
    return m


# --------------------------------------------------------------------------------------------------- run
results = []
grid = list(itertools.product(["contender", "winning_nofill", "winning_fill"], [5, 10, 15], ["c20", "exbest"],
                              [False, True], [1, 2]))
cfgs = [dict(level=a, n=b, rank=c, buffer=d, rebal=e, cap=False) for a, b, c, d, e in grid]
cfgs += [dict(c, cap=True) for c in cfgs if c["rebal"] == 1 and c["rank"] == "c20"]
assert len(cfgs) == 90
for c in cfgs:
    bk, revs = baskets(c["level"], c["n"], c["rank"], c["buffer"], c["rebal"])
    t = book_from(bk)
    if c["cap"]:
        t = cap_filter(t)
    idle = sum(1 for w in weeks for s in bk[w] if (w, s) not in ACTIVE)
    later = revs[1:]
    name = (f"{c['level']}|N{c['n']}|{c['rank']}|{'buf' if c['buffer'] else 'nobuf'}|{'1w' if c['rebal'] == 1 else '2w'}"
            f"|{'cap2R' if c['cap'] else 'eq'}")
    results.append({"name": name, **c, "reviews": len(revs),
                    "turnover_per_rebalance": rnd(np.mean([r["added"] + r["removed"] for r in later]), 2) if later else None,
                    "avg_basket": rnd(np.mean([r["size"] for r in revs]), 1),
                    "short_reviews": sum(r["pool"] < c["n"] for r in revs), "idle_setup_weeks": idle,
                    "setup_weeks": sum(len(bk[w]) for w in weeks), "reviews_detail": revs, **score(t)})
    print(name, results[-1]["full"]["total_r"], results[-1]["ex_1125"]["total_r"], flush=True)

base = {}
base["all"] = {"label": "Every live setup (non-Graveyard)", **score(T)}
wf = {w: list(PC._wf_proven(lots, w).index) for w in weeks}
for n in (5, 10):
    bk = {w: wf[w][:n] for w in weeks}
    base[f"top{n}"] = {"label": f"Walk-forward top {n} (C20, >=20 trades, exbest>0, weekly)", **score(book_from(bk)),
                       "turnover_per_rebalance": rnd(np.mean([len(set(bk[b]) ^ set(bk[a])) for a, b in zip(weeks, weeks[1:])]), 2)}
c = spy.sort_index()
before, upto = c[c.index < start], c[c.index <= sessions[-1]]
path = upto[upto.index >= start] / before.iloc[-1]
peak = np.maximum(path.cummax(), 1.0)
ret = c.pct_change()
base["spy"] = {"label": "SPY buy-and-hold, 100% of the account", "ret_pct": rnd((path.iloc[-1] - 1) * 100, 1),
               "final_usd": int(round(100000 * path.iloc[-1])), "max_dd_pct": rnd(((path - peak) / peak).min() * 100, 1),
               "spy_1125_ret_pct": rnd(ret.get(BLOWUP, np.nan) * 100, 2),
               "ret_ex_1125_pct": rnd((path.iloc[-1] / (1 + ret.get(BLOWUP, 0.0)) - 1) * 100, 1)}


# ---------------------------------------------------- remedy check for the -2R cap (CLAUDE.md 2026-11-05: per setup)
def cap_effect(t: pd.DataFrame) -> dict:
    a = t.groupby("setup")["r"].sum()
    b = cap_filter(t).groupby("setup")["r"].sum().reindex(a.index, fill_value=0.0)
    dlt = b - a
    hit = dlt[dlt.abs() > 1e-9]
    return {"setups": int(len(a)), "changed": int(len(hit)), "improved": int((hit > 0).sum()),
            "worse": int((hit < 0).sum()), "improved_r": rnd(hit[hit > 0].sum(), 1), "worse_r": rnd(hit[hit < 0].sum(), 1),
            "net_r": rnd(dlt.sum(), 1), "net_r_ex_1125": rnd(cap_filter(t[t["date"] != BLOWUP])["r"].sum()
                                                            - t[t["date"] != BLOWUP]["r"].sum(), 1),
            "biggest": {k: rnd(v, 1) for k, v in hit.reindex(hit.abs().sort_values(ascending=False).index[:8]).items()}}


bk10, _ = baskets("contender", 10, "c20", False, 1)
remedy = {"contender_N10_c20_weekly": cap_effect(book_from(bk10)), "every_live_setup": cap_effect(T)}
b1125 = T[T["date"] == BLOWUP]
day1125 = {"all_r": rnd(b1125["r"].sum(), 1),
           "by_account": {k: rnd(v, 1) for k, v in b1125.groupby("account")["r"].sum().sort_values().items()},
           "l3_family_r": rnd(b1125[b1125["setup"].str.startswith("L3")]["r"].sum(), 1),
           "top5_basket": wf[weeks[weeks.index("2026-11-23")]][:5] if "2026-11-23" in weeks else None}

ranked = sorted(results, key=lambda r: r["full"]["total_r"], reverse=True)
doc = {"title": "INDEX 1204 - Primary as a rotating index of setups (research only)",
       "prereg": json.loads((OUT / "prereg.json").read_text()), "configs_tried": len(results),
       "window": {"start": start, "end": sessions[-1], "weeks": len(weeks), "sessions": len(sessions)},
       "supply": supply, "baselines": base, "remedy_cap2R": remedy, "day_1125": day1125,
       "positive_full": sum(r["full"]["total_r"] > 0 for r in results),
       "positive_ex_1125": sum(r["ex_1125"]["total_r"] > 0 for r in results),
       "ranked": [r["name"] for r in ranked], "variants": results, "disclaimer": DISCLAIMER}
(OUT / "results.json").write_text(json.dumps(doc, indent=0, default=str) + "\n")
print("done", len(results), start, sessions[-1])
