"""Round 6 verdicts (PREREG section 4): T3 finalist list from cards_*_T3.json, then BENCH PASS from books (T3, T2, X).
    python verdict6.py finalists OUT TAG          python verdict6.py bench OUT TAG ids.json
Educational only - not financial advice."""
import json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round4_1204"))
import r4lib as L4  # noqa: E402
SESS = {"T3": 503, "T2": 427, "X": 426}


def finalists(out, tag):
    c = json.load(open(out / f"cards_{tag}_T3.json"))
    rows = []
    for v, cc in c.items():
        t = cc.get("T3", {})
        fin = (t.get("gross") or -9) >= 0.15 and (t.get("avg") or -9) > 0 and t.get("n", 0) >= 50
        rows.append((v, t.get("n"), t.get("trades_per_session"), t.get("avg"), t.get("lr8"), t.get("gross"), t.get("wo_best"),
                     t.get("best_share"), t.get("day_t"), t.get("green_days"), t.get("median_day"), "FINALIST" if fin else ""))
    df = pd.DataFrame(rows, columns="var n tps liveL lr8 gross wo_best best_share day_t green median_day flag".split())
    print(df.sort_values("gross", ascending=False).to_string(index=False))
    return df


def bench(out, tag, ids):
    bk = {w: pickle.load(open(out / f"books_{tag}_{w}.pkl", "rb")) for w in ("T3", "T2", "X") if (out / f"books_{tag}_{w}.pkl").exists()}
    res = {}
    for v in ids:
        o = {}
        trades = []
        for w, b in bk.items():
            if v not in b:
                o[w] = dict(n=0); continue
            x = b[v]["L"]; y = b[v]["8"]
            if w == "X":
                d = x.date.astype(str)
                x = x[((d >= "2024-10-01") & (d <= "2024-10-31")) | ((d >= "2025-03-01") & (d <= "2026-10-08"))]
            st = L4.dstats(x.rl.to_numpy(float), x.date.astype(str).to_numpy())
            if len(x):
                st["lr8"] = round(float(y.r8.mean()), 4); st["gross"] = round(float(x.rg.mean()), 4)
                st["median_day"] = round(float(x.groupby("date").rl.sum().median()), 3)
                st["tps"] = round(len(x) / SESS[w], 3)
            o[w] = st
            if w in ("T3", "T2"):
                trades.append(x[["date", "rl"]])
        P = pd.concat(trades) if trades else pd.DataFrame(columns=["date", "rl"])
        o["POOL"] = L4.dstats(P.rl.to_numpy(float), P.date.astype(str).to_numpy())
        o["POOL"]["tps"] = round(len(P) / (SESS["T3"] + SESS["T2"]), 3)
        g = lambda w, k, d=-9: (o.get(w) or {}).get(k, d) if (o.get(w) or {}).get(k) is not None else d
        checks = {
            "liveL_T3>0": g("T3", "avg") > 0, "liveL_T2>0": g("T2", "avg") > 0,
            "wo_best_T3>0": g("T3", "wo_best") > 0, "wo_best_T2>0": g("T2", "wo_best") > 0,
            "best_share_T3<0.5": 0 < g("T3", "best_share", 9) < 0.5, "best_share_T2<0.5": 0 < g("T2", "best_share", 9) < 0.5,
            "pool_day_t>=2": g("POOL", "day_t") >= 2.0, "X_avg>=0": g("X", "avg") >= 0, "tps>=0.1": g("POOL", "tps") >= 0.1}
        o["checks"] = checks
        o["verdict"] = "BENCH PASS" if all(checks.values()) else "FAIL: " + ", ".join(k for k, ok in checks.items() if not ok)
        res[v] = o
        print(v, o["verdict"])
        for w in ("T3", "T2", "X", "POOL"):
            s = o.get(w, {})
            print("   ", w, {k: s.get(k) for k in ("n", "tps", "avg", "lr8", "gross", "wo_best", "best_share", "day_t", "green_days", "median_day")})
    json.dump(res, open(out / f"bench_{tag}.json", "w"), indent=1, default=str)
    return res


if __name__ == "__main__":
    mode, out, tag = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    if mode == "finalists":
        finalists(out, tag)
    else:
        bench(out, tag, json.load(open(sys.argv[4])))
