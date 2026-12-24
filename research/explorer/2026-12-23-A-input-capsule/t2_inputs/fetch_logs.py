import pandas as pd,subprocess,os
from concurrent.futures import ThreadPoolExecutor
J=pd.read_csv('trade_jobs.csv'); J=J[J.tconcl=='success'].copy(); J['acc']=J.name.str.extract(r'\((\w+)\)'); J['day']=J.tstart.str[:10]
def go(r):
    f=f'logs/{r.day}_{r.acc}_{r.tstart[11:16].replace(":","")}_{r.job}.txt'
    if os.path.exists(f) and os.path.getsize(f)>5000: return
    x=subprocess.run(['gh','api',f'repos/misiti15/MCF/actions/jobs/{r.job}/logs'],capture_output=True)
    if x.returncode==0: open(f,'wb').write(x.stdout)
    else: print(f,x.stderr[:100],flush=True)
with ThreadPoolExecutor(3) as e: list(e.map(go,J.itertuples()))
print('done')
