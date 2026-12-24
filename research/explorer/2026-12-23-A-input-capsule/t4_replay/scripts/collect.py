"""Collect the port check (CAL only) into ../results.json and ../port_check.csv. Educational only - not financial advice."""
import json
from pathlib import Path
import pandas as pd
S = Path("/tmp/claude-0/-home-user-MCF/eb9fdbf1-da90-55f4-a89d-075c91a83b7d/scratchpad"); H = Path(__file__).resolve().parents[1]; FV = S / "rb/research/fastval_1222/r4/knownanswer/out"
o = {g: json.load(open(S / f"eng/out/{f}.json")) for g, f in (("CAL", "fv_CAL"), ("HOLD", "fv_HOLD"))}; rows = []
for g, x in o.items():
    f = pd.read_csv(FV / f"sig_by_day_KA_{g}_parents.csv").set_index("date")
    for d, v in x["by_day"].items():
        s, r = v["signals"], f.loc[d]
        rows.append(dict(group=g, day=d, live_fastval=int(r.live), live_port=s["live"], eng_fastval=int(r.eng), eng_port=s["eng"], both_fastval=int(r.both), both_port=s["both"],
                         match_fastval=r.match, match_port=s["match"], extra_fastval=r.extra, extra_port=s["extra"], d_match_pt=100 * (s["match"] - r.match), d_extra_pt=100 * (s["extra"] - r.extra), lot_match=v["lots"]["match"], lot_extra=v["lots"]["extra"]))
D = pd.DataFrame(rows).round(5); D.to_csv(H / "port_check.csv", index=False); L = lambda f: json.load(open(S / f"eng/out/{f}.json"))
J = {"note": "Educational only - not financial advice. FASTSIG-KA, CAL sessions only; no TEST session scored.", "engine": "FASTSIG-KA port, K0, fastval input rules (root fv)",
     "port_check": {"setup_sessions": 140, "days": ["2026-12-16", "2026-12-17 [added: the two registered days give only 93]", "2026-12-18"], "max_abs_d_match_pt": D.d_match_pt.abs().max(), "max_abs_d_extra_pt": D.d_extra_pt.abs().max(), "pass_within_1pt": bool((D[["d_match_pt", "d_extra_pt"]].abs() <= 1).all().all())},
     "input_faults_found_[added]": {
         "partial 12-15 pack in the 12-16 priors": {"partial (fastval)": L("fv_ALL")["by_day"]["2026-12-16"], "full pack": L("fvfull16")["by_day"]["2026-12-16"]},
         "account_primary.yaml never merged by harness.config_at": {"tasks": 21, "without (fastval)": L("fv_prim")["lots"], "with": L("fvH_prim")["lots"]},
         "12-17, 47 parents": {"fastval inputs": L("fv17")["by_day"]["2026-12-17"], "capsule inputs": L("cap17")["by_day"]["2026-12-17"]}},
     "determinism": {"same root twice": "47 setup-sessions, 188 files, 0 different", "capsule vs root built from the live branches (same bars + priors files)": "47 setup-sessions, 188 files, 0 different"},
     "configs_scored_CAL": 4}
(H / "results.json").write_text(json.dumps(J, indent=1)); print(D.to_string()); print(J["port_check"])
