"""WB-U-1217 FIT screen (owner 2026-12-17: make GEN-261023-07 / GEN-261020-09 more universal between bull and bear days).
Reuses the wb_top25_1216 engine unchanged (evalx.build / walk_all / scored / stats; parts.menu) on the FIT sessions only.
Parents are NEVER changed (owner 2026-12-17): only new copies are pre-registered.

Candidates per parent (all through the identical pipeline):
  PARENT          = the live module (raw hits of the parent's own mask)
  RECON           = superset module (market gate removed) + the parent's gate re-applied (must equal PARENT: sanity)
  gate options    = superset + widened market gate (the study's point)
  gate x part     = gate option + ONE compensating part from the 1204 menu (parts.py), market-state parts excluded
                    (SPY / QQQ / breadth gates would re-impose a market toggle); proven parent -> exit / frequency parts
                    only (C3-WB rule 1; the owner's one-time override covers only the market gate of a COPY of GEN-261020-09)
Pick rule (fixed before any scoring; FIT only):
  widening: copy FIT trades on the parent's opposite day type (SPY open->close; 261023-07: down < -0.3%; 261020-09:
            up > +0.3%) > parent's FIT trades on that day type;
  tier A (wb_top25_1216 rule): n >= max(8, 40% parent FIT n), avg >= parent avg + 0.02, avg w/o best day >= parent's;
  tier B (fallback, only if tier A leaves a copy slot empty): n as A, avg meets the parent (>= parent - 0.01 or >= 95%),
            w/o best day not worse than parent by > max(0.02, 10%);
  ranked by (avg gain + w/o-best gain); copy 1 = best; copy 2 = best with a DIFFERENT gate threshold (else none).
Usage: cwd = WBT/root; WBT=... python screen_u.py OUT.json. Educational only - not financial advice."""
import json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import evalx as E
import parts
from screen import conds_of, sessions, merge
SP = E.SP
split = json.load(open(SP / "split.json"))

P07 = "GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long"
P09 = "GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long"
GATE = {
    P07: dict(col="breadth64", cond="breadth", op=">", parent=0.7, opts=[0.6, 0.5, 0.3, None], opposite="down",
              txt="market breadth gate (share of stocks above VWAP) > {v}"),
    P09: dict(col="qqq64", cond="qqq_fo", op="<", parent=-0.3, opts=[-0.15, 0.0, 0.3, None], opposite="up",
              txt="QQQ from its open < {v}%"),
}
MARKET_PARTS = ("G-spy-with", "G-spy-against", "G-qqq-with", "G-spy-strong", "G-spy-noadverse", "G-breadth-with")


def gate_spec(p, v):
    g = GATE[p]
    s = {"parent": p + "::NOGATE"}
    if v is not None:
        s["gates"] = [(g["col"], g["op"], v)]
    return s


def gate_text(p, v):
    g = GATE[p]
    u = "%" if g["cond"] == "qqq_fo" else ""
    if v is None:
        return f"market gate removed ({g['cond']} {g['op']} {g['parent']:g}{u} dropped)"
    return f"market gate widened: {g['cond']} {g['op']} {g['parent']:g}{u} -> {g['op']} {v:g}{u}"


def daytype():
    b = E.bars_for("SPY", "2024-10-01", "2026-12-31")
    d = b.groupby(b.index.date.astype(str)).agg(o=("open", "first"), c=("close", "last"))
    r = (d.c / d.o - 1) * 100
    return pd.Series(np.where(r > 0.3, "up", np.where(r < -0.3, "down", "flat")), index=r.index), r


def split_stats(t, DT):
    out = {}
    for k in ("up", "flat", "down"):
        x = t[t.date.map(DT) == k] if len(t) else t
        out[k] = dict(n=int(len(x)), R=round(float(x.r.sum()), 2) if len(x) else 0.0,
                      avg=round(float(x.r.mean()), 4) if len(x) else None)
    return out


def run(out):
    E.set_ctx950()
    DT, _ = daytype()
    H = E.load_hits()
    H = H[H.date >= E.LIVE_FIRST]
    S = sessions()
    res = {}
    for p in (P07, P09):
        sp = split[p]; st = E.INV[p]; g = GATE[p]
        fitd = [d for d in S if sp["first"] <= d <= sp["fit_last"]]
        h = H[H.setup.isin([p, p + "::NOGATE"]) & H.date.isin(fitd)]
        proven = sp["proven"]
        conds = [c for c in conds_of(st) if c[0] != g["cond"]]
        menu = [m for m in parts.menu(st, conds, proven, sp["live_all"]["avg"]) if m[0] not in MARKET_PARTS]
        specs = {"PARENT": {"parent": p}, "RECON": gate_spec(p, g["parent"])}
        meta = {}
        for v in g["opts"]:
            gk = f"GATE[{v}]"
            specs[gk] = gate_spec(p, v); meta[gk] = dict(gate=v, part=None, txt=gate_text(p, v), fam="GATE")
            for pid, fam, txt, d in menu:
                k = f"{gk}+{pid}"
                m = merge(gate_spec(p, v), d)
                if m is None:
                    continue
                specs[k] = m; meta[k] = dict(gate=v, part=pid, txt=gate_text(p, v) + " + " + txt, fam=fam)
        T = [E.build(h, s_).assign(var=k) for k, s_ in specs.items()]
        T = pd.concat([t for t in T if len(t)], ignore_index=True)
        Sd = E.scored(E.walk_all(T))
        st_ = {k: E.stats(Sd[Sd["var"] == k]) for k in specs}
        for k in specs:
            st_[k]["daytype"] = split_stats(Sd[Sd["var"] == k], DT)
        par = st_["PARENT"]
        a_, b_ = Sd[Sd["var"] == "PARENT"], Sd[Sd["var"] == "RECON"]
        recon_ok = len(a_) == len(b_) and np.allclose(np.sort(a_.r.to_numpy()), np.sort(b_.r.to_numpy()))
        nmin = max(8, int(0.4 * (par["n"] or 0)))
        opp = g["opposite"]; par_opp = par["daytype"][opp]["n"]
        rows = []
        for k, mt in meta.items():
            c = st_[k]
            widen = c["daytype"][opp]["n"] > par_opp
            okn = c["n"] >= nmin and c["avg"] is not None and par["n"]
            A = bool(okn and widen and c["avg"] >= par["avg"] + 0.02 and (par["wo"] is None or (c["wo"] is not None and c["wo"] >= par["wo"])))
            meets = okn and (c["avg"] >= par["avg"] - 0.01 or (par["avg"] > 0 and c["avg"] >= 0.95 * par["avg"]))
            wo_ok = par["wo"] is None or (c["wo"] is not None and c["wo"] >= par["wo"] - max(0.02, 0.10 * abs(par["wo"])))
            Bt = bool(widen and meets and wo_ok)
            sc = (c["avg"] - par["avg"]) + ((c["wo"] - par["wo"]) if (c["wo"] is not None and par["wo"] is not None) else 0) if c["n"] and par["n"] else -9
            rows.append(dict(key=k, **mt, stats=c, widen=bool(widen), tierA=A, tierB=Bt, score=round(float(sc), 4)))
        rows.sort(key=lambda r: -r["score"])
        pick = []
        for tier in ("tierA", "tierB"):
            for r in rows:
                if len(pick) == 2:
                    break
                if r[tier] and r["key"] not in [x["key"] for x in pick] and all(x["gate"] != r["gate"] for x in pick):
                    pick.append(dict(r, tier=tier[-1]))
        res[p] = dict(fit_sessions=len(fitd), fit_first=fitd[0], fit_last=sp["fit_last"], proven=proven, nmin=nmin,
                      opposite=opp, parent_fit=par, recon=st_["RECON"], recon_ok=bool(recon_ok),
                      n_configs=len(specs) - 1,   # RECON is a sanity duplicate of PARENT, not a configuration
                      menu_parts=[m[0] for m in menu], rows=rows, picks=pick)
        print(p[:12], "fit", {k: par[k] for k in ("n", "avg", "wo", "worst")}, par["daytype"], "recon_ok", recon_ok, "configs", len(specs) - 1, flush=True)
        for r in rows[:12]:
            print("   ", r["key"][:40], {k: r["stats"][k] for k in ("n", "avg", "wo", "worst")}, r["stats"]["daytype"][opp], "A" if r["tierA"] else "", "B" if r["tierB"] else "", r["score"], flush=True)
        print("  picks", [(x["key"], x["tier"]) for x in pick], flush=True)
        json.dump(res, open(out, "w"), indent=1, default=str)


if __name__ == "__main__":
    run(sys.argv[1])
