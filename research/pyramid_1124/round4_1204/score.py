"""Pyramid round 4 scoring (rules fixed in PREREG.md). Reads scan.py outputs, writes results.json + tables to stdout.
    python score.py SCANDIR OUT.json
Educational only - not financial advice."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r4lib as L  # noqa: E402

NDRAW = 50
CFGS = ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "D1", "D2", "D3", "D4", "D5"]
WINS = ("FIT", "CHECK", "T2")


def sessions():
    out = {}
    for w in WINS:
        ms = L.months("T2") if w == "T2" else L.months(w)
        ds = set()
        for m in ms:
            L.HL.DATA = L.T2DATA if m <= "2024-09" else L.T1DATA
            c = L.HL.load_context(m)
            ds |= set(c["date"].astype(str))
        out[w] = max(1, len([d for d in ds if L.split_of([d])[0] == w]))
    return out


def be_win(x):
    """break-even win% for the realised geometry (t1s1): (1 + avg cost) / 2."""
    c = (x["gross"] - x["net"]).mean()
    return round((1 + c) / 2, 3)


def rand_pct(x):
    r = x[[f"rd{k}" for k in range(NDRAW)]].to_numpy(float)
    ok = np.isfinite(r).all(1)
    if ok.sum() < 5:
        return None
    dist = r[ok].mean(0); a = x["net"].to_numpy()[ok].mean()
    return round(float((dist < a).mean() * 100), 1)


def card(x, fam, S):
    o = {}
    for w in WINS:
        xw = x[x.split == w]
        st = L.dstats(xw.net, xw.date)
        if len(xw):
            st.update(lr8=round(xw.net8.mean(), 4), gross=round(xw.gross.mean(), 4), win=round((xw.net > 0).mean(), 3),
                      be_win=be_win(xw), per_session=round(len(xw) / S[w], 3), rand_pct=rand_pct(xw),
                      h1=None)
            # book proxy: daily R correlation and R on the family's 10 worst days
            fd = fam[fam.split == w].groupby("date").net.sum()
            cd = xw.groupby("date").net.sum()
            alld = sorted(set(fd.index) | set(cd.index))
            a = fd.reindex(alld, fill_value=0); b = cd.reindex(alld, fill_value=0)
            st["corr_book"] = round(float(np.corrcoef(a, b)[0, 1]), 3) if len(alld) > 5 and b.std() > 0 else None
            worst = fd.nsmallest(10).index
            st["r_on_book_worst10"] = round(float(cd.reindex(worst, fill_value=0).sum()), 2)
            fsd = set(zip(fam[fam.split == w].symbol, fam[fam.split == w].date))
            xsd = set(zip(xw.symbol, xw.date))
            st["overlap_book"] = round(len(xsd & fsd) / max(len(xsd), 1), 3)
            yrs = pd.to_datetime(xw.date).dt.year
            st["by_year"] = {int(y): round(float(v), 4) for y, v in xw.net.groupby(yrs).mean().items()}
        o[w] = st
    return o


def tier(c):
    F, C, T = c["FIT"], c["CHECK"], c["T2"]
    if not (F.get("n", 0) and F.get("avg", -1) > 0 and (F.get("wo_best") or -1) > 0):
        return "FAIL", "not a finalist (FIT avg or FIT w/o best day <= 0)"
    def good(s):
        return s.get("n", 0) and s.get("avg", -1) > 0 and (s.get("wo_best") or -1) > 0
    def bs(s):
        return s.get("best_share") is not None and s["best_share"] < 0.5
    if not (good(C) and good(T) and bs(C) and bs(T)):
        return "FAIL", "finalist; fails CHECK/T2 avg, w/o best day or best-day share"
    a = all((s.get("wo_top2") or -1) > 0 and (s.get("day_t") or 0) >= 1.5 and s.get("lr8", -1) > 0
            and s.get("overlap_book", 1) <= 0.5 and (s.get("rand_pct") or 0) >= 95 for s in (C, T))
    vol = (C["n"] + F["n"]) / (C["n"] / C["per_session"] + F["n"] / F["per_session"]) >= 0.3
    return ("TIER A" if a and vol else "TIER B"), ("all bars" if a and vol else "positive both windows; t/volume/control short")


def gate(x, side):
    u = x["uvxy_ret"].to_numpy(float)
    keep = (u <= 0) if side == 1 else (u >= 0)
    keep &= np.isfinite(u)
    return keep


if __name__ == "__main__":
    d = Path(sys.argv[1])
    T = pd.concat([pd.read_parquet(p) for p in sorted(d.glob("trades_*.parquet"))], ignore_index=True)
    F = pd.concat([pd.read_parquet(p) for p in sorted(d.glob("fam_*.parquet"))], ignore_index=True)
    G = pd.concat([pd.read_parquet(p) for p in sorted(d.glob("trig_*.parquet"))], ignore_index=True) if list(d.glob("trig_*")) else pd.DataFrame()
    for t in (T, F):
        L.no_locked(t.date.unique())
    S = sessions()
    res = {"sessions": S, "cfg": {}, "controls": {}, "book": {}, "gateA": {}}
    res["family"] = card(F.assign(cfg="FAM"), F, S)
    for c in CFGS + ["D1_C12", "D2_C12", "D3_C12"]:
        x = T[T.cfg == c]
        cd = card(x, F, S)
        if c in CFGS:
            cd["tier"], cd["why"] = tier(cd)
            res["cfg"][c] = cd
        else:
            res["controls"][c] = cd
    if len(G):
        res["triggers"] = {w: {k: int(v) for k, v in G[G.split == w].trig.value_counts().items()} for w in WINS}
    # lane C book test: family alone vs family + D arm (1R per lot)
    for c in ("D1", "D2", "D3"):
        x = T[T.cfg == c]
        bk = {}
        for w in WINS:
            fd = F[F.split == w].groupby("date").net.sum()
            xd = x[x.split == w].groupby("date").net.sum().reindex(fd.index, fill_value=0)
            both = fd + xd
            bk[w] = dict(fam_avg_day=round(fd.mean(), 3), book_avg_day=round(both.mean(), 3),
                         fam_worst5=round(fd.nsmallest(5).mean(), 2), book_worst5=round(both.nsmallest(5).mean(), 2),
                         fam_le_m10=int((fd <= -10).sum()), book_le_m10=int((both <= -10).sum()))
        res["book"][c] = bk
    # lane A' gate
    rng = np.random.default_rng(7)
    for gname, side in (("A1", 1), ("A2", -1)):
        out = {}
        for c in CFGS:
            x = T[(T.cfg == c) & (T.side == side)]
            if not len(x):
                continue
            k = gate(x, side)
            per = {}
            for w in WINS:
                xw = x[x.split == w]; kw = k[(x.split == w).to_numpy()]
                if len(xw) < 10 or kw.sum() < 5:
                    continue
                base, gated = xw.net.mean(), xw.net[kw].mean()
                frac = kw.mean()
                rnd = [xw.net.to_numpy()[rng.random(len(xw)) < frac].mean() for _ in range(50)]
                st = L.dstats(xw.net[kw], xw.date[kw])
                per[w] = dict(n=int(kw.sum()), base=round(base, 4), gated=round(gated, 4), kept=round(frac, 3),
                              rand_pct=round(float((np.array(rnd) < gated).mean() * 100), 1), day_t=st.get("day_t"))
            out[c] = per
        res["gateA"][gname] = out
    json.dump(res, open(sys.argv[2], "w"), indent=1, default=float)
    # print compact table
    for c, cd in res["cfg"].items():
        row = [c, cd["tier"]]
        for w in WINS:
            s = cd[w]
            row.append(f"{w}: n{s.get('n',0)} {s.get('per_session','')}/s avg {s.get('avg','')} lr8 {s.get('lr8','')} "
                       f"g {s.get('gross','')} wo {s.get('wo_best','')} wo2 {s.get('wo_top2','')} bs {s.get('best_share','')} "
                       f"t {s.get('day_t','')} rp {s.get('rand_pct','')} ov {s.get('overlap_book','')}")
        print(" | ".join(map(str, row)))
