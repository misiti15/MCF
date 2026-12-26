import sys,os,collections
sys.path.insert(0,sys.argv[1]); os.chdir(sys.argv[1])
from mcf.config import load_config
from mcf.strategies.setups import build_strategies
from mcf.execution.silence import coded_minutes
import inspect
for a in "primary testing testing2 gen graveyard livelab explore1 testingd testinge testingf".split():
    os.environ["MCF_ACCOUNT"]=a
    c=load_config(); st=build_strategies(c)
    lab=[s for s in st if hasattr(s,"decision_bucket")]
    cod=[s for s in st if not hasattr(s,"decision_bucket")]
    unk=[(s.name,type(s).__name__) for s in cod if coded_minutes(s) is None]
    low=sum(1 for s in lab if s.min_adv<5e6)
    print(a,"seats",len(st),"lab",len(lab),"coded",len(cod),"UNKNOWN class",len(unk),unk[:12],"no unusable attr",[s.name for s in lab if not hasattr(s,"unusable")],"lab min_adv<5M",low)
