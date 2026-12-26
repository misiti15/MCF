import os,sys,types,copy
sys.path.insert(0,'.')
import numpy as np,pandas as pd
os.environ['MCF_ACCOUNT']='testing2'
from mcf.config import load_config
from mcf.execution.runner import PaperRunner,NY
from mcf.strategies.setups import LabStrategy
from mcf.data.priors import Prior
O=os.path.abspath('../b1'); D='2026-12-22'
idx=pd.date_range(D+' 09:30',periods=390,freq='1min',tz=NY)
B=pd.DataFrame({'open':50.,'high':50.1,'low':49.9,'close':50.,'volume':1e5},index=idx)
class API(Exception): pass
class Br:
    def __init__(s): s.orders=[];s.fail=None;s.n=0
    now=None
    def equity(s): return 1e5
    def clock(s): return types.SimpleNamespace(timestamp=s.now,is_open=True,next_close=pd.Timestamp(D+' 16:00',tz=NY),next_open=pd.Timestamp('2026-12-23 09:30',tz=NY))
    def positions(s):
        if s.fail=='pos' and s.orders: raise API('500')
        return {}
    def can_short(s,x): return True
    def orders_today_with_prefix(s,*a): return []
    def closed_orders_today(s,a):
        if s.fail=='rec': raise API('500')
        return []
    def closed_orders_for_symbols(s,*a): return []
    def submit_bracket(s,sig,q,c): s.orders.append((sig.strategy,sig.symbol,c)); return types.SimpleNamespace(id=str(len(s.orders)))
def run(tag,mods,times,fail=None,refire=False):
    cfg=load_config(asof=D); j=f'{O}/{tag}.db'
    if os.path.exists(j): os.remove(j)
    cfg['data']['journal_path']=j; cfg['strategies']={}; cfg.pop('shadow',None)
    cfg['live']['poll_log']=False
    st=[LabStrategy(name=m,module=f'{O}/m/{m}.py',refire=refire) for m in mods]
    P={s:Prior(prev_close=50.,prev_high=51.,prev_low=49.,atr=2.,adv=1e9,avg_volume=1e7,avg_cum=np.arange(1,391)*1e5,avg_move=None) for s in('AAA','BBB')}
    br=Br();br.fail=fail; r=PaperRunner(cfg,st,P,broker=br); r.shadow=None
    r._quote=lambda s:(49.99,50.01); r._utcnow=lambda: r._now
    r.fetch=lambda now:{s:B[B.index<now.floor('1min')].copy() for s in P}
    T=[pd.Timestamp(f'{D} {t}:03',tz=NY) for t in times]; it=iter(T); br.now=T[0]
    r.kill_git_dir=None; r._kill_check=lambda n:None
    def adv(x=0):
        n=next(it,None)
        if n is None: raise KeyboardInterrupt
        br.now=n
    r._sleep=adv; polls=[]; s0=r.step
    def step(n): polls.append(str(n)[11:16]); s0(n)
    r.step=step
    try: r.run()
    except KeyboardInterrupt: end='script ran out of times'
    except Exception as e: end=f'job died: {type(e).__name__}: {e}'
    s=r.journal.signals(r.run_id,D)
    print(tag,'| polls',polls,'|',end,'| orders at broker',len(br.orders),'| signal rows',[(x.strategy,x.symbol,x.status,x.reason) for x in s.itertuples()],'| order rows',len(r.journal.open_orders(r.run_id)))
if __name__=='__main__':
    run('all_polled',['two'],['09:59','10:00','10:01','10:19','10:20','10:21'])
    run('first_hit_missed',['two'],['09:59','10:01','10:19','10:20','10:21'])
    run('first_hit_missed_refire',['two'],['09:59','10:01','10:19','10:20','10:21'],refire=True)
    run('one_setup_raises',['boom','two'],['09:55','10:05','10:20'])
    run('positions_fail_after_order',['two'],['09:59','10:00','10:01'],fail='pos')
    run('reconcile_fails',['two'],['09:59','10:00','10:01'],fail='rec')
