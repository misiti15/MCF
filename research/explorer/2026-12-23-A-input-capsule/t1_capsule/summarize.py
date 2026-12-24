"""results.json from the build stats. usage: summarize.py <W>. Educational only - not financial advice."""
import json, statistics as st, sys
from pathlib import Path
import pandas as pd
W = Path(sys.argv[1]); L = lambda n: json.loads((W / n).read_text()); J, B, I, G = L("stats.json"), L("bars_fix.json"), L("inputs.json"), {}
C = pd.read_csv("completeness_25_sessions.csv"); items = list(next(iter(J.values()))["item_dedup_mb"]); m = lambda k: {i: round(st.mean(J[d][k][i] for d in J), 3) for i in items}
cap, pl = (st.mean(J[d][k] for d in J) for k in ("capsule_mb", "plain_mb")); dd = m("item_dedup_mb"); nb = cap - dd["bars_1min"] - dd["bars_1day"]; add = float(C["data-branch MB added (HEAD files of D)"].mean())
R = {"note": "Educational only - not financial advice. INFRA measurement; no match, gate or R figure was computed.", "configurations_scored": ["plain", "dedup"],
     "mean_mb_8_sessions": {"dedup": round(cap, 2), "plain": round(pl, 2), "dedup without bars (already on the release)": round(nb, 2)}, "gb_per_year_252_sessions": {"dedup": round(cap * .252, 2), "plain": round(pl * .252, 2), "dedup without bars": round(nb * .252, 2)},
     "item_dedup_mb": dd, "item_plain_mb": m("item_plain_mb"), "item_raw_mb": m("item_raw_mb"), "item_seconds_median": {i: round(st.median(J[d]["item_seconds"][i] for d in J), 1) for i in next(iter(J.values()))["item_seconds"]}, "seconds_note": "4 cores shared with other agents: upper estimates",
     "data_branches_today": {"dated files added per session, MB (25-session mean, HEAD tree)": round(add, 1), "of which polls": round(float(C["of which polls MB"].mean()), 1), "GB per year": round(add * .252, 1), "whole repository size reported by GitHub, GB (2026-12-23)": 20.9, "journal.db pushes per day (Testing H 12-21, 12-22; Graveyard)": [67, 73, 73, 82]},
     "determinism": "2026-12-21: priors and capsule built twice, byte-identical", "corruption_test": "one flipped bit is caught by verify", "priors_check": json.loads(Path("priors_check.json").read_text()), "bars_fix": B, "sessions": {}}
for d in sorted(J):
    s = J[d]; f = s["facts"]; p = {k: v for k, v in f["priors"].items() if k != "split_rescaled_prior_days"}
    R["sessions"][d] = {k: s[k] for k in ("capsule_mb", "capsule_sha256", "plain_mb", "raw_mb", "replay_ready", "missing", "partial")} | {"code_commit": I[d]["code_commit"], "bars_1min": f["bars_1min"], "borrow": f.get("borrow"), "priors": p}
Path("results.json").write_text(json.dumps(R, indent=1)); print(json.dumps({k: v for k, v in R.items() if k not in ("bars_fix", "sessions", "priors_check")})); print({d: R["sessions"][d]["capsule_sha256"][:12] for d in R["sessions"]})
