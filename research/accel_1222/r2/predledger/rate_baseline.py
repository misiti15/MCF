"""[added after first scoring] P_rate placeholder vs a family x side mean baseline (prior only, k -> inf), both as of
the as-of date. Live run 1. Educational only - not financial advice."""
import json, numpy as np, pandas as pd, writer, score
ss, tr = writer.load(writer.TRUTH); sess = sorted(ss.date.unique()); out = {}
for asof in ["2026-10-12","2026-10-21","2026-10-30","2026-11-10","2026-11-19","2026-12-01","2026-12-10"]:
    writer.PRIOR_K = 1e9
    fam = pd.DataFrame(writer.build(asof, ss, tr))[["setup", "P_rate"]].rename(columns={"P_rate": "fam_rate"})
    writer.PRIOR_K = 5.0
    led = pd.read_json(f"ledger/{asof}.jsonl", lines=True).merge(fam, on="setup")
    i = sess.index(asof); fwd = sess[i+1:i+8]
    df = score.block_frame(led, tr[tr.date.isin(fwd)], ss[ss.date.isin(fwd)])
    d = df[df.scored_rate]
    new = d.active_to_date == 0
    out[asof] = {"n": int(len(d)), "mae_placeholder": round(float((d.P_rate - d.f_rate).abs().mean()), 3),
                 "mae_famside": round(float((d.fam_rate - d.f_rate).abs().mean()), 3),
                 "rho_placeholder": round(score.spearman(d.P_rate, d.f_rate), 3), "rho_famside": round(score.spearman(d.fam_rate, d.f_rate), 3),
                 "n_no_trades_yet": int(new.sum()),
                 "mae_placeholder_no_trades_yet": round(float((d[new].P_rate - d[new].f_rate).abs().mean()), 3) if new.any() else None,
                 "mae_famside_no_trades_yet": round(float((d[new].fam_rate - d[new].f_rate).abs().mean()), 3) if new.any() else None}
    print(asof, out[asof])
json.dump(out, open("rate_baseline.json", "w"), indent=1)
