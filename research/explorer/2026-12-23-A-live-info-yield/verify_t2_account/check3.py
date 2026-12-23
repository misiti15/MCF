"""GEN-only spread, stricter shuffles. Live. Educational only."""
import json
src=open(__file__.replace("check3","check")).read(); exec(src.split('r,sdv=gaps(a)')[0]); exec("def perm("+src.split("def perm(")[1].split('out["perm_side"]')[0])
G=a[a.gen==1].copy(); G["cohort"]=np.where(G.setup.str.extract(r"GEN-(?:POD)?(\d{4})")[0].fillna("0").astype(str).str[2:]>="12","new","old"); o={}
o["GEN_only_within_window_side"]=perm(G,["fam","side"]); o["GEN_only_within_side_cohort"]=perm(G,["side","cohort"]); o["cohort_n"]=G.groupby("cohort").setup.nunique().to_dict()
o["GEN_only_ARENA_A"]=perm(G[G.date<="2026-12-11"],["side"]); o["GEN_only_HOLD"]=perm(G[G.date>"2026-12-11"],["side"])
hd=["2026-12-09","2026-12-10","2026-12-11","2026-12-14","2026-12-15"]; o["GEN_only_no_halt_dates"]=perm(G[~G.date.isin(hd)],["side"])
json.dump(o,open(H+"/results3.json","w"),indent=1); print(json.dumps(o))
