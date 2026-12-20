"""COMP1219 D1: why Session replay trades differ from live (read-only diagnosis of the 12-18 weekly run).

    python research/composite_1219/replay_diag.py --run RUN_DIR --live-dir JOURNAL_DIR --out research/composite_1219

Every unmatched live lot ("missing" in replay) and every extra replay lot is classed by the OTHER side's signal status at
the same day / setup / symbol / side / decision minute (research/replay_cal/score.py matching, unchanged).
Educational only - not financial advice."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("rcs", ROOT / "research" / "replay_cal" / "score.py")
rcs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rcs)

ACCTS = ["primary", "testing", "testing2", "gen", "livelab", "explore1", "testingd", "testinge", "testingf"]
NAMES = {"primary": "Testing H", "testing": "Testing G", "testing2": "Testing A", "explore1": "Testing B",
         "livelab": "Testing C", "testingd": "Testing D", "testinge": "Testing E", "testingf": "Testing F", "gen": "Setup Generator"}


def bucket(cat: str) -> str:
    c = cat.lower()
    for key, name in (("daily loss limit", "per-setup -2R latch (open/closed)"), ("halted", "account halt"),
                      ("max positions", "max positions per setup / slots"), ("lot cap", "max positions per setup / slots"),
                      ("slots", "max positions per setup / slots"), ("buying power", "buying power"),
                      ("burst", "burst brake"), ("shortable", "shortability (ETB)"), ("spread", "spread / quote at decision"),
                      ("cost filter", "cost filter (quote-based)"), ("price below", "price filter"),
                      ("opposite side", "opposite side held"), ("refire", "refire/cooldown"), ("cooldown", "refire/cooldown"),
                      ("submitted:ok", "other side traded")):
        if key in c:
            return name
    return "other: " + cat


def classify(L, R, pairs, LS, RS, acct):
    """Return rows for unmatched live lots (missing) and unmatched replay lots (extra)."""
    mi = {i for i, _ in pairs}
    mj = {j for _, j in pairs}

    def index(S):
        ix = {}
        for r in S.itertuples():
            ix.setdefault((r.day, r.setup, r.symbol, r.side), []).append((r.min, r.cat))
        return ix
    ixL, ixR = index(LS), index(RS)
    out = []
    for kind, X, used, other in (("missing", L, mi, ixR), ("extra", R, mj, ixL)):
        for i, x in enumerate(X.itertuples()):
            if i in used:
                continue
            cands = other.get((x.day, x.setup, x.symbol, x.side), [])
            same = [c for m, c in cands if m is not None and x.min is not None and not pd.isna(m) and int(m) == int(x.min)]
            near = [(abs(int(m) - int(x.min)), c) for m, c in cands
                    if m is not None and x.min is not None and not pd.isna(m) and abs(int(m) - int(x.min)) <= 5]
            if same:
                why = bucket(same[0])
            elif near:
                why = "decision minute differs (1-5 min)"
            elif cands:
                why = "signal at a different time of day (> 5 min)"
            else:
                why = "no signal for this symbol that day (scan / data / universe)"
            out.append(dict(account=acct, kind=kind, day=x.day, setup=x.setup, symbol=x.symbol, side=x.side, r=x.r, why=why,
                            cat=same[0] if same else ""))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--live-dir", required=True)
    ap.add_argument("--dates", default="2026-11-17..2026-12-18")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    lo, hi = a.dates.split("..")
    days = [str(d) for d in rcs.store.sessions(lo, hi)]
    rows, tot = [], []
    for acct in ACCTS:
        db = Path(a.live_dir) / ("mcf-data.db" if acct == "primary" else f"mcf-data-{acct}.db")
        rs, rt, have = rcs.load_run(Path(a.run), acct, days)
        ls, ltr = rcs.load_live(db, have)
        L, R = rcs.lots(ltr), rcs.lots(rt)
        pairs = rcs.match(L, R, 0)
        rows += classify(L, R, pairs, rcs.sig_rows(ls), rcs.sig_rows(rs), acct)
        tot.append(dict(account=acct, name=NAMES[acct], live=len(L), replay=len(R), matched=len(pairs)))
        print(acct, len(L), len(R), len(pairs), flush=True)
    D = pd.DataFrame(rows)
    T = pd.DataFrame(tot)
    D.to_csv(Path(a.out) / "replay_unmatched.csv", index=False, float_format="%.4f")
    piv = D.pivot_table(index="why", columns="kind", values="r", aggfunc="size", fill_value=0)
    piv["total"] = piv.sum(1)
    piv = piv.sort_values("total", ascending=False)
    rsum = D.pivot_table(index="why", columns="kind", values="r", aggfunc="sum", fill_value=0).add_suffix("_R")
    piv = piv.join(rsum)
    piv.to_csv(Path(a.out) / "replay_causes.csv", float_format="%.2f")
    acc = D.pivot_table(index="account", columns=["kind", "why"], values="r", aggfunc="size", fill_value=0)
    acc.to_csv(Path(a.out) / "replay_causes_by_account.csv")
    T.to_csv(Path(a.out) / "replay_totals.csv", index=False)
    print(T.to_string())
    print(piv.to_string())
    print(json.dumps({"latch_setups_top": D[D.why.str.contains("latch")].groupby("setup").size().nlargest(10).to_dict()}, indent=1))


if __name__ == "__main__":
    main()
