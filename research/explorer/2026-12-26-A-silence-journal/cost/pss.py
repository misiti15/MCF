import sys,time,os
pid=int(sys.argv[1]); me=os.getpid()
def kids(p):
    out=[]
    try:
        for t in os.listdir(f'/proc/{p}/task'): out+=map(int,open(f'/proc/{p}/task/{t}/children').read().split())
    except OSError: pass
    return out
def pss(p):
    try: return next(int(l.split()[1]) for l in open(f'/proc/{p}/smaps_rollup') if l.startswith('Pss:'))/1024
    except (OSError,StopIteration): return 0
f=open(sys.argv[2],'w')
while True:
    f.write(f"{pss(pid)+sum(pss(k) for k in kids(pid) if k!=me):.1f}\n"); f.flush(); time.sleep(.3)
