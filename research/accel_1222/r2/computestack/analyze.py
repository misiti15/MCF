"""Summarize E2 hold-out: identity per pair, per-batch medians, 3-batch run, stage split. Educational only."""
import json, sys, statistics as st
d = json.load(open(sys.argv[1])); b = d["batches"]
out = {"rows": d["rows"], "panel_load_s": d["load_s"], "by_workers": {}}
for w in sorted(set(x["screen_workers"] for x in b)):
    pairs = []
    for s in sorted(set(x["seed"] for x in b if x["screen_workers"] == w)):
        o = [x for x in b if x["seed"] == s and x["screen_workers"] == w and x["path"] == "old"]
        n = [x for x in b if x["seed"] == s and x["screen_workers"] == w and x["path"] == "new"]
        if not (o and n): continue
        o, n = o[0], n[0]
        diffs = {k: (sum(a != c for a, c in zip(o["digests"][k], n["digests"][k])) + abs(len(o["digests"][k]) - len(n["digests"][k]))
                     if isinstance(o["digests"][k], list) else int(o["digests"][k] != n["digests"][k])) for k in o["digests"]}
        diffs["ek"] = sum(o["digests"]["ek"].get(k) != n["digests"]["ek"].get(k) for k in set(o["digests"]["ek"]) | set(n["digests"]["ek"]))
        pairs.append({"seed": s, "identical": all(v == 0 for v in diffs.values()), "diff_counts": diffs,
                      "n_specs": len(o["digests"]["per_spec"]), "n_ranked": len(o["digests"]["rank_keys"]), "n_tier1": len(o["digests"]["tier1"]),
                      "picks": o["digests"]["picks"], "n_prior_eval": len(o["digests"]["prior_eval"]), "ek_setups": len(o["digests"]["ek"]),
                      "ek_keys": o["digests"]["ek_n_keys"],
                      "old_s": o["total_s"], "new_s": n["total_s"], "old_stages": o["stages_s"], "new_stages": n["stages_s"],
                      "order": "old-first" if b.index(o) < b.index(n) else "new-first", "loadavg_old": o["loadavg_start"], "loadavg_new": n["loadavg_start"]})
    if not pairs: continue
    olds = [p["old_s"] for p in pairs]; news = [p["new_s"] for p in pairs]
    stages = sorted(set().union(*[p["old_stages"] for p in pairs], *[p["new_stages"] for p in pairs]))
    med = {k: {"old": round(st.median(p["old_stages"].get(k, 0) for p in pairs), 2), "new": round(st.median(p["new_stages"].get(k, 0) for p in pairs), 2)} for k in stages}
    out["by_workers"][w] = {"pairs": pairs, "all_identical": all(p["identical"] for p in pairs),
        "median_batch_old_s": round(st.median(olds), 1), "median_batch_new_s": round(st.median(news), 1),
        "batch_speedup_median": round(st.median(olds) / st.median(news), 2),
        "run_of_%d_batches_old_s" % len(pairs): round(sum(olds), 1), "run_of_%d_batches_new_s" % len(pairs): round(sum(news), 1),
        "run_speedup": round(sum(olds) / sum(news), 2),
        "first_batch_new_s (incl. one existing_keys)": [p["new_s"] for p in pairs if p["new_stages"].get("existing_keys", 0) > 30],
        "stage_median_s": med}
print(json.dumps(out, indent=1))
