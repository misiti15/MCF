"""Compare identity digests between e2e outputs. args: a.json b.json ... (first = reference). Educational only."""
import json, sys
def load(p):
    return json.load(open(p))
ref = load(sys.argv[1])
out = {}
for p in sys.argv[2:]:
    r = load(p); d = {}
    for k, v in ref["digests"].items():
        w = r["digests"][k]
        if k == "per_spec":
            d[k] = sum(a != b for a, b in zip(v, w)) + abs(len(v) - len(w))
        elif k == "ek":
            d[k] = sum(v.get(x) != w.get(x) for x in set(v) | set(w))
        elif k == "prior_eval":
            d[k] = sum(a != b for a, b in zip(v, w)) + abs(len(v) - len(w))
        else:
            d[k] = int(v != w)
    d["panel"] = sum(ref["panel"].get(x) != r["panel"].get(x) for x in set(ref["panel"]) | set(r["panel"]))
    d["n"] = {"per_spec": len(ref["digests"]["per_spec"]), "ek_setups": len(ref["digests"]["ek"]), "ek_keys": ref["digests"]["ek_n_keys"],
              "prior_eval": len(ref["digests"]["prior_eval"]), "panel_arrays": len(ref["panel"]), "picks": len(ref["digests"]["picks"]),
              "not_checked": len(ref["digests"]["ek_not_checked"])}
    out[p.split("/")[-1]] = d
print(json.dumps(out, indent=1))
