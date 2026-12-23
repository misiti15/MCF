import json, sys
b = json.load(open(sys.argv[1]))["batches"]
for w, s in sorted(set((x.get("screen_workers", 1), x["seed"]) for x in b)):
    o = [x for x in b if x["seed"] == s and x.get("screen_workers", 1) == w and x["path"] == "old"]; n = [x for x in b if x["seed"] == s and x.get("screen_workers", 1) == w and x["path"] == "new"]
    if not o or not n: continue
    o, n = o[0], n[0]
    D = {k: o["digests"][k] == n["digests"][k] for k in o["digests"]}
    nd = sum(a != c for a, c in zip(o["digests"]["per_spec"], n["digests"]["per_spec"]))
    print("w", w, s, "ALL_IDENTICAL" if all(D.values()) else D, "per_spec_diff", nd, "/", len(o["digests"]["per_spec"]), "tier1", o["n_tier1"], "picks", len(o["digests"]["picks"]),
          "ek_keys", o["digests"]["ek_n_keys"], "prior_eval", len(o["digests"]["prior_eval"]), "| old", o["total_s"], o["stages_s"], "| new", n["total_s"], n["stages_s"])
