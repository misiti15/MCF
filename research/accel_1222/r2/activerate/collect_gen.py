"""Collect frozen generator-time screen stats for every GEN pick (read-only git show from the code branch)."""
import json, subprocess, csv
REPO="/home/user/MCF"; B="origin/claude/intraday-trading-system-witis4"
def sh(*a): return subprocess.run(["git","-C",REPO,*a],capture_output=True,text=True).stdout
R="origin/claude/charming-mccarthy-i3rhhr"
files=[(B,f) for f in sh("ls-tree","-r","--name-only",B,"research/generator").split()
       if (f.startswith("research/generator/runs/") or f.endswith("/run.json") or "/genfill_1221/batch" in f) and f.endswith(".json")]
files+=[(R,f) for f in sh("ls-tree","-r","--name-only",R,"research/generator/genx_1205").split() if f.endswith("/run.json")]
rows=[]
seen=set()
for br,f in files:
    try: d=json.loads(sh("show",f"{br}:{f}"))
    except Exception as e: print("skip",f,e); continue
    for p in d.get("picks",[]):
        sc=p.get("screen",{}); a=sc.get("all",{}); sp=p.get("spec",{})
        n=a.get("n"); days=a.get("days"); pdy=sc.get("per_day")
        tot = n/pdy if (n and pdy) else None
        if p["name"] in seen: continue
        seen.add(p["name"])
        rows.append(dict(setup=p["name"], run_file=f, run_date=d.get("date"), n_tried=d.get("n_tried"),
            side=sp.get("side"), window=sp.get("window"), geom=sp.get("geom"), min_adv=sp.get("min_adv"),
            n_conds=len(sp.get("conds",[])), gate=";".join(c[0] for c in sp.get("conds",[]) if c[0] in ("breadth","breadth_op","spy","qqq","spy_ret","qqq_ret") or c[0].startswith(("spy","qqq","breadth","br_"))),
            conds=json.dumps(sp.get("conds")), screen_n=n, screen_days=days, screen_per_day=pdy, screen_sessions=round(tot,1) if tot else None,
            screen_day_rate=round(days/tot,4) if (days and tot) else None))
with open("gen_screen.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows),"picks from",len(files),"files; commit",sh("rev-parse",B).strip())
