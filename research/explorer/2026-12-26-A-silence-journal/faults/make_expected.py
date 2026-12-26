"""expected.csv: one row per fault and seat, from the frozen rule table (AMENDMENTS G), the seats' windows and the UNPATCHED run's rows.
Nothing of the prototype is read here. Columns: role touched / untouched; reason = allowed numbers (0 = seat has rows, 'clean' = as in the clean run);
flag = must be there (or 'clean' = same flags as in the clean run); no_flag = must not appear; detail = text that must be in detail; ex = name + bar."""
import csv, gzip, json, os, sys
from pathlib import Path
import pandas as pd
H = Path(__file__).resolve().parent
OUT = Path("/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad/rig/t/subE07")      # the rig agent's unpatched exact run (200 names); checked against this folder's own unpatched run afterwards
sys.path.insert(0, str(H.parent / "rig"))
import rig
rig.use("/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad/run")
cfg = rig.inputs("explore1", "2026-12-07")[0]
aim = json.loads((H / "aim.json").read_text())
seats = {n: p for n, p in cfg["strategies"].items() if (p or {}).get("enabled")}
sig = pd.read_csv(OUT / "signals.csv.gz")
sig["bar"] = [json.loads(x)["bar_time"] for x in sig["info"]]
sig["bar"] = sig.bar.str[:2] + ":" + sig.bar.str[2:]
rows = {n: sorted((b, s) for b, s in zip(g.bar, g.symbol)) for n, g in sig.groupby("strategy")}
hm = lambda x: f"{int(x) // 100:02d}:{int(x) % 100:02d}"
# first and last DECISION time (a 5-minute bar is decided at its close; coded: the minute after the first / last trigger bar)
win = {n: tuple(hm(max(950, x) if i == 0 else min(1500, x)) for i, x in enumerate(p["window"])) for n, p in seats.items() if p.get("window")}
win.update({"IDX1-qqq100-0955-TQQQ-hold": ("09:50", "10:05"), "BEG-GNG-gap-and-go-long": ("09:51", "11:00"), "SR-R10F-inplay-momentum-1100": ("11:00", "11:00")})
assert set(win) == set(seats), set(seats) ^ set(win)
QQQ = {n for n, p in seats.items() if any("qqq" in str(c) for c in (p.get("context") or [])) or p.get("signal_symbol") == "QQQ"}
order = list(seats)
out = []


def add(f, n, role, reason="clean", flag="clean", no_flag="", detail="", ex="", why=""):
    out.append([f, n, role, reason, flag, no_flag, detail, ex, why])


def lost_all(n, dead):
    """The seat wrote rows in the clean run and every trigger bar falls in the dead time."""
    return bool(rows.get(n)) and all(dead(b) for b, _ in rows[n])


def one(f, seat, reason, detail, ex=""):
    for n in order:
        add(f, n, "touched", reason, "", detail=detail, ex=ex) if n == seat else add(f, n, "untouched")


one("1", aim["1"]["seat"], "1", "ModuleNotFoundError: No module named 'numba_fast'")
one("2", aim["2"]["seat"], "1", "unknown class")
for n in order:
    if n in QQQ:
        add("3", n, "touched", "9", "", detail="qqq", why="reads " + (",".join(c for c in seats[n].get("context") or [] if "qqq" in c) or "QQQ bars"))
    else:
        add("3", n, "untouched")
# 4: polls 10:30:17 .. 11:14:12 see stale data; decisions 10:30 .. 11:14
for n in order:
    a, b = win[n]
    lab = bool(seats[n].get("window"))
    if b < "10:30" or a >= "11:15":
        add("4", n, "untouched", no_flag="entries off: stale", why="window does not overlap")
    elif lost_all(n, lambda t: "10:29" <= t < "11:14"):
        add("4", n, "touched", "5", "entries off: stale", detail="entries off: stale", ex=" ".join(f"{s}@{t}" for t, s in rows[n][:3]))
    elif a >= "10:30" and b <= "11:14" and not rows.get(n):
        add("4", n, "touched", "8", "entries off: stale", detail="entries off: stale")
    else:
        add("4", n, "touched", "clean", "+entries off: stale", why="window overlaps")
for n in order:
    a, b = win[n]
    if b < "11:00":
        add("5", n, "untouched", no_flag="entries off: kill switch", why="window closed by 11:00")
    elif lost_all(n, lambda t: t >= "10:59"):
        add("5", n, "touched", "5", "entries off: kill switch", detail="entries off: kill switch", ex=" ".join(f"{s}@{t}" for t, s in rows[n][:3]))
    elif a >= "11:00":
        add("5", n, "touched", "8", "entries off: kill switch", detail="entries off: kill switch", why="window opens after the switch")
    else:
        add("5", n, "touched", "clean", "+entries off: kill switch", why="window overlaps")
adv = {}
pri = rig.inputs("explore1", "2026-12-07")[2]


def reach(n, names, t):
    p = seats[n]
    if not p.get("window") or p.get("symbols") or p.get("prefilter"):
        return None                                        # coded, ETF list or gap filter: judged by hand below
    return win[n][0] <= t <= win[n][1] and any(pri[s].adv >= p.get("min_adv", 0) for s in names)


for n in order:
    g = aim["6"]["groups"]
    r = [reach(n, x["names"], t) for x, t in zip(g, ("10:50", "11:30"))]
    if n.startswith("ULT-09"):
        add("6", n, "touched", "5", "missing or late bar", detail="missing or late bar", ex="OKLO@10:51 TEM@11:31", why="decided by the first bar after the hole")
    elif any(r):
        add("6", n, "touched", "clean", "+missing or late bar", why=f"in reach at {'10:50 ' if r[0] else ''}{'11:30' if r[1] else ''}")
    elif None in r and n.startswith("L3"):
        add("6", n, "touched", "clean", "", why="gap filter: reach not worked out; has rows")
    else:
        add("6", n, "untouched")
for n in order:
    if n.startswith("ULT-09"):
        add("7", n, "touched", "0", "lost trigger", ex="OKLO@10:52", detail="", why="keeps TEM 11:29; OKLO must be in the file's lost list as 'missing or late bar'")
    elif seats[n].get("window") and win[n][0] <= "10:50" <= win[n][1] and not seats[n].get("symbols") and not n.startswith("L3"):
        add("7", n, "touched", "clean", "+missing or late bar", why="names of the batch in reach at 10:50")
    elif n.startswith("L3") or n.startswith("BEG"):
        add("7", n, "touched", "clean", "", why="has rows; reach not worked out")
    else:
        add("7", n, "untouched")
for n in order:
    a, b = win[n]
    if a > "10:03":
        add("8", n, "untouched", no_flag="before first poll", why="window opens later")
    elif lost_all(n, lambda t: t < "10:02"):
        add("8", n, "touched", "5", "before first poll", detail="before first poll", ex=" ".join(f"{s}@{t}" for t, s in rows[n][:3]))
    elif b <= "10:03":
        add("8", n, "touched", "8", "before first poll", detail="before first poll")
    else:
        add("8", n, "touched", "clean", "+before first poll")
one("9", aim["9"]["seat"], "10", "")
hits = json.loads((H / "ult_hits.json").read_text())
one("10", aim["10"]["seat"], "6", f"{len(hits)} triggers", " ".join(f"{s}" for s, _ in hits[:3]))
for n in order:                                            # job ends at the first bar after 11:00 that the seat's mask sees (~11:05)
    a, b = win[n]
    before = [t for t, _ in rows.get(n, []) if t <= "10:59"]
    if n == aim["11"]["seat"]:
        add("11", n, "touched", "3", "", detail="ValueError: cannot convert float NaN to integer")
    elif b < "11:00" or (b == "11:00" and before):
        add("11", n, "untouched", why="settled before 11:00")
    elif before:
        add("11", n, "touched", "0", "", why="has rows from before")
    else:
        add("11", n, "touched", "5 8 12", "", why="job died inside or before its window; never LOOKED")
for n in order:
    add("12a", n, "untouched", why="clean hand-over changes nothing")
for n in order:                                            # kill -9 at 13:05; last save 12:53:16
    a, b = win[n]
    if n in rows or b < "12:54" or a > "13:05":
        add("12b", n, "untouched")
    else:
        add("12b", n, "touched", "12", "+record gap", detail="record gap")
one("13", aim["13"]["seat"], "4", "", " ".join(f"{s}@{t}" for t, s in rows[aim["13"]["seat"]][:3]))
for n in order:
    add("14a", n, "touched", "12", "silence journal failed")
for n in order:
    add("14b", n, "touched", "", "", why="no file, one log line; trading identical")
with open(H / "expected.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("fault,seat,role,reason,flag,no_flag,detail,ex,why".split(","))
    w.writerows(out)
print(len(out), pd.DataFrame(out).groupby([0, 2]).size().unstack())
for x in out:
    if x[2] == "touched" and x[0] not in ("14a", "14b"):
        print(x[0], x[1][:34], *x[3:], sep=" | ")
