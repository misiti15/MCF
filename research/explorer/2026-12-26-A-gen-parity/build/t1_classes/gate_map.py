"""Merge the two proof sessions into gate_map.csv / gate_map.json and proof.csv. Written before any class is counted. Educational only."""
import glob; from lib import *
CTX = {"spy_fo", "qqq_fo", "breadth", "breadth_open", "qqq_vwap", "disp_prev"}; M = {}; P = []
for p in sorted(glob.glob(str(S / "t1/proof_2026*.json"))):
    for r in json.load(open(p)):
        c = r.pop("conds", None); P.append(r)
        if c is None: continue
        k = f"{r['setup']}||{r['module']}"; o = M.setdefault(k, [[x["label"], x["kind"], set()] for x in c]); assert [a[0] for a in o] == [x["label"] for x in c], k
        for a, x in zip(o, c): a[2] |= set(x["cols"])
rows = []
for k, o in M.items():
    for i, a in enumerate(o):
        if a[0] in ("fire", "fire == 1"): a[2] |= {"breadth", "spy_fo"} | ({"qqq_vwap"} if "midday-index" in k else set())      # breadth-thrust event of the day: false on every swapped sample, read from the module code
        if a[0] == "inw": a[1] = "names"
        if a[1] not in ("thin", "names") and "dow" not in a[0]: a[1] = "clock" if not a[2] else "market" if a[2] <= CTX else "stock"
        a[2] = sorted(a[2]); s, m = k.split("||"); rows.append(dict(setup=s, module=m, n=i, condition=a[0], kind=a[1], columns="+".join(a[2]), mixed=bool(a[1] == "stock" and set(a[2]) & CTX)))
json.dump(M, open(HERE / "gate_map.json", "w"), separators=(",", ":")); G = pd.DataFrame(rows); G.to_csv(HERE / "gate_map.csv", index=False); P = pd.DataFrame(P); P.to_csv(HERE / "proof.csv", index=False)
print("blocks x sessions", len(P), "errors", int(P["error"].notna().sum()) if "error" in P else 0, P[["split_equal", "and_equal"]].sum().to_dict(), P[["names_tested", "names_in_list", "names_with_hit", "bad_rows", "bad_cond_rows", "cut_tested", "cut_changed"]].sum().to_dict())
b = P[(P.bad_rows > 0) | (P.bad_cond_rows > 0) | (P.cut_changed > 0) | ~P.split_equal.astype(bool) | ~P.and_equal.astype(bool)]; print(b[["setup", "day", "names_tested", "bad_rows", "bad_cond_rows", "cut_changed", "split_equal", "and_equal"]].to_string())
h = P.groupby("setup").names_with_hit.sum(); print("no hit name to compare on either session (conditions compared only):", int((h == 0).sum()), "of", len(h)); print(G.kind.value_counts().to_dict()); print(G[(G.kind == "clock") & ~G.condition.str.contains("tod")].condition.unique()); print(G[G.mixed][["setup", "condition"]].to_string()); print(G[G.kind == "market"].groupby("columns").size())
print("stock parts with no context, setups with no market gate:", G.groupby("setup").kind.apply(lambda x: "market" not in set(x)).sum())
