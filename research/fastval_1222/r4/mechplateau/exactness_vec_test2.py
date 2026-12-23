import sys, os, json, time
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fastval/r4/mechplateau")
import nb_lib as N, pandas as pd
P = pd.read_json(N.HERE/"popP.json")
for pre in ["GEN-261125-07", "GEN-261125-08"]:
    r = P[P.setup.str.startswith(pre)].iloc[0]
    G = json.load(open(N.HERE/"grids"/f"{r.setup[:90]}.json"))["grid"]
    rels = {nb["id"]: N.write_module(r.setup, r.module, nb) for nb in G}
    old = json.load(open(N.HERE/"keeps"/f"{r.setup[:90]}__2026-11-19.json"))["kept"]
    t=time.time(); ks = N.keepsets(r.setup, r.account, "2026-11-19", r.cfg_day, G, rels["C"]); tv=time.time()-t
    new = {k: len(v) for k, v in ks.items()}
    print(pre, "standard", N._standard_mask(N.load_mod(rels["C"])), "identical kept counts:", old == new, "vec s", round(tv,1), sum(new.values()))
    os.environ["MP_VEC"] = "0"
    ks0 = N.keepsets(r.setup, r.account, "2026-11-19", r.cfg_day, G, rels["C"]); os.environ["MP_VEC"] = "1"
    print(pre, "set-identical vector vs loop:", all(sorted(ks0[k]) == sorted(ks[k]) for k in ks))
