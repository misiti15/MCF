# a1 PARAMS: which strategy block did the `only` copy get (extra_strategies pool rule), vs the block live ran?
import pickle, json, subprocess, collections, sys
F = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r2/verify_shadowrepair/"
d = pickle.load(open(F + "inputs.pkl", "rb")); kk = d["kk"]
ACC = ["explore1", "gen", "graveyard", "livelab", "primary", "testing", "testing2", "testingd", "testinge", "testingf"]  # sorted account_*.yaml
BR = {a: ("mcf-data" if a == "primary" else f"mcf-data-{a}") for a in ACC}
days = sorted({x for _, x in kk})
sn = {}
for day in days:
    for a in ACC:
        raw = subprocess.run(["git", "-C", "/home/user/MCF", "show", f"origin/{BR[a]}:setups/{day}.json"], capture_output=True, text=True).stdout
        try: sn[(a, day)] = (json.loads(raw) or {}).get("strategies") or {}
        except Exception: sn[(a, day)] = None
IGN = {"enabled", "benched"}   # non-behavioural (fixed on design days; every other differing key is listed)
rows = []
for (s, day), h in kk.items():
    live = sn[(h, day)].get(s)
    if s in (sn[("testing2", day)] or {}):
        src, blk = "testing2", sn[("testing2", day)][s]
    else:
        src, blk = None, None
        for a in ACC:
            if sn[(a, day)] is None: continue
            if s in sn[(a, day)]: src, blk = a, sn[(a, day)][s]; break
    ks = sorted(k for k in set(blk or {}) | set(live or {}) if k not in IGN and (blk or {}).get(k) != (live or {}).get(k)) if blk is not None else ["<not found>"]
    rows.append(dict(setup=s, day=day, host=h, src=src, src_is_host=src == h, ndiff=len(ks), keys="|".join(ks)[:300],
                     missing=[a for a in ACC if sn[(a, day)] is None]))
import pandas as pd
r = pd.DataFrame(rows); r.to_csv(F + "params_diff.csv", index=False)
print(r.src.value_counts().to_dict()); print("src==host", r.src_is_host.sum(), "of", len(r)); print("ndiff>0", (r.ndiff > 0).sum())
print(collections.Counter(k for x in r["keys"] for k in x.split("|") if k).most_common(25))
print(r[r.ndiff > 0].groupby(["src", "host"]).size())
print("snapshots missing:", collections.Counter(m for x in r.missing for m in x))
