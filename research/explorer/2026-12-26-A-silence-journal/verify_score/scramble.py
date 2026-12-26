import os,secrets,random,json,glob
S="/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad"
L=["1","2","3","4","5","6","7","8","9","10","11","12a","12b","13","14a","14b","clean2"]
random.SystemRandom().shuffle(L); key={}
for l in L:
    i=secrets.token_hex(3); key[i]=l; p=f"{S}/faults/out/{l}/silence/2026-12-07.json.gz"
    d=open(p,"rb").read() if os.path.exists(p) else b""
    open(f"{S}/verify_score/blind/{i}.gz","wb").write(d); os.utime(f"{S}/verify_score/blind/{i}.gz",(0,0))
open(f"{S}/verify_score/blind/CLEAN.gz","wb").write(open(f"{S}/faults/out/clean/silence/2026-12-07.json.gz","rb").read())
json.dump(key,open(f"{S}/verify_score/mykey_DO_NOT_OPEN.json","w"))
