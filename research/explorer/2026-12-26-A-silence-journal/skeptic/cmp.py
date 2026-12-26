import gzip,json
S="/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad"
L=lambda p:[json.loads(x) for x in gzip.open(p,"rt")]
a=L(S+"/faults/out/clean/silence/2026-12-07.json.gz"); b=L(S+"/skeptic/f/out/12b/silence/2026-12-07.json.gz"); i=json.load(open(S+"/skeptic/f/out/12b/info.json"))
print({k:v for k,v in b[0].items() if k!="note"})
A={x["seat"]:x for x in a if "seat" in x}
for x in b:
    if "seat" in x and x["n"]:
        y=A[x["seat"]]; print(x["seat"][:52].ljust(52),"clean",y["n"],y.get("watched"),"| first job lost",x["n"],x["why"],x.get("detail"),x.get("watched"),x.get("missed"),x.get("flags"),x.get("ex"))
print("lost rows clean",a[-1]["rows"]); print("lost rows now",b[-1]["rows"])
print("patterns",i["patterns"],"todo",i["todo"],i["sweep_with_killed_helper"])
print("not asked [in-window, hidden]",{k[:40]:v for k,v in i["not_asked"].items() if v[1]})
