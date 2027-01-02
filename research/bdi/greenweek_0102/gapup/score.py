"""GW9 gapup - step 3: score GUF1 / GUP1 exactly as PREREG.md (pushed in ac2fdc8552 before this ran). Engine: E2 2-year screen
(lab frames, t1s1, mcf.research.gates.prod_r production + time-of-day costs, one trade per symbol-day). 2 configs.
Usage: python score.py <scratch> -> score_out.txt, trades_gapup.csv.gz. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import pyarrow.dataset as ds
ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research/history2y"))
import lib
from mcf.research.gates import prod_r, t_required, SLIP_PS
from mcf.analytics.robust import day_t, wo_top_days
from build import EXCL
S = Path(sys.argv[1]); HERE = Path(__file__).resolve().parent; BAR = t_required(16); BAR2 = t_required(304)
ETB = set(pd.read_csv(ROOT / "data/universe.csv").query("easy_to_borrow == True").symbol)
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)
cols = ["symbol", "date", "tod", "close", "gap", "fromOpen", "atr_d", "adv20", "r_long_t1s1", "win_long_t1s1", "r_short_t1s1", "win_short_t1s1"]
T, RND = [], []
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    f = ds.dataset(str(lib.DATA / "frames" / f"month={m}"), format="parquet").to_table(columns=cols, filter=(ds.field("tod") <= 1030)).to_pandas()
    f["symbol"] = f.symbol.astype(str); f["date"] = pd.to_datetime(f.date).dt.strftime("%Y-%m-%d"); assert not f.date.between(*lib.LOCKED).any()
    sg = f[(f.symbol == "SPY") & (f.tod == 950)].set_index("date").gap
    f = f[~f.symbol.isin(EXCL) & (f.adv20 >= 95e6) & (f.close >= 5) & (f.atr_d > 0)].sort_values(["symbol", "date", "tod"])
    f["spy_gap"] = f.date.map(sg); f = f.dropna(subset=["spy_gap"])
    for side in ("long", "short"):
        ok = np.isfinite(f[f"r_{side}_t1s1"].to_numpy(float))
        f[f"net_{side}"] = np.where(ok, prod_r(f[f"r_{side}_t1s1"].to_numpy(float), f[f"win_{side}_t1s1"].to_numpy(float), f.close.to_numpy(float),
                                                f.atr_d.to_numpy(float), "t1s1", tod=f.tod.to_numpy(float)), np.nan)
    RND.append(f.groupby(["date", "tod"])[["net_long", "net_short"]].mean().reset_index())
    a = f[(f.gap > 4.0) & (f.gap <= 50) & (f.fromOpen >= 0.25) & f.net_short.notna()].drop_duplicates(["symbol", "date"]).assign(cand="GUF1", side="short")
    a["r"] = a.net_short; a["gross"] = a.r_short_t1s1 + 2 * SLIP_PS / (0.25 * a.atr_d)
    b = f[(f.tod == 950) & f.gap.between(0.3, 4.0) & f.fromOpen.between(-1.0, -0.25) & f.net_long.notna()].assign(cand="GUP1", side="long")
    b["r"] = b.net_long; b["gross"] = b.r_long_t1s1 + 2 * SLIP_PS / (0.25 * b.atr_d)
    T += [a, b]; print(m, len(a), len(b), flush=True)
T = pd.concat(T, ignore_index=True); RND = pd.concat(RND, ignore_index=True)
T = T.merge(RND, on=["date", "tod"], how="left"); T["rnd"] = np.where(T.side == "long", T.net_long_y, T.net_short_y); T["ex"] = T.r - T.rnd
T["r65"] = T.gross - 6.5e-4 * T.close / (0.25 * T.atr_d)                      # cost sensitivity: 6.5 bp round trip (reported only)
T["grp"] = np.where(T.spy_gap >= 0.30, "RULE", "CTRL")
T["split"] = np.where(T.date <= "2025-12-31", "TRAIN", np.where(T.date <= "2026-10-05", "VALID", "LATE"))
T[["cand", "grp", "split", "date", "symbol", "tod", "side", "gap", "fromOpen", "spy_gap", "r", "gross", "r65", "rnd"]].round(4).to_csv(HERE / "trades_gapup.csv.gz", index=False)
def st(x):
    if len(x) < 3: return dict(n=len(x))
    g = x.groupby("date").r.agg(["size", "sum", "mean"]); tot = g["sum"].sum(); b = g["sum"].idxmax()
    days = {d: [int(r["size"]), float(r["sum"])] for d, r in g.iterrows()}
    ex = x.groupby("date").ex.mean()
    return dict(n=len(x), days=len(g), avg=round(x.r.mean(), 4), day_t=round(day_t(g["mean"]), 2), wo_best=round((tot - g.loc[b, "sum"]) / max(1, len(x) - g.loc[b, "size"]), 4),
                best_share=round(g.loc[b, "sum"] / tot, 2) if tot > 0 else None, wo_top2=round(wo_top_days(days, 2) or np.nan, 4), gross=round(x.gross.mean(), 4),
                r_6p5bp=round(x.r65.mean(), 4), win=round((x.r > 0).mean(), 3), green_days=round((g["sum"] > 0).mean(), 2), per_day=round(len(x) / len(g), 1),
                vs_random=round(x.ex.mean(), 4), vs_random_day_t=round(day_t(ex), 2))
p(f"GW9 gapup | E2 2-year screen (lab frames t1s1, production + TOD costs) | configs scored 2 (lineage 16, bar t {BAR:.2f}; with the 288 TRAIN cells {BAR2:.2f})")
res = {}
for c in ("GUF1", "GUP1"):
    p(f"\n===== {c}")
    for grp in ("RULE", "CTRL"):
        for sp in ("TRAIN", "VALID", "LATE"):
            s = st(T[(T.cand == c) & (T.grp == grp) & (T.split == sp)]); res[(c, grp, sp)] = s; p(f"{grp} {sp:5s} {s}")
    if c == "GUF1":
        for sp in ("TRAIN", "VALID", "LATE"):
            p(f"RULE {sp:5s} easy-to-borrow only (snapshot, not point-in-time) {st(T[(T.cand == c) & (T.grp == 'RULE') & (T.split == sp) & T.symbol.isin(ETB)])}")
    v, tr, cv = res[(c, "RULE", "VALID")], res[(c, "RULE", "TRAIN")], res[(c, "CTRL", "VALID")]
    chk = {"VALID avg > 0": v["avg"] > 0, f"VALID day t >= {BAR:.2f}": v["day_t"] >= BAR, "TRAIN avg > 0": tr["avg"] > 0, "VALID w/o best > 0": v["wo_best"] > 0,
           "VALID w/o top2 > 0": v["wo_top2"] > 0, "best day < 50%": v["best_share"] is not None and v["best_share"] < 0.5,
           "RULE - CTRL >= +0.03": v["avg"] - cv["avg"] >= 0.03, "vs random > 0, t >= 2": v["vs_random"] > 0 and v["vs_random_day_t"] >= 2.0, ">= 30 VALID sessions": v["days"] >= 30}
    ok = all(chk.values()); prom = (not ok) and v["avg"] > 0 and v["wo_best"] > 0 and v["avg"] > cv["avg"] and v["vs_random"] > 0
    p(f"checks: {chk}"); p(f"RULE - CTRL on VALID {v['avg'] - cv['avg']:+.4f}R | VERDICT {c}: {'PASS' if ok else 'PROMISING' if prom else 'FAIL'}")
    V = T[(T.cand == c) & (T.grp == "RULE") & (T.split == "VALID")]
    d = V.groupby("date").r.agg(["size", "sum"]).sort_values("sum")
    p(f"VALID worst 3 sessions {d.head(3).round(1).to_dict('index')} | best 3 {d.tail(3).round(1).to_dict('index')}")
p("\nEducational only - not financial advice.")
(HERE / "score_out.txt").write_text("\n".join(out) + "\n")
