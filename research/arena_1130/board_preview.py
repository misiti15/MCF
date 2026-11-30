"""ARENA-1130 part 4: preview of the proposed "true metrics" columns for the top 20 setups by live total R since
start (all non-Graveyard accounts, run_id=1, closed lots to 2026-11-27, LR8 R after costs, identical signals once).
Pile-up day = PILEUP-1130 rule (> 20 lots AND > 3x the setup's median lots per traded day); C10 = PILEUP-1130 rank
(first 10 lots per setup-day, avg R x n/(n+20)). Columns: trades, sessions, total R, avg R, R per setup-day, avg R w/o best day, best-day share / `1 day`, pile-up
days and R without them, R under a journal-computed -2R closed per-setup latch ("as Primary would book it"), day t,
rule regimes the record spans (ledger effective dates). Research only. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
t = pd.read_pickle(sys.argv[1])
t = t[(t["account"] != "graveyard") & (t["date"] <= "2026-11-27")]
REGIMES = [("2026-10-23", "ST-A: no per-setup stop in Testing 1/2 + Gen"), ("2026-10-29", "Primary -2R latch / testing cost filter"),
           ("2026-11-12", "LR8 costs, halt 300R in testing, account restructure"), ("2026-11-17", "TSZ1 half lots in Testing A-F"),
           ("2026-11-19", "Epoch 1 / C3-ROT"), ("2026-11-23", "BRAKE-BURST 30/10min"), ("2026-11-27", "GYH / ROT-B3")]


def latched(g, L=2.0):
    keep = []
    for (_, _), d in g.sort_values("et").groupby(["account", "date"]):
        kx, kr = [], []
        for _, r in d.iterrows():
            if sum(x for e, x in zip(kx, kr) if e <= r["et"]) <= -L:
                continue
            kx.append(r["xt"]); kr.append(r["r"]); keep.append(r["r"])
    return float(np.sum(keep)), len(keep)


rows = []
tot = t.groupby("strategy")["r"].sum().sort_values(ascending=False)
for s in tot.index[:20]:
    g = t[t["strategy"] == s]
    sd = g.groupby("date").agg(n=("r", "size"), R=("r", "sum"))
    med = sd["n"].median()
    pile = (sd["n"] > 3 * med) & (sd["n"] > 20)          # PILEUP-1130 rule: > 20 lots AND > 3x the median
    n, R = len(g), float(g["r"].sum())
    b = sd["R"].idxmax()
    lr, ln = latched(g)
    tday = sd["R"].mean() / (sd["R"].std(ddof=1) / np.sqrt(len(sd))) if len(sd) > 2 else None
    first = g["date"].min()
    c10 = g.sort_values("et").groupby("date").head(10)["r"]
    c10s = float(c10.mean() * len(c10) / (len(c10) + 20))
    rows.append({"setup": s, "accounts": ",".join(sorted(g["account"].unique())), "trades": n, "sessions": len(sd),
                 "total_r": round(R, 1), "avg_r": round(R / n, 3), "r_per_setup_day": round(R / len(sd), 2),
                 "avg_r_wo_best_day": round((R - sd.loc[b, "R"]) / (n - sd.loc[b, "n"]), 3) if n > sd.loc[b, "n"] else None,
                 "best_day_share": round(sd.loc[b, "R"] / R, 2) if R > 0 else None, "one_day": bool(R > 0 and sd.loc[b, "R"] / R >= 0.5),
                 "pileup_days": int(pile.sum()), "pileup_lot_share": round(float(sd.loc[pile, "n"].sum() / n), 2),
                 "flaw_score_r": round(float(sd.loc[pile, "R"].sum()), 1), "piles_up": bool(pile.sum() >= 2 or sd.loc[pile, "n"].sum() / n >= 0.5),
                 "c10_score": round(c10s, 3), "r_wo_pileup": round(float(sd.loc[~pile, "R"].sum()), 1),
                 "r_latched_2r": round(lr, 1), "lots_latched_out": n - ln, "day_t": None if tday is None else round(float(tday), 2),
                 "first": first, "regimes_spanned": sum(1 for d, _ in REGIMES if first < d <= "2026-11-27")})
df = pd.DataFrame(rows)
allc10 = {}
for s_, g in t.groupby("strategy"):
    c = g.sort_values("et").groupby("date").head(10)["r"]
    if len(g) >= 20:
        allc10[s_] = c.mean() * len(c) / (len(c) + 20)
rk = pd.Series(allc10).rank(ascending=False)
df["c10_rank_of_ge20"] = [int(rk[s_]) if s_ in rk else None for s_ in df["setup"]]
out = ROOT / "research" / "arena_1130" / "out"
df.to_csv(out / "board_preview_top20.csv", index=False)
summ = {"n": len(df), "one_day": int(df["one_day"].sum()), "r_wo_pileup_le0": int((df["r_wo_pileup"] <= 0).sum()),
        "wo_best_day_gt0": int((df["avg_r_wo_best_day"] > 0).sum()), "latched_higher": int((df["r_latched_2r"] > df["total_r"]).sum()),
        "piles_up": int(df["piles_up"].sum()), "c10_top20_stay": int((df["c10_rank_of_ge20"] <= 20).sum()), "regimes_median": float(df["regimes_spanned"].median()), "regimes": REGIMES}
(out / "board_preview_summary.json").write_text(json.dumps(summ, indent=1))
pd.set_option("display.width", 250)
print(df.drop(columns=["accounts"]).to_string())
print(summ)
