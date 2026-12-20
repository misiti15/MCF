import yaml,glob,json,os
C='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/rookie1219/code'
NAME={'primary':'Testing H','testing':'Testing G','testing2':'Testing A','explore1':'Testing B','livelab':'Testing C','testingd':'Testing D','testinge':'Testing E','testingf':'Testing F','gen':'Setup Generator','graveyard':'Graveyard'}
rows={}
def add(acct,d):
    for k,v in (d or {}).items():
        s='retired' if v.get('retired') else 'archived' if v.get('archived') else ('on' if v.get('enabled') else 'off')
        rows.setdefault(k,[]).append((acct,s))
add('primary',yaml.safe_load(open(C+'/config/default.yaml')).get('strategies'))
for f in glob.glob(C+'/config/account_*.yaml'):
    a=os.path.basename(f)[8:-5]
    if a=='primary': continue
    add(a,yaml.safe_load(open(f)).get('strategies'))
out={}
for k,l in rows.items():
    on=[a for a,s in l if s=='on']
    if any(s=='retired' for a,s in l): st='retired'
    elif [a for a in on if a!='graveyard']: st='testing: '+', '.join(NAME[a] for a in on if a!='graveyard')
    elif 'graveyard' in on: st='graveyard'
    elif any(s=='archived' for a,s in l): st='archived'
    else: st='off'
    out[k]=st
json.dump(out,open(os.path.dirname(__file__)+'/status.json','w'),indent=0)
import collections; print(collections.Counter(v.split(':')[0] for v in out.values()))
