"""Long seats what-if (owner 2026-12-18: "Run the long seats what-if with gated longs"). REPORT ONLY: no live config,
setup or trading change, no ledger entry.

Question: in the nightly "Primary candidates" top-10 group, what if some seats are RESERVED for the best-ranked
MARKET-GATED LONGS (long setups whose own rules only let them enter when the market is up)?

Engine: "Live lots, walk-forward re-selection" (same engine as research/repick_cadence_1218/run.py, whose helpers are
reused): closed live lots of every non-Graveyard account, LR8 R after costs, identical signals once; each session is
scored with the members picked the night BEFORE it from prior lots only (mcf.report.primary_candidates._wf_proven,
per_setup, graveyard_origin; C20 rank). No new simulator.

Market-gated long (decided from each setup's own module / name, never from its results):
  strict (main)  - side long AND an index-up context condition in its rules: spy_fo > x or qqq_fo > x with x >= 0
                   (GEN name tokens SPYup / SPYgtX / QQQup / QQQgtX; Workbench copies inherit the parent module's gate
                   when the copy module keeps the context column). Non-GEN setups: none qualify (IDX*/LD* are dip-buys
                   gated on the index being DOWN; intraday_momentum trades both sides; NM-* up-gated ones are shorts).
  breadth (sens) - strict + long setups gated on breadth up (breadth > x or breadth_open > x with x >= 0.5, GEN tokens
                   BRvwgt / BRopgt).

Pre-registered variants (all reported; 5 configurations):
  V0  today's rule: top 10 eligible by C20, nightly.
  V1  top 8 + 2 reserved seats for the best C20-ranked strict gated longs NOT already in the top 8 that pass the SAME
      eligibility (>= 20 live trades, avg R w/o best day > 0, not Graveyard origin). Seats left empty if < 2 qualify.
  V2  (looser bar - for comparison only) as V1 but the reserved seats need >= 20 trades and avg R > 0 overall.
  V3  top 9 + 1 reserved seat, V1 bar.
  V1b (definition sensitivity) as V1 with breadth-up gated longs counted as market-gated.

    python research/longseats_1218/run.py [--trades lots.pkl]
      -> research/longseats_1218/results.csv, daily.csv, seats.csv, gated.json
Educational only - not financial advice."""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from mcf.report import c20 as C20  # noqa: E402
from mcf.report import primary_candidates as PC  # noqa: E402
import importlib.util as _ilu  # noqa: E402

_spec = _ilu.spec_from_file_location("repick_run", ROOT / "research" / "repick_cadence_1218" / "run.py")
RC = _ilu.module_from_spec(_spec)  # research/repick_cadence_1218/run.py: ranked_lists, daily, stats, paired
_spec.loader.exec_module(RC)

ENGINE = "Live lots, walk-forward re-selection"
END = "2026-12-18"
ARENA = "2026-12-02"
W2 = "2026-11-19"
BIG_DAY = "2026-11-25"
N = 10
INDEX_CTX, BREADTH_CTX = ("spy_fo", "qqq_fo"), ("breadth", "breadth_open")
UP_TOKEN = re.compile(r"-(SPY|QQQ)(up|gt[0-9p]+)-")
BR_TOKEN = re.compile(r"-(BRvw|BRop)gt0p([5-9][0-9]*)-")


# ------------------------------------------------------------------------------------------------- gate detection
def config_modules() -> dict[str, str]:
    out = {}
    for f in sorted((ROOT / "config").glob("account_*.yaml")):
        y = yaml.safe_load(f.read_text()) or {}
        for k, v in ((y.get("strategies") or {}) if isinstance(y, dict) else {}).items():
            if isinstance(v, dict) and v.get("module"):
                out.setdefault(str(k), str(v["module"]))
    return out


def module_conds(path: Path) -> list[tuple] | None:
    try:
        tree = ast.parse(path.read_text())
    except Exception:
        return None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "CONDS" for t in node.targets):
            try:
                return [tuple(c) for c in ast.literal_eval(node.value)]
            except Exception:
                return None
    return None


def gate_kind(setup: str, side: str, mods: dict) -> tuple[str | None, str]:
    """('index' | 'breadth' | None, evidence). Long side only; from the module's CONDS, else the GEN name token."""
    if side != "long":
        return None, "not long"
    conds, src = None, ""
    m = mods.get(setup)
    if m and (ROOT / m).exists():
        conds, src = module_conds(ROOT / m), m
    if conds is not None:
        up = [c for c in conds if c[0] in INDEX_CTX and c[1] in (">", ">=") and float(c[2]) >= 0]
        if up:
            return "index", f"{src}: {up}"
        br = [c for c in conds if c[0] in BREADTH_CTX and c[1] in (">", ">=") and float(c[2]) >= 0.5]
        if br:
            return "breadth", f"{src}: {br}"
        return None, f"{src}: no market-up context"
    if UP_TOKEN.search(setup + "-"):
        return "index", "name token (module not in config)"
    if BR_TOKEN.search(setup + "-"):
        return "breadth", "name token (module not in config)"
    return None, "no market-up gate in name / config"


# ------------------------------------------------------------------------------------------------- picks per night
def nightly_boards(lots: pd.DataFrame, dates: list[str], assign: dict) -> dict[str, pd.DataFrame]:
    ent = (assign or {}).get("setups") or {}
    out = {}
    for d in dates:
        prior = lots[lots["date"] < d].reset_index(drop=True)
        b = PC.per_setup(prior) if len(prior) else pd.DataFrame()
        if len(b):
            b = b[[not PC.graveyard_origin(ent.get(s)) for s in b.index]]
            b = b.sort_values(["c20", "n"], ascending=[False, False], kind="mergesort")
        out[d] = b
    return out


def eligible(b: pd.DataFrame, loose: bool = False) -> list[str]:
    if not len(b):
        return []
    ok = (b["n"] >= PC.MIN_TRADES) & ((b["avg_r"] > 0) if loose else (b["exbest_avg_r"] > 0))
    return list(b.index[ok])


def pick(b: pd.DataFrame, gated: set, n_top: int, n_res: int, loose: bool) -> tuple[list, list, int, int]:
    """(top members, reserved members, gated longs qualifying in total, gated longs already in the normal top)."""
    el = eligible(b)
    top = el[:n_top]
    if not n_res:
        return top, [], 0, 0
    q = [s for s in eligible(b, loose) if s in gated]
    res = [s for s in q if s not in top][:n_res]
    return top, res, len(q), sum(s in top for s in q)


# ------------------------------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--trades")
    ap.add_argument("--spy", default=str(ROOT / "research" / "repick_cadence_1218" / "spy_days.csv"))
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

    mods = config_modules()
    gk = {s: gate_kind(s, side.get(s, ""), mods) for s in sorted(set(lots["setup"]))}
    strict = {s for s, (k, _) in gk.items() if k == "index"}
    wide = strict | {s for s, (k, _) in gk.items() if k == "breadth"}

    scored = [d for d in dates if W2 <= d <= END]
    boards = nightly_boards(lots, scored, assign)
    V = {"V0 top10 (today)": (10, 0, False, strict), "V1 8 + 2 gated longs": (8, 2, False, strict),
         "V2 8 + 2 gated longs, looser bar (comparison only)": (8, 2, True, strict),
         "V3 9 + 1 gated long": (9, 1, False, strict),
         "V1b 8 + 2, breadth-up gates also count (sensitivity)": (8, 2, False, wide)}
    mem, resv, qual = {}, {}, {}
    for v, (nt, nr, loose, g) in V.items():
        mem[v], resv[v], qual[v] = {}, {}, {}
        for d in scored:
            top, res, nq, intop = pick(boards[d], g, nt, nr, loose)
            mem[v][d], resv[v][d], qual[v][d] = top + res, res, (nq, intop)
    # sanity: V0 must equal the cadence study's nightly pick
    rank = RC.ranked_lists(lots, scored, assign)
    assert all(mem["V0 top10 (today)"][d] == rank[d][:N] for d in scored), "V0 differs from the repick study's nightly"

    wins = {"W1 ARENA 12-02..12-18": [d for d in scored if d >= ARENA],
            "W2 11-19..12-18": scored, "W2 11-19..12-18 ex 11-25": [d for d in scored if d != BIG_DAY]}
    up = spy > 0
    rows, dly = [], []
    for wn, wd in wins.items():
        base = RC.daily(lots, mem["V0 top10 (today)"], wd)
        for v in V:
            dd = RC.daily(lots, mem[v], wd)
            s = RC.stats(dd, spy)
            m, tp, sm, need = RC.paired(dd["r"], base["r"])
            nq = [min(qual[v][d][0] - qual[v][d][1], V[v][1]) for d in wd]  # reserved seats actually filled
            rr = RC.daily(lots, resv[v], wd)
            # the seats the reservation displaced = V0 members not in this variant's group
            disp = {d: [s_ for s_ in mem["V0 top10 (today)"][d] if s_ not in mem[v][d]] for d in wd}
            dr = RC.daily(lots, disp, wd)
            upm = up.reindex(wd).fillna(False).to_numpy()
            s.update(engine=ENGINE, window=wn, variant=v, diff_vs_v0_sum=sm, diff_vs_v0_mean=m, diff_vs_v0_t=tp,
                     sessions_for_t2=need,
                     nights_0_filled=sum(x == 0 for x in nq), nights_1_filled=sum(x == 1 for x in nq),
                     nights_2_filled=sum(x == 2 for x in nq),
                     nights_gated_in_top=sum(qual[v][d][1] > 0 for d in wd),
                     reserved_r=float(rr["r"].sum()), reserved_trades=int(rr["trades"].sum()),
                     reserved_up_r=float(rr["r"][upm].sum()), reserved_down_r=float(rr["r"][~upm].sum()),
                     reserved_down_trades=int(rr["trades"][~upm].sum()),
                     displaced_r=float(dr["r"].sum()), displaced_up_r=float(dr["r"][upm].sum()),
                     displaced_down_r=float(dr["r"][~upm].sum()))
            rows.append(s)
            for d, x in dd.iterrows():
                dly.append({"window": wn, "variant": v, "date": d, "spy_950_close_pct": round(float(spy.get(d, np.nan)), 3),
                            "trades": int(x.trades), "r": round(float(x.r), 3),
                            "reserved": "|".join(resv[v][d]), "reserved_r": round(float(rr.at[d, "r"]), 3)})
    res = pd.DataFrame(rows)
    first = ["window", "variant", "engine", "sessions", "total_r", "avg_r", "trades", "green_pct", "median_day",
             "worst_day", "r_wo_best", "best_share", "day_t", "up_days", "up_r", "down_days", "down_r"]
    res = res[first + [c for c in res.columns if c not in first]]
    res.round(4).to_csv(HERE / "results.csv", index=False)
    pd.DataFrame(dly).to_csv(HERE / "daily.csv", index=False)

    # gated longs that ever sat in a reserved seat (per variant, whole W2 range)
    seat_rows = []
    for v in V:
        if not V[v][1]:
            continue
        sat = sorted({s for d in scored for s in resv[v][d]})
        for s in sat:
            ds = [d for d in scored if s in resv[v][d]]
            x = lots[(lots["setup"] == s) & lots["date"].isin(ds)]
            u = x["date"].map(lambda d: bool(up.get(d, False))).astype(bool).to_numpy()
            seat_rows.append({"variant": v, "setup": s, "gate": gk[s][0], "accounts": ",".join(sorted(set(x["account"]))),
                              "nights_in_seat": len(ds), "nights_since_arena": sum(d >= ARENA for d in ds),
                              "first_night": ds[0], "last_night": ds[-1], "trades": len(x), "r_in_seat": round(float(x["r"].sum()), 3),
                              "r_in_seat_arena": round(float(x[x["date"] >= ARENA]["r"].sum()), 3),
                              "up_day_r": round(float(x[u]["r"].sum()), 3), "down_day_r": round(float(x[~u]["r"].sum()), 3),
                              "down_day_trades": int((~u).sum()), "up_day_trades": int(u.sum()),
                              "active_days": int(x["date"].nunique())})
    pd.DataFrame(seat_rows).to_csv(HERE / "seats.csv", index=False)

    # gated-long universe with live record to 12-18 (for the notes; full record, not walk-forward)
    allb = PC.per_setup(lots)
    uni = []
    for s in sorted(wide):
        if s in allb.index:
            r = allb.loc[s]
            uni.append({"setup": s, "gate": gk[s][0], "evidence": gk[s][1], "n": int(r.n), "total_r": round(float(r.total_r), 2),
                        "avg_r": round(float(r.avg_r), 4), "exbest_avg_r": round(float(r.exbest_avg_r), 4) if pd.notna(r.exbest_avg_r) else None,
                        "c20": round(float(r.c20), 4),
                        "gy_origin": PC.graveyard_origin(((assign or {}).get("setups") or {}).get(s))})
    json.dump({"engine": ENGINE, "configs": len(V), "variants": list(V), "strict_gated_longs": len(strict),
               "breadth_gated_longs": len(wide) - len(strict), "universe": uni,
               "groups_1216_1221": {v: {d: mem[v][d] for d in scored if d >= "2026-12-16"} for v in V},
               "note": "Educational only — not financial advice."}, open(HERE / "gated.json", "w"), indent=1)

    cols = ["window", "variant", "total_r", "avg_r", "trades", "green_pct", "median_day", "worst_day", "r_wo_best",
            "best_share", "day_t", "up_r", "down_r", "diff_vs_v0_sum", "diff_vs_v0_t", "sessions_for_t2",
            "nights_0_filled", "nights_1_filled", "nights_2_filled", "reserved_r", "reserved_down_r", "displaced_down_r"]
    with pd.option_context("display.width", 300, "display.max_rows", 200, "display.max_columns", 40):
        print(res[cols].round(3).to_string(index=False))
        print(pd.DataFrame(seat_rows).to_string(index=False))
    print(f"configs {len(V)}; strict gated longs {len(strict)}, breadth-up gated longs {len(wide) - len(strict)}")
    print("Educational only — not financial advice.")


if __name__ == "__main__":
    main()
