"""Round 6 census summary: every config's T3 line (+ per-year LIVE-L), finalists' T2 / 2024-26 lines and BENCH checks.
    python summ6.py OUT  -> OUT/census_all.json + printed table. Educational only - not financial advice."""
import glob, json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round4_1204"))
import r4lib as L4  # noqa: E402
out = Path(sys.argv[1])
rows = {}
for p in sorted(glob.glob(str(out / "books_*_T3.pkl"))):
    b = pickle.load(open(p, "rb"))
    for v, bk in b.items():
        x = bk["L"]
        if not len(x):
            rows[v] = {"T3": {"n": 0}}; continue
        st = L4.dstats(x.rl.to_numpy(float), x.date.astype(str).to_numpy())
        st["lr8"] = round(float(bk["8"].r8.mean()), 4); st["gross"] = round(float(x.rg.mean()), 4)
        st["tps"] = round(len(x) / 503, 3); st["median_day"] = round(float(x.groupby("date").rl.sum().median()), 3)
        st["by_year"] = {y: round(float(g.mean()), 4) for y, g in x.groupby(x.date.str[:4]).rl}
        rows[v] = {"T3": st}
SES = {"T2": 427, "FIT": 170, "CHECK": 256}
for w in ("T2", "X"):
    for p in sorted(glob.glob(str(out / f"books_*_{w}.pkl"))):
        b = pickle.load(open(p, "rb"))
        for v, bk in b.items():
            x = bk["L"]; y = bk["8"]
            parts = {"T2": x} if w == "T2" else {"FIT": x[(x.date <= "2025-09-30")], "CHECK": x[(x.date >= "2025-10-01") & (x.date <= "2026-10-08")]}
            parts8 = {"T2": y} if w == "T2" else {"FIT": y[(y.date <= "2025-09-30")], "CHECK": y[(y.date >= "2025-10-01") & (y.date <= "2026-10-08")]}
            if w == "X":
                xx = x[x.date <= "2026-10-08"]; parts["X"] = xx; parts8["X"] = y[y.date <= "2026-10-08"]
            for k, xx in parts.items():
                if not len(xx):
                    rows.setdefault(v, {})[k] = {"n": 0}; continue
                st = L4.dstats(xx.rl.to_numpy(float), xx.date.astype(str).to_numpy())
                st["lr8"] = round(float(parts8[k].r8.mean()), 4) if len(parts8[k]) else None
                st["gross"] = round(float(xx.rg.mean()), 4); st["median_day"] = round(float(xx.groupby("date").rl.sum().median()), 3)
                st["tps"] = round(len(xx) / SES.get(k, 426), 3)
                rows.setdefault(v, {})[k] = st
for v, r in rows.items():
    if "T2" in r and r["T2"].get("n"):
        t3 = books = None
        P = []
        for w in ("T3", "T2"):
            for p in glob.glob(str(out / f"books_*_{w}.pkl")):
                b = pickle.load(open(p, "rb"))
                if v in b:
                    P.append(b[v]["L"][["date", "rl"]]); break
        P = pd.concat(P)
        r["POOL"] = L4.dstats(P.rl.to_numpy(float), P.date.astype(str).to_numpy()); r["POOL"]["tps"] = round(len(P) / 930, 3)
json.dump(rows, open(out / "census_all.json", "w"), indent=1, default=str)
for v, r in rows.items():
    t = r["T3"]
    print(f"{v:28s} T3 n={t.get('n')} tps={t.get('tps')} L={t.get('avg')} 8={t.get('lr8')} g={t.get('gross')} wo={t.get('wo_best')} bs={t.get('best_share')} t={t.get('day_t')} grn={t.get('green_days')} med={t.get('median_day')} yr={t.get('by_year')}")
    for k in ("T2", "FIT", "CHECK", "X", "POOL"):
        if k in r:
            s = r[k]; print(f"{'':28s} {k} n={s.get('n')} L={s.get('avg')} 8={s.get('lr8')} g={s.get('gross')} wo={s.get('wo_best')} bs={s.get('best_share')} t={s.get('day_t')} grn={s.get('green_days')} med={s.get('median_day')}")
