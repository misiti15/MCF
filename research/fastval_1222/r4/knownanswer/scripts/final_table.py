"""Compact table of every scored population / engine from out/score_*.json, plus the pre-registered pass test.
Educational only - not financial advice."""
import json, sys
from pathlib import Path
KA = Path(__file__).resolve().parents[1]
rows = []
for f in sorted(KA.glob("out/score_*.json")):
    if "devtest" in f.name:
        continue
    d = json.load(open(f))
    for k, r in d["results"].items():
        o, si = r["old"], r["signal_identity"]
        t3 = r["book_tax_score"]["cell3"]; t2 = r["book_tax_score"]["cell2"]
        ci = o.get("setup_level_bias_ci95_parent_cluster") or [None, None]
        rows.append({"engine": d["engine"], "pop": k, "n": r["n_setups"], "days": d["n_days"],
                     "sig_match": si["match"], "sig_extra": si["extra"], "gate_id": si["gate_identity"],
                     "lot_match": o["match"], "lot_extra": o["extra"], "matched_bias": o["r_bias"],
                     "tw_bias": o["level_bias_trade_weighted"], "setup_bias": o["setup_level_bias"], "setup_bias_ci": ci,
                     "opt_share": o.get("share_optimistic"), "pearson": o["setup_pearson"], "spearman": o["setup_spearman"],
                     "sign": o["setup_sign_agree"], "setup_n": o["setup_n"], "near0_sign": o["near_zero"],
                     "tax3": {k2: t3[k2] for k2 in ("setup_bias", "setup_bias_ci95_parent_cluster", "pearson", "sign_agree", "cover80", "cover95")},
                     "tax2_bias": t2["setup_bias"], "verdicts": r["verdicts"], "filter_effect": r.get("filter_effect"),
                     "book_bound": r["book_bound"], "b1_decomp": r["b1_decomposition"]})
for x in rows:
    ci = x["setup_bias_ci"]
    passed = {
        "sig>=95%&extra<=2%": bool(x["sig_match"] >= 0.95 and x["sig_extra"] <= 0.02),
        "gate>=95%": bool(x["gate_id"] >= 0.95),
        "bias±0.01&upperCI<=0": bool(x["setup_bias"] is not None and abs(x["setup_bias"]) <= 0.01 and ci[1] is not None and ci[1] <= 0),
        "pearson>=0.9": bool((x["pearson"] or 0) >= 0.9), "sign>=90%": bool((x["sign"] or 0) >= 0.9)}
    x["pass_test"] = passed
json.dump(rows, open(KA / "out/final_table.json", "w"), indent=1, default=str)
for x in rows:
    print(f"{x['engine']:5s} {x['pop']:22s} n={x['n']:4d} d={x['days']} sig {x['sig_match']:.3f}/{x['sig_extra']:.3f} gate {x['gate_id']:.3f} "
          f"lots {x['lot_match']:.3f}/{x['lot_extra']:.3f} mb {x['matched_bias']:+.4f} tw {x['tw_bias']:+.4f} "
          f"sb {x['setup_bias']:+.4f} [{x['setup_bias_ci'][0]:+.3f},{x['setup_bias_ci'][1]:+.3f}] r {x['pearson']:.3f} "
          f"sign {x['sign']:.3f} (n {x['setup_n']}) nz {x['near0_sign']} tax {x['tax3']['setup_bias']:+.4f} cov95 {x['tax3']['cover95']}")
    print("    pass:", x["pass_test"])
