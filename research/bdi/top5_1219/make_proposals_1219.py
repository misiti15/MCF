"""top5_1219: one parked backlog line per scored setup (tag top5-tune), listing the knobs that beat the parent on both
clean windows. Backlog gate (mcf/research/backlog.py, pre-declared): finalist needs train (T3) and valid (T2) exp R > 0
after costs, valid n >= 30, valid day t >= 1.5 - no row meets it, so every line is `parked` (PARK1). Appends to
research/backlog.jsonl and writes backlog_proposals.jsonl. Educational only - not financial advice."""
import json
from pathlib import Path
import pandas as pd
H = Path(__file__).resolve().parent; ROOT = H.parents[2]
KN = {"K01": "stop x0.75", "K02": "target x0.75 / trail 1R (no-target setup)", "K03": "time stop 30 min if best < +0.25R",
      "K04": "time stop 60 min if best < +0.25R", "K05": "window first half", "K06": "window second half", "K07": "skip price < $20",
      "K08": "SPY side", "K09": "ADV x1.2", "K10": "skip leveraged ETFs", "K11": "re-entry rule", "K12": "live loser-pattern skip"}
r = pd.read_csv(H / "results.csv"); out = []
ids = {json.loads(l).get("id") for l in open(ROOT / "research/backlog.jsonl") if l.strip()}
for p, g in r.groupby("setup", sort=False):
    P = g[g.cfg == "P00"].iloc[0]; b = g[(g.cfg != "P00") & g.beats_both]; k = len(g) - 1
    finalist = g[(g.cfg != "P00") & (g.T3_avg > 0) & (g.T2_avg > 0) & (g.T2_n >= 30) & (g.T2_t >= 1.5)]
    best = g[g.cfg != "P00"].sort_values("pooled_avg").iloc[-1]
    e = {"added": "2026-12-19", "source": "BDI top-5 execution tune 2026-12-19 (weekly, lean) (research/bdi/top5_1219/NOTES.md)",
         "module": None, "variant": None, "id": f"top5-1219-{p}-exec",
         "title": f"{p}: {k} one-knob execution variants on the clean windows T3 (2021-22, train) + T2 (2023-24-09, valid), LIVE-L costs",
         "category": "setup", "parent": p, "tags": ["top5-tune", "bdi", "bdi-1219"],
         "hypothesis": "An execution change converts the setup's gross edge into a positive after-cost edge on data it was not selected on.",
         "status": "finalist" if len(finalist) else "parked", "configs_tried": int(k),
         "notes": (f"PLAN.md pre-declared (sha256 96b16687); round-5 bench (r5lib), parity exact vs lane 6. Parent LIVE-L T3 {P.T3_avg:+.3f} (n {int(P.T3_n)}) / "
                   f"T2 {P.T2_avg:+.3f} (n {int(P.T2_n)}), LR8 {P.T3_lr8:+.3f} / {P.T2_lr8:+.3f}, gross {P.T3_gross:+.3f} / {P.T2_gross:+.3f}. Beat the parent on both windows: "
                   + (", ".join(f"{c} {KN[c]} (T3 {x.T3_avg:+.3f} / T2 {x.T2_avg:+.3f})" for c, x in zip(b.cfg, b.itertuples())) or "none")
                   + f". Best pooled row {best.cfg} {best.pooled_avg:+.3f}R. 0 positive on both windows; study bar 2.71 (N 39). "
                   "Backlog finalist gate not met. Not a pass (rule 26); nothing deployed.")}
    assert e["id"] not in ids
    out.append(e)
(H / "backlog_proposals.jsonl").write_text("".join(json.dumps(x) + "\n" for x in out))
with open(ROOT / "research/backlog.jsonl", "a") as f:
    f.write("".join(json.dumps(x) + "\n" for x in out))
print(len(out), [x["status"] for x in out])
