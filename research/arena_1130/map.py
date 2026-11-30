"""ARENA-1130 part 3: draft account map (setup id -> account) for the plan "Primary and On Deck become testing
accounts". Starts from today's homes (docs/live/assignments.json) and moves as few setups as it can to
 (1) split conflicts inside an account: parent / Workbench / RQa copies of one idea, long and short members of one
     family, pairs with daily-R correlation >= 0.75 on >= 6 shared days, pairs sharing >= 25% of symbol-days;
 (2) even out setup counts over the 8 testing accounts (Setup Generator and Graveyard keep their own setups);
 (3) keep low-rep setups (< 20 live trades) in the low-rep homes Testing B / C (owner ROLL1 2026-11-04).
Deterministic greedy; a DRAFT for the owner, not applied. Writes out/account_map.csv. Educational only - not
financial advice."""
import json, re
from collections import defaultdict
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "research" / "arena_1130" / "out"
asg = json.load(open(ROOT / "docs/live/assignments.json"))
home = {k: v["accounts"][0] for k, v in asg["setups"].items() if v["accounts"]}
pairs = pd.read_csv(OUT / "conflict_pairs.csv")
rate = pd.read_csv(OUT / "rate_tsz.csv", index_col=0)
ps = pd.read_csv(OUT / "per_setup_window.csv", index_col=0)
TEST = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf"]
LOWREP = ("explore1", "livelab")
LABEL = {"primary": "Testing H (was Primary)", "testing": "Testing G (was On Deck)", "testing2": "Testing A",
         "explore1": "Testing B", "livelab": "Testing C", "testingd": "Testing D", "testinge": "Testing E",
         "testingf": "Testing F", "gen": "Setup Generator", "graveyard": "Graveyard"}
movable = sorted(s for s, a in home.items() if a in TEST)


JSIDE = {}
try:
    _l = pd.read_pickle(__import__("sys").argv[1])
    JSIDE = {k: ("long" if v > 0.5 else "short" if v < -0.5 else "?") for k, v in _l.groupby("strategy")["side"].mean().items()}
except Exception:
    pass


def side(s):
    if JSIDE.get(s, "?") != "?":
        return JSIDE[s]
    sl = s.lower()
    return "long" if "long" in sl else "short" if "short" in sl else "?"


def parent(s):
    p = re.sub(r"-(WB\d+|RQa-\d+|X)$", "", s)
    return re.sub(r"-FD$", "", p)


def family(s):
    if s.startswith("GEN-"):
        return None
    tok = s.split("-")
    if tok[0] in ("NM", "ULT", "BEG") and len(tok) > 1:
        return tok[0] + "-" + re.sub(r"\d+$", "", tok[1])
    return re.sub(r"\d+[A-Z]?\d*$", "", tok[0]) or tok[0]


conf = defaultdict(set)
why = {}
for _, r in pairs.iterrows():
    hard = (pd.notna(r["corr"]) and r["corr"] >= 0.75 and r["shared_days"] >= 6) or r["symday_overlap"] >= 0.25
    if hard:
        conf[r["a"]].add(r["b"]); conf[r["b"]].add(r["a"])
        why[frozenset((r["a"], r["b"]))] = "corr" if (pd.notna(r["corr"]) and r["corr"] >= 0.75) else "symbol-days"
for i, a in enumerate(movable):
    for b in movable[i + 1:]:
        if parent(a) == parent(b):
            conf[a].add(b); conf[b].add(a); why.setdefault(frozenset((a, b)), "copy of one idea")
        elif family(a) and family(a) == family(b) and side(a) != side(b) and "?" not in (side(a), side(b)):
            conf[a].add(b); conf[b].add(a); why.setdefault(frozenset((a, b)), "family long/short")

trades = {s: int(ps["trades"].get(s, 0)) if s in ps.index else 0 for s in movable}
load = {s: float(rate["lots_per_week"].get(s, 0.0)) if s in rate.index else 0.0 for s in movable}
cur = {s: home[s] for s in movable}
target = -(-len(movable) // len(TEST))           # ceil


def members(a):
    return [s for s in movable if cur[s] == a]


def clash(s, a):
    return sum(1 for o in members(a) if o != s and o in conf[s])


def pick_dest(s, exclude, cap=None):
    best = None
    for a in TEST:
        if a in exclude or len(members(a)) >= (cap or target):
            continue
        if trades[s] < 20 and a not in LOWREP and any(len(members(x)) < target for x in LOWREP):
            continue                              # low-rep setups prefer the low-rep homes
        if trades[s] >= 20 and a in LOWREP:
            continue                              # graduated setups leave room in the low-rep homes
        k = (clash(s, a), sum(load[o] for o in members(a)), len(members(a)), TEST.index(a))
        if best is None or k < best[0]:
            best = (k, a)
    return None if best is None else best[1]


moves = []
# pass 1: resolve conflicts inside an account (most clashes first; a setup moves only if it clashes less where it goes)
for _ in range(400):
    order = sorted((s for s in movable if clash(s, cur[s])), key=lambda s: (-clash(s, cur[s]), -load[s], s))
    moved = False
    for s in order:
        d = pick_dest(s, {cur[s]}, target + 1)
        if d is not None and clash(s, d) < clash(s, cur[s]):
            moves.append((s, cur[s], d, "conflict: " + ", ".join(sorted({why[frozenset((s, o))] for o in members(cur[s]) if o in conf[s]}))))
            cur[s] = d
            moved = True
            break
    if not moved:
        break
# pass 2: even out counts; from the fullest account move the setup (no clash where it goes) that brings the
# receiving account's weekly lots closest to the mean, so no account carries most of the busy setups
mean_load = sum(load.values()) / len(TEST)
FIXED = {"L3-gap-slope-fromopen-FD", "NM-ETF-late-dip-di-long", "RW3-gapdn-rsi5pop-flowsell-short-FD",
         "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD"}          # Primary's 4 stay in their account (no move needed)
for _ in range(400):
    full = max(TEST, key=lambda a: (len(members(a)), -TEST.index(a)))
    if len(members(full)) <= target:
        break
    best = None
    for s in members(full):
        if s in FIXED:
            continue
        for d in TEST:
            if d == full or len(members(d)) >= target or clash(s, d):
                continue
            if trades[s] < 20 and d not in LOWREP and any(len(members(x)) < target for x in LOWREP):
                continue
            if trades[s] >= 20 and d in LOWREP:
                continue
            k = (abs(sum(load[o] for o in members(d)) + load[s] - mean_load), s)
            if best is None or k < best[0]:
                best = (k, s, d)
    if best is None:
        break
    _, s, d = best
    moves.append((s, full, d, "balance")); cur[s] = d
# pass 3: a conflict that is still inside an account is resolved by a SWAP with a setup elsewhere (both clash-free after)
def ok(s, d):
    return not ((trades[s] >= 20 and d in LOWREP) or (s in FIXED and d != cur[s]))


for _ in range(50):
    left = sorted((s for s in movable if clash(s, cur[s]) and s not in FIXED), key=lambda s: (-clash(s, cur[s]), s))
    done = False
    for s in left:
        a = cur[s]
        for d in TEST:
            if d == a or not ok(s, d):
                continue
            for o in sorted(members(d)):
                if o in FIXED or not ok(o, a):
                    continue
                cur[s], cur[o] = d, a
                if clash(s, d) == 0 and clash(o, a) == 0:
                    moves.append((s, a, d, "conflict swap")); moves.append((o, d, a, "conflict swap"))
                    done = True
                    break
                cur[s], cur[o] = a, d
            if done:
                break
        if done:
            break
    if not done:
        break

rows = []
for s in sorted(home):
    a0 = home[s]
    a1 = cur.get(s, a0)
    rows.append({"setup": s, "from": LABEL[a0], "to": LABEL[a1], "to_key": a1, "moved": a0 != a1, "side": side(s),
                 "family": family(s) or "GEN", "live_trades_1023_1127": int(ps["trades"].get(s, 0)) if s in ps.index else 0,
                 "lots_per_week_1117_1127": round(load.get(s, float(rate["lots_per_week"].get(s, 0.0)) if s in rate.index else 0.0), 1),
                 "clashes_left": clash(s, a1) if s in cur else None})
m = pd.DataFrame(rows)
m.to_csv(OUT / "account_map.csv", index=False)
summ = {LABEL[a]: {"setups": len(members(a)), "long": sum(side(s) == "long" for s in members(a)),
                   "short": sum(side(s) == "short" for s in members(a)),
                   "lots_per_week": round(sum(load[s] for s in members(a)), 0),
                   "conflicts_inside": sum(clash(s, a) for s in members(a)) // 2} for a in TEST}
before = sum(1 for i, a in enumerate(movable) for b in movable[i + 1:] if home[a] == home[b] and b in conf[a])
after = sum(1 for i, a in enumerate(movable) for b in movable[i + 1:] if cur[a] == cur[b] and b in conf[a])
res = {"target_per_account": target, "movable": len(movable), "moves": len(moves), "conflict_pairs_in_one_account_before": before,
       "after": after, "accounts": summ, "move_list": [{"setup": s, "from": LABEL[a], "to": LABEL[b], "why": w} for s, a, b, w in moves]}
(OUT / "account_map.json").write_text(json.dumps(res, indent=1))
print(json.dumps({k: v for k, v in res.items() if k != "move_list"}, indent=1))
for x in res["move_list"]:
    print(x)
