# Per-symbol lab decision-bar audit from the poll logs (poll_record: lm, late, miss, exp). Git objects, read-only.
# For each account-day, each symbol in the account's Live-signal symbol set, each lab decision bar b (09:49..14:59, x4/x9):
#   HIT     some non-stale poll had this symbol's latest bar == b  (evaluated, the GX1 rule)
#   LOSTP   never latest, and the bar counts of the bracketing polls prove b existed (dn == dm)  -> provably lost
#   ABSENT  bracketing polls prove the symbol had exactly one new bar, at L2 (b absent; lab rule decides the bucket at the next bar)
#   AMBIG   never latest, counts do not decide (some minute(s) missing)  ;  NOBAR: no new bar across b (no trade, nothing to decide)
#   UNK     no poll before or after b with this symbol
# Educational only - not financial advice.
import subprocess, gzip, json, sys, numpy as np, pandas as pd
D = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r3/livelost/"
G = ["git", "-C", "/home/user/MCF"]
ACC = {"primary": "mcf-data", **{k: f"mcf-data-{k}" for k in ["testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]}}
accs = sys.argv[1].split(",") if len(sys.argv) > 1 else list(ACC)
sg = pd.read_csv(D + "sigs.csv.gz", usecols=["run_id", "account", "symbol"])
SYM = {a: set(x.symbol.dropna()) for a, x in sg[sg.run_id == 1].groupby("account")}
def hm(s): return int(s[:2]) * 60 + int(s[2:4]) if ":" not in s else int(s[:2]) * 60 + int(s[3:5])
BARS = [m for m in range(589, 900) if m % 5 == 4]
out = []
for a in accs:
    br = ACC[a]; S = SYM.get(a, set())
    ls = subprocess.run(G + ["ls-tree", "-r", f"origin/{br}", "polls/"], capture_output=True, text=True).stdout.splitlines()
    objs = sorted([(l.split("\t")[1], l.split()[2]) for l in ls])
    objs = [(p, o) for p, o in objs if "2026-10-06" <= p.split("/")[1] <= "2026-12-21"]
    p = subprocess.Popen(G + ["cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    p.stdin.write(("\n".join(o for _, o in objs) + "\n").encode()); p.stdin.close()
    byday = {}
    for path, o in objs:
        hdr = p.stdout.readline().split(); n = int(hdr[2]); raw = p.stdout.read(n); p.stdout.read(1)
        try: txt = gzip.decompress(raw).decode()
        except Exception: continue
        byday.setdefault(path.split("/")[1], []).extend(txt.splitlines())
    p.wait()
    for day, lines in sorted(byday.items()):
        recs = {}
        for line in lines:
            try: j = json.loads(line)
            except Exception: continue
            if j.get("stale") or not j.get("lm"): continue
            recs[j["t"]] = j
        if not recs: continue
        seq = {s: [] for s in S}   # symbol -> [(L, n)] in poll order
        for t in sorted(recs):
            j = recs[t]; lm = hm(j["lm"]); exp = int(j.get("exp") or 0)
            Lof = {}
            for k, ss in (j.get("late") or {}).items():
                for s in ss:
                    if s in S: Lof[s] = hm(k)
            kof = {}
            for k, ss in (j.get("miss") or {}).items():
                for s in ss:
                    if s in S: kof[s] = int(k)
            none = set(j.get("none") or []); trunc = (j.get("none_n") or 0) > len(none)
            for s in S:
                if s in none: continue
                if s not in Lof and s not in kof and trunc and exp > 0:
                    pass   # cannot tell "no bars" (truncated none list) from "fresh, full": treat as fresh full (got)
                L = Lof.get(s, lm); nb = exp - kof.get(s, 0)
                if nb <= 0: continue
                seq[s].append((L, nb))
        cnt = {b: dict(HIT=0, LOSTP=0, ABSENT=0, AMBIG=0, NOBAR=0, UNK=0) for b in BARS}
        for s, q in seq.items():
            if not q: continue
            Ls = np.array([x[0] for x in q]); Ns = np.array([x[1] for x in q]); setL = set(Ls.tolist())
            for b in BARS:
                if b in setL: cnt[b]["HIT"] += 1; continue
                before = np.flatnonzero(Ls < b); after = np.flatnonzero(Ls > b)
                if not len(before) or not len(after): cnt[b]["UNK"] += 1; continue
                i1, i2 = before[-1], after[0]
                if i2 < i1: cnt[b]["UNK"] += 1; continue
                dn, dm = Ns[i2] - Ns[i1], Ls[i2] - Ls[i1]
                if dn <= 0: cnt[b]["NOBAR"] += 1
                elif dn == dm: cnt[b]["LOSTP"] += 1
                elif dn == 1: cnt[b]["ABSENT"] += 1
                else: cnt[b]["AMBIG"] += 1
        for b in BARS:
            out.append(dict(account=a, day=day, bar=b, nsym=len(S), **cnt[b]))
    print(a, len(byday), flush=True)
pd.DataFrame(out).to_csv(D + f"symbars_{'_'.join(accs) if len(accs) < 10 else 'all'}.csv.gz", index=False)
