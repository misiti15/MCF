"""KQ-07: one table correction to results/holdout.json after the single HOLDOUT run. Educational only - not financial advice.

No statistic is recomputed and no grade can change. The run's summary table gave B-CUM, B-FOOT, B-ROLL5 and B-ROLL20 a
"placebo alarms mean 0.0": no placebo worlds exist for those four (PREREG 8: placebo onsets only for the
configurations that get a forward statistic); the zeros came from the history onsets copied into analyst C's placebo
file (FROZEN.md section 6.1), which the table code mistook for worlds. The four placebo fields are set to null.
"""
import json
from pathlib import Path
p = Path(__file__).resolve().parent.parent / "results" / "holdout.json"
j = json.loads(p.read_text())
assert "corrections" not in j
n = 0
for r in j["alarm_table"]:
    if r["config"] in ("B-CUM", "B-FOOT", "B-ROLL5", "B-ROLL20"):
        for k in ("placebo_alarms_mean", "placebo_alarms_p05", "placebo_alarms_p95", "placebo_share_worlds_ge_real"):
            if k in r:
                r[k] = None; n += 1
j["corrections"] = [dict(what="alarm_table placebo fields of B-CUM, B-FOOT, B-ROLL5, B-ROLL20 set to null (no placebo worlds exist for them; "
                              "the 0.0 values were a table bug)", fields_nulled=n, grades_changed=0, statistics_recomputed=0)]
p.write_text(json.dumps(j, indent=1, allow_nan=False))
print("nulled", n)
