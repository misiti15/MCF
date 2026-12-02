"""swing1202-L22: shorts after a QQQ morning-low reclaim vs the same setups' 11:00-12:55 shorts on other days. ONE pre-registered
config (research/bdi/1202/L22_PREREG.md + hypotheses.jsonl row swing1202-L22, pushed in cf72d95631 before this ran); lineage 5,
bar t_required(5) = 1.79. Lab lists bt_lab1104 (production-cost r), context qqq_fo. Locked block never read (asserted).
Usage: python l22_bt.py -> l22_bt_out.txt. Educational only - not financial advice."""
import re, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT / "research" / "history2y"))
import lib  # noqa: E402
BT = ROOT / "research/history2y/data/bt_lab1104"; CX = ROOT / "research/history2y/data/context"; HERE = Path(__file__).resolve().parent
LK = ("2024-11-01", "2025-02-28"); BAR = 1.794
fam = lambda s: re.sub(r"\d.*", "", s).split("-")[0]
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)
T, C = [], []
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    f = BT / f"sig_{m}.parquet"
    if f.exists():
        x = pd.read_parquet(f, columns=["setup", "side", "symbol", "date", "tod", "r"]); x = x[(x.side == -1) & x.tod.between(1100, 1255)]
        x["date"] = x.date.astype(str); T.append(x)
    c = pd.read_parquet(CX / f"month={m}.parquet", columns=["date", "tod", "qqq_fo"]); c["date"] = c.date.astype(str); C.append(c)
T = pd.concat(T, ignore_index=True).dropna(subset=["r"]); C = pd.concat(C, ignore_index=True)
assert not T.date.between(*LK).any() and not C.date.between(*LK).any()
mo = C[C.tod.between(950, 1055)].groupby("date").qqq_fo.min().rename("lo")
T = T.merge(mo, left_on="date", right_index=True, how="left").merge(C, on=["date", "tod"], how="left")
T["turn"] = T.lo <= -0.50
T["A"] = T.turn & (T.qqq_fo >= T.lo / 2)
T["split"] = np.where(T.date <= "2025-12-31", "TRAIN", np.where(T.date <= "2026-10-05", "VALID", "LATE"))
B = T[~T.turn]
bm = B.groupby(["split", "setup"]).r.mean().rename("bm")
T = T.merge(bm, left_on=["split", "setup"], right_index=True, how="left")
A = T[T.A & T.bm.notna()].copy(); A["ex"] = A.r - A.bm; A["fam"] = A.setup.map(fam)
p(f"swing1202-L22 | configs 1 (lineage 5) | bar t {BAR} | lab shorts 11:00-12:55: {len(T)} ({T.setup.nunique()} setups); "
  f"TURN days {T[T.turn].date.nunique()} of {T.date.nunique()}; class A {len(A)} ({len(A) / len(T):.1%} of shorts)")
res = {}
for sp in ("TRAIN", "VALID", "LATE"):
    a = A[A.split == sp]
    if a.empty: p(sp, "no class-A lots"); continue
    g = a.groupby("date").ex.sum(); n = a.groupby("date").size(); mu = a.ex.mean()
    se = np.sqrt(((g - n * mu) ** 2).sum()) / len(a); t = mu / se if se > 0 else np.nan
    gain = -g                                                     # remedy: skip class A -> day gain = -sum excess
    b = gain.idxmax(); wob = gain.sum() - gain[b]
    res[sp] = dict(n=len(a), days=g.size, ex=mu, t=t, a_avg=a.r.mean(), b_avg=a.bm.mean(), gain=gain.sum(), wob=wob,
                   best_share=gain[b] / gain.sum() if gain.sum() > 0 else np.nan, better_days=(gain > 0).mean())
    r = res[sp]
    p(f"{sp:5s} A n {r['n']} on {r['days']} TURN days: A avg r {r['a_avg']:+.3f} vs setups' B mean {r['b_avg']:+.3f} -> excess {r['ex']:+.4f}R "
      f"(day-clustered t {r['t']:+.2f}); skip-A remedy {r['gain']:+.1f}R, w/o best day {r['wob']:+.1f}R, best-day share {r['best_share']:.0%}, "
      f"days better {r['better_days']:.0%}")
V = A[A.split == "VALID"]
fs = V.groupby("fam").ex.agg(["size", "mean", "sum"])
p("VALID by family (skip-A gain = -sum excess): " + "; ".join(f"{k} n {int(v['size'])} ex {v['mean']:+.3f} gain {-v['sum']:+.1f}R" for k, v in fs.sort_values("sum").iterrows()))
ss = V.groupby("setup").ex.agg(["size", "sum"]); ss = ss[ss["size"] >= 20]
imp, wor = ss[ss["sum"] < 0], ss[ss["sum"] > 0]
p(f"VALID setups with >= 20 A lots: {len(ss)}; skipping A improves {len(imp)} (+{-imp['sum'].sum():.1f}R) and worsens {len(wor)} (-{wor['sum'].sum():.1f}R)")
p("  worst 5 for the remedy: " + "; ".join(f"{k} {-v:+.1f}R" for k, v in wor["sum"].sort_values(ascending=False).head(5).items()))
p("  best 5 for the remedy: " + "; ".join(f"{k} {-v:+.1f}R" for k, v in imp["sum"].sort_values().head(5).items()))
v, tr = res.get("VALID", {}), res.get("TRAIN", {})
ok = bool(v and v["ex"] <= -0.05 and v["t"] <= -BAR and tr.get("ex", 1) < 0 and v["wob"] > 0 and v["days"] >= 15)
p(f"PASS {ok} (VALID excess {v.get('ex', np.nan):+.4f} <= -0.05 and t {v.get('t', np.nan):+.2f} <= -{BAR}; TRAIN excess {tr.get('ex', np.nan):+.4f} < 0; "
  f"VALID remedy w/o best day {v.get('wob', np.nan):+.1f}R > 0; VALID TURN days {v.get('days')} >= 15)")
p("Educational only - not financial advice.")
(HERE / "l22_bt_out.txt").write_text("\n".join(out) + "\n")
