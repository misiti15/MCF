"""Educational only — not financial advice. A13 verifier: gen 12-10 rerun under Testing E's settings, own edit (Session replay, no orders).
Settings are typed in by hand from account_testinge.yaml / default.yaml of that morning, not taken through the track's helper."""
import os,sys,json
from pathlib import Path
S="/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad";V=S+"/v15"
os.environ["MCF_HALT_FILE"]=V+"/nohalt.json"
for k in list(os.environ):
    if k.startswith(("ALPACA","GITHUB_REPOSITORY","MCF_ALERT")): os.environ.pop(k)
sys.path.insert(0,S+"/rig");import rig
rig.CACHE=Path(V+"/cache");rig.use(V+"/run")
from collections import Counter
rec={"checks":Counter()}
def edit(c):
    rec["before"]={"name":c["account_name"],"halt":c["account"].get("max_daily_loss_r"),"risk":json.loads(json.dumps(c["risk"]))}
    c["account_name"]="testinge";c["account"]["max_daily_loss_r"]=None;c["account"].pop("close_adopted_at_open",None);c["live"].pop("lab_refire",None)
    c["risk"]["latch_counts_open"]=True;c["risk"]["scaled_halt"].update(enabled=True,floor_per_setup=2.5,cap_per_setup=2.5)
    c["risk"]["shock_v"].update(v1_frac_x=0,v2_frac_x=0)
    return c
def hook(r,**k):
    rk=r.risk
    def snap(): return dict(name=r.cfg["account_name"],fixed=rk.a.get("max_daily_loss_r"),latch_open=rk.latch_counts_open,scaled=rk.scaled.status(),limit=rk.setup_loss_limit,shock=r.shock.status(),halted=rk.state.halted,stopped=sorted(x[:13] for x in rk.state.setup_stopped),open_hits={a[:13]:b for a,b in rk.latch_open_hits.items()})
    rec["start"]=snap();rec["snap"]=snap;o=rk.check
    def chk(sig,px):
        a=o(sig,px);rec["checks"][a[1]]+=1;return a
    rk.check=chk
res=rig.run_day("gen","2026-12-10",mode="cached",hook=hook,out=V+"/arm",cfg_edit=edit,siglog=True)
rec["end"]=rec.pop("snap")();rec["checks"]=dict(rec["checks"])
Path("rerun.json").write_text(json.dumps({"note":"Educational only — not financial advice",**rec},indent=1,default=str))
print("DONE",len(res["signals"]),len(res["trades"]),flush=True);os._exit(0)
