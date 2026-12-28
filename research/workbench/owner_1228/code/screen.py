"""FIT-half screen (C3-WB rule 3): every single part of the menu (parts.py) on the replay of the parent's FIT sessions
only (first ceil(D/2) live traded sessions; sessions from its first live day to the last fit day). Pre-registers up to
2 single-part copies + 1 two-part combination per parent, chosen by a fixed rule BEFORE any check / 2-year scoring.
Usage: cwd = engine root; python screen.py OUT.json [parents...]. Educational only - not financial advice."""
import json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import evalx as E
import parts
SP = E.SP
split = json.load(open(SP / "split.json"))


# owner_1228: the ST7 modules keep their thresholds in FILTERS (no CONDS list) - listed here so the menu can tighten
# each by its standard 10% / 20% step (v = 0 -> steps 0.1 / 0.2). CWT05: flush depth m and volume climax v live inside
# cwt_live_lib on the flush bar (not a raw-hit feature) -> not scoreable by E1, left out (not counted).
EXTRA_CONDS = {"ST7-rsi50dn-long-pm-t1s1-FD": [("rsi", "<=", 30.0), ("fromOpen", "<", -1.0), ("buyPressure", ">", 0.0)],
               "ST7-rsi50dn-long-pm-t1s1-FD-WB1": [("rsi", "<=", 30.0), ("fromOpen", "<", -1.0), ("buyPressure", ">", 0.0)]}
# WB1's own gate (SPY since 09:50 <= +0.10%) tightened by the menu's index steps 0.10 / 0.20
EXTRA_PARTS = {"ST7-rsi50dn-long-pm-t1s1-FD-WB1": [
    ("G-spy950-0.10", "G", "tighten SPY since 09:50 <= +0.10% -> <= 0.00% (0.10)", {"gates": [("spy_since950", "<=", 0.0)]}),
    ("G-spy950-0.20", "G", "tighten SPY since 09:50 <= +0.10% -> <= -0.10% (0.20)", {"gates": [("spy_since950", "<=", -0.10)]})]}


def conds_of(st):
    if st["setup"] in EXTRA_CONDS:
        return EXTRA_CONDS[st["setup"]]
    src = open(E.W.ROOT / st["module"]).read()
    m = re.search(r"CONDS = \[(.*?)\n\]", src, re.S)
    if not m:
        return []
    return [(a, b, float(c)) for a, b, c in re.findall(r"\('(\w+)', '([<>=]+)', (-?[\d.e+-]+)\)", m.group(1))]


def sessions():
    import glob
    fs = sorted(glob.glob(str(E.B.DATA / "context" / "month=*.parquet"))) + sorted(glob.glob(str(SP / "ctx_new_month=*.parquet")))
    d = sorted(set(pd.concat([pd.read_parquet(p, columns=["date"]) for p in fs]).date.astype(str)))
    return [x for x in d if x >= E.LIVE_FIRST]


def merge(a, b):
    out = dict(a)
    for k, v in b.items():
        if k == "gates":
            out["gates"] = list(a.get("gates", [])) + list(v)
        elif k in out and k != "parent":
            return None
        else:
            out[k] = v
    return out


def keyof(pid):
    if pid.startswith(("E-geom", "E-trail")):
        return "geom"
    if pid.startswith("E-r-"):
        return "r"
    m = re.match(r"G-(\w+?)-(10%|20%|0\.\d+)$", pid)
    if m:
        return "cond:" + m.group(1)
    return {"G-win-late": "win", "G-win-early": "win", "G-win-late90": "win", "G-win-early90": "win", "G-win-late15": "win", "G-win-early15": "win",
            "E-stop-wide": "stop", "E-stop-tight": "stop", "E-tgt-up": "tgt", "E-tgt-dn": "tgt", "E-tgt15": "tgt",
            "E-tgt2": "tgt", "E-ts60": "ts", "E-ts30np": "ts", "E-ts-long": "ts", "E-ts-short": "ts",
            "G-spy-with": "spy", "G-spy-against": "spy", "G-gapdir-with": "gap", "G-gapdir-against": "gap",
            "G-ext-fo": "fo", "G-noext-fo": "fo", "G-vwap-side": "vwap", "G-vwap-other": "vwap",
            "G-atr-lo": "atr", "G-atr-hi": "atr"}.get(pid, pid)


def run(parents, out):
    E.set_ctx950()
    H = E.load_hits()
    H = H[H.date >= E.LIVE_FIRST]
    S = sessions()
    res = json.load(open(out)) if Path(out).exists() else {}
    for p in parents:
        if p in res:
            continue
        sp = split[p]; st = E.INV[p]
        fitd = [d for d in S if sp["first"] <= d <= sp["fit_last"]]
        h = H[(H.setup == p) & H.date.isin(fitd)]
        proven = sp["proven"]; la = sp["live_all"]["avg"]
        menu = parts.menu(st, conds_of(st), proven, la, comeback=bool(sp.get("comeback")))
        # owner_1228 (as GY-REVIEW 1212): small losing parents (< 100 live trades) -> C3-WB rule 1: ONE threshold or gate step per copy;
        # the menu is the G family only and no 2-part combination is formed.
        menu = [m for m in menu if m[1] == "G"] + EXTRA_PARTS.get(p, [])
        # GY-REVIEW 1219: a gate on a feature the raw hits do not carry (e.g. a module-only input such as slope6_atr)
        # cannot be scored by E1 -> left out of the menu and listed (not counted as a configuration).
        skipped = [m[0] for m in menu if any(g[0] not in H.columns and g[0] not in ("dow", "spy_since950", "qqq_since950") for g in m[3].get("gates", []))]
        menu = [m for m in menu if m[0] not in skipped]
        specs = {"PARENT": {"parent": p}}
        for pid, fam, txt, d in menu:
            specs[pid] = merge({"parent": p}, d)
        T = []
        for k, sp_ in specs.items():
            t = E.build(h, sp_)
            T.append(t.assign(var=k))
        T = pd.concat(T, ignore_index=True)
        T = E.walk_all(T) if len(T) else T
        Sd = E.scored(T) if len(T) else T
        st_ = {k: E.stats(Sd[Sd["var"] == k]) if len(Sd) else E.stats(None) for k in specs}
        par = st_["PARENT"]
        nmin = max(8, int(0.4 * (par["n"] or 0)))
        rows = []
        for pid, fam, txt, d in menu:
            c = st_[pid]
            ok = c["n"] >= nmin and par["n"] and c["avg"] is not None and c["avg"] >= par["avg"] + 0.02 \
                and (par["wo"] is None or (c["wo"] is not None and c["wo"] >= par["wo"]))
            sc = (c["avg"] - par["avg"]) + ((c["wo"] - par["wo"]) if (c["wo"] is not None and par["wo"] is not None) else 0) if c["n"] and par["n"] else -9
            rows.append(dict(pid=pid, fam=fam, txt=txt, delta=d, stats=c, ok=bool(ok), score=round(sc, 4)))
        rows.sort(key=lambda r: -r["score"])
        pick, used = [], set()
        # comebacks (owner GY-REVIEW 1204: "prefer gate copies"): qualifying G parts are taken before E parts
        order_ = sorted(rows, key=lambda r: (r["fam"] != "G", -r["score"])) if sp.get("comeback") else rows
        for r in order_:
            if r["ok"] and keyof(r["pid"]) not in used:
                pick.append(r); used.add(keyof(r["pid"]))
            if len(pick) == 2:
                break
        combo = None
        n_cfg = len(specs)
        if len(pick) == 2 and False:  # GY-REVIEW 1212: no combinations (C3-WB rule 1)
            cs = merge(merge({"parent": p}, pick[0]["delta"]), pick[1]["delta"])
            if cs:
                t = E.build(h, cs).assign(var="COMBO")
                if len(t):
                    c = E.stats(E.scored(E.walk_all(t)))
                    n_cfg += 1
                    best = max(pick[0]["stats"]["avg"], pick[1]["stats"]["avg"])
                    if c["n"] >= nmin and c["avg"] is not None and c["avg"] > best and (c["wo"] or -9) >= max(pick[0]["stats"]["wo"] or -9, pick[1]["stats"]["wo"] or -9) - 0.02:
                        combo = dict(pids=[pick[0]["pid"], pick[1]["pid"]], spec=cs, stats=c)
                    else:
                        combo = dict(pids=[pick[0]["pid"], pick[1]["pid"]], spec=cs, stats=c, rejected=True)
        res[p] = dict(skipped_parts=skipped, fit_sessions=len(fitd), fit_first=fitd[0] if fitd else None, fit_last=sp["fit_last"], proven=proven,
                      parent_fit=par, n_configs=n_cfg, menu=rows, picks=[r["pid"] for r in pick], combo=combo)
        print(p[:44], "fit", par, "picks", [(r["pid"], r["stats"]["avg"], r["stats"]["wo"], r["stats"]["n"]) for r in pick],
              "combo", None if not combo else (combo.get("rejected"), combo["stats"]["avg"]), flush=True)
        json.dump(res, open(out, "w"), indent=1, default=str)


if __name__ == "__main__":
    out = sys.argv[1]
    ps = sys.argv[2:] or list(split)
    run(ps, out)
