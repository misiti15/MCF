"""Part 2: enabled Graveyard setups with >= 25 traded sessions of Live record, ranked by total R after costs (LR8).
Whole live record = every account's journal (run kind paper), identical signals once; Graveyard-period record next to it.
Usage: python gy_rank.py CODE_ROOT lots.parquet OUT.json. Educational only - not financial advice."""
import sys, json, yaml
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from live_stats import rec
ROOT, LOTS, OUT = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
MIN_S = 25
gy = yaml.safe_load(open(ROOT / "config/account_graveyard.yaml"))
st = gy.get("strategies", {})
en = {k: v for k, v in st.items() if isinstance(v, dict) and v.get("enabled", False) and not v.get("archived") and not v.get("retired")}
t = pd.read_parquet(LOTS)
allr = t.drop_duplicates(["strategy", "symbol", "date", "entry_et"])
rows = []
for s in en:
    a = rec(allr[allr.strategy == s]); g = rec(t[(t.strategy == s) & (t.account == "graveyard")])
    if not a["n"]:
        continue
    r3 = dict(sessions20=a["days"] >= 20, trades150=a["n"] >= 150, wo_le_m010=(a["wo_best"] is not None and a["wo_best"] <= -0.10), last10_le0=a["last10"] <= 0)
    big = [x for x in a["big_days"]]
    compass = dict(trades_per_session=round(a["n"] / a["days"], 1), big_days=big, big_sum=round(sum(v for _, v in big), 1),
                   qualifies=bool(a["n"] / a["days"] >= 15 and len(big) >= 3 and sum(v for _, v in big) >= 40))
    rows.append(dict(setup=s, all=a, gy=g, retire_r3=r3, retire_r3_all=all(r3.values()), compass=compass,
                     accounts=sorted(t[t.strategy == s].account.unique())))
elig = sorted([r for r in rows if r["all"]["days"] >= MIN_S], key=lambda r: r["all"]["total"])
elig_gy = sorted([r for r in rows if r["gy"].get("n") and r["gy"]["days"] >= MIN_S], key=lambda r: r["gy"]["total"])
json.dump(dict(enabled=len(en), with_trades=len(rows), eligible_whole=[r for r in elig], eligible_gy_period=[r["setup"] for r in elig_gy],
               all=rows), open(OUT, "w"), indent=1, default=str)
print("enabled", len(en), "with trades", len(rows), "eligible whole-record", len(elig), "eligible GY-period", len(elig_gy))
f = "{:<62} {:>3} {:>5} {:>8} {:>7} {:>7} {:>6} {:>7} {:>7} {:>5} | GY {:>3} {:>5} {:>8} {:>7} {} {}"
print(f.format("setup", "ses", "n", "totR", "avg", "wo", "t", "wo2", "last10", "bst%", "ses", "n", "totR", "last10", "R3", "compass"))
for r in elig:
    a, g = r["all"], r["gy"]
    print(f.format(r["setup"][:62], a["days"], a["n"], a["total"], a["avg"], a["wo_best"], a["day_t"], a["wo_top2"], a["last10"], str(a["best_share"]),
                   g.get("days", 0), g.get("n", 0), g.get("total", 0), g.get("last10", 0), "R3" if r["retire_r3_all"] else "-", "CMP" if r["compass"]["qualifies"] else "-"))
print("GY-period order:", [(r["setup"][:40], r["gy"]["days"], r["gy"]["total"]) for r in elig_gy[:8]])
