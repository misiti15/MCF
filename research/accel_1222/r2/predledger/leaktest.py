"""Leak test: perturb every row dated > asof (shuffle r, drop half, add fake setup rows); ledger rows must be identical.
Also re-verify every row hash. Educational only - not financial advice."""
import json, os, numpy as np, pandas as pd, writer
ss, tr = writer.load(writer.TRUTH)
rng = np.random.default_rng(7)
out = {}
for asof in ["2026-10-12","2026-10-21","2026-10-30","2026-11-10","2026-11-19","2026-12-01","2026-12-10"]:
    a = writer.build(asof, ss, tr, "hooks")
    fut = tr.date > asof
    tr2 = tr.copy(); tr2.loc[fut, "r"] = rng.permutation(tr2.loc[fut, "r"].to_numpy()) * 3 - 1
    tr2 = pd.concat([tr2[~fut], tr2[fut].sample(frac=0.5, random_state=1)])
    ss2 = ss.copy(); f2 = ss2.date > asof; ss2.loc[f2, "seated"] = 1 - ss2.loc[f2, "seated"]
    b = writer.build(asof, ss2, tr2, "hooks")
    same = [x["h"] for x in a] == [x["h"] for x in b]
    ok = writer.verify(f"ledger/{asof}.jsonl")
    stored = [json.loads(l)["h"] for l in open(f"ledger/{asof}.jsonl")]
    out[asof] = {"identical_under_future_perturbation": same, "hashes_verify": ok, "matches_stored": stored == [x["h"] for x in a]}
    print(asof, out[asof])
json.dump(out, open("leaktest.json","w"), indent=1)
