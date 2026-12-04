import json, sys
P = json.load(open(sys.argv[1])); wave = sys.argv[2]; head = open(sys.argv[3]).read()
L = [head, "", "| # | copy | built on | change(s) vs parent | mechanism (from FIT-half live evidence) |", "|---|---|---|---|---|"]
i = 0
for p, e in P.items():
    for c in e["copies"]:
        i += 1
        L.append(f"| {i} | `{c['id']}` | {c.get('built_on') or 'parent'} | {c['text']} (`{json.dumps({k: v for k, v in c['spec'].items() if k != 'parent'})}`) | {c['mechanism']} |")
L += ["", f"Copies pre-registered in this wave: **{i}**. Educational only - not financial advice."]
print("\n".join(L))
