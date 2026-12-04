import json, re, glob, os
WT = "/tmp/claude-0/s/804116598332/scratchpad/mech1204/research/workbench/"
WBT = "/tmp/claude-0/s/804116598332/scratchpad/wbt/"
def used(p):
    s = set()
    for f in ("prereg.json", "prereg_gy.json"):
        P = json.load(open(WBT + f))
        for c in P.get(p, {}).get("copies", []): s.add(c["id"])
    s |= {os.path.basename(x)[:-3] for x in glob.glob(WT + p + "/modules/*.py")}
    s |= {os.path.basename(x)[:-5] for x in glob.glob(WT + p + "/*.yaml")}
    v = WT + p + "/variants.jsonl"
    if os.path.exists(v):
        for l in open(v):
            try: s.add(json.loads(l).get("id", ""))
            except Exception: pass
    n = [int(m.group(1)) for x in s for m in [re.fullmatch(re.escape(p) + r"-WB(\d+)", x)] if m]
    return max(n or [0])
def nxt(p, k=1): return [f"{p}-WB{used(p)+i}" for i in range(1, k + 1)]
