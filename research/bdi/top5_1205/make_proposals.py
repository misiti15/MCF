"""top5_1205: one parked backlog line per scored setup (tag top5-tune), listing the knobs that beat the parent on both
clean windows. Appends to research/backlog.jsonl and writes backlog_proposals.jsonl. Educational only - not financial advice."""
import json
from pathlib import Path
import pandas as pd
H = Path(__file__).resolve().parent; ROOT = H.parents[2]
KN = {"K01": "stop x0.75", "K02": "target x0.75 / trail 1R (no-target setups)", "K03": "time stop 30 min", "K04": "time stop 60 min",
      "K05": "window first half", "K06": "window second half", "K07": "skip price < $20", "K08": "SPY side", "K09": "ADV x1.2",
      "K10": "skip leveraged ETFs", "K11": "re-entry rule", "K12": "live loser-pattern skip"}
r = pd.read_csv(H / "results.csv"); out = []
for p, g in r.groupby("setup", sort=False):
    P = g[g.cfg == "P00"].iloc[0]; b = g[(g.cfg != "P00") & g.beats_both]
    best = g[g.cfg != "P00"].sort_values("pooled_avg").iloc[-1]
    out.append({"added": "2026-12-05", "source": "BDI top-5 execution tune 2026-12-05 (twenty-second run, weekly) (research/bdi/top5_1205/NOTES.md)",
                "module": None, "variant": None, "id": f"top5-1205-{p}-exec",
                "title": f"{p}: 12 one-knob execution variants on the clean windows T3 (2021-22) + T2 (2023-24-09), LIVE-L costs",
                "category": "setup", "parent": p, "tags": ["top5-tune", "bdi", "bdi-1205"],
                "hypothesis": "An execution change converts the setup's gross edge into a positive after-cost edge on data it was not selected on.",
                "status": "parked", "configs_tried": 12,
                "notes": (f"PLAN.md pre-declared (commit 0554837bd9); round-5 bench (r5lib), parity exact vs lane 6. Parent LIVE-L T3 {P.T3_avg:+.3f} (n {int(P.T3_n)}) / "
                          f"T2 {P.T2_avg:+.3f} (n {int(P.T2_n)}), gross {P.T3_gross:+.3f} / {P.T2_gross:+.3f}. Beat the parent on both windows: "
                          + (", ".join(f"{k} {KN[k]} (T3 {x.T3_avg:+.3f} / T2 {x.T2_avg:+.3f})" for k, x in zip(b.cfg, b.itertuples())) or "none")
                          + f". Best pooled row {best.cfg} {best.pooled_avg:+.3f}R. 0 positive on both windows; study bar 2.86 (N 60). Not a pass (rule 26).")})
(H / "backlog_proposals.jsonl").write_text("".join(json.dumps(e) + "\n" for e in out))
with open(ROOT / "research/backlog.jsonl", "a") as f:
    f.write("".join(json.dumps(e) + "\n" for e in out))
print(len(out))
