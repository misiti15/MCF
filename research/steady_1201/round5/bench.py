"""STEADY_1201 ROUND 5 bench: historical signals + outcomes for every lab setup that is live today (and the Graveyard),
with point-in-time gate features at the signal bar.

Simulator = research/bdi/1104/bt_all.py logic (the MCF 2-year lab bench): module.mask(frame) on the setup_lab 5-minute
frames (+ lab context columns), YAML window / min_adv / prefilter / refire chain, entry at the signal bar's close,
walk on the 5-minute path after the entry bar, stop first, flat 15:55. Extensions here (documented, applied to every
setup alike): geometries hold (stop 1R, no target) and holdtr (stop 1R, trail 1R once +1R) as LabStrategy.GEOMS /
TRAIL; outputs gross R in stop units, the stop width in bps and the exit kind, so LIVE-L is charged later
(score-time, research/steady_1201/round4/common.livel).

Inventory: docs/live/assignments.json (asof 2026-12-02); config block = default.yaml block merged with the account
file block. Covered = type lab, no symbol allow-list, geom in t1s1/t05s1/t1s05/t05s05/hold/holdtr, module loads, no
daily-only context column (spy_prng / disp_prev are not in the 2-year context tables).

    python bench.py inventory
    python bench.py open <outdir> [procs]                    FIT + CHECK months from the 2-year frames (read-only)
Educational only - not financial advice."""
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HIST = Path(os.environ.get("R5HIST", "/home/user/MCF/research/history2y/data"))   # read-only 2-year frames
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research" / "history2y"))
sys.path.insert(0, str(ROOT / "research" / "bdi" / "gates1021" / "scripts"))
assert not os.environ.get("MCF_HIST_ALLOW_LOCKED"), "round5 never reads the locked block"
import lib  # noqa: E402
lib.DATA = HIST
from common import chain, load_mod, no_locked  # noqa: E402

HT = Path(os.environ.get("R5HT", "/home/user/MCF/research/bdi/cwt/test_b/data/headtail.parquet"))
GEOMS = {"t1s1": (1.0, 1.0), "t05s1": (0.5, 1.0), "t1s05": (1.0, 0.5), "t05s05": (0.5, 0.5),
         "hold": (None, 1.0), "holdtr": (None, 1.0)}
FILES = {"primary": None, "testing": "account_testing.yaml", "testing2": "account_testing2.yaml",
         "testingd": "account_testingd.yaml", "testinge": "account_testinge.yaml", "testingf": "account_testingf.yaml",
         "explore1": "account_explore1.yaml", "livelab": "account_livelab.yaml", "gen": "account_gen.yaml",
         "graveyard": "account_graveyard.yaml"}
SECTORS = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC"]
FEAT_ROW = ["atr_d", "close", "gap", "vwapDistPct", "fromOpen", "rsi", "rsi5", "volumeRatio", "adv20", "heat", "r30_own",
            "spy_fo", "qqq_fo", "breadth", "breadth_open", "qqq_vwap"]


def family(name: str) -> str:
    n = name.upper()
    for p in ("GEN", "CWT", "ULT", "ETFDISP", "IDX", "NM", "RW", "MF", "NS", "ST", "L3", "PDL", "VID", "BEG", "WILD", "SK"):
        if n.startswith(p):
            return p
    return n.split("-")[0][:6]


def inventory() -> pd.DataFrame:
    asg = json.load(open(ROOT / "docs" / "live" / "assignments.json"))["accounts"]
    dflt = (yaml.safe_load((ROOT / "config" / "default.yaml").read_text()) or {}).get("strategies") or {}
    rows, seen = [], set()
    order = [a for a in asg if a != "graveyard"] + ["graveyard"]
    for acct in order:
        f = FILES.get(acct)
        st = dflt if f is None else ((yaml.safe_load((ROOT / "config" / f).read_text()) or {}).get("strategies") or {})
        for name in asg[acct]:
            if name in seen:
                continue
            seen.add(name)
            p = {**(dflt.get(name) or {}), **(st.get(name) or {})}
            r = dict(account=acct, active=acct != "graveyard", setup=name, family=family(name), type=p.get("type", "classic"),
                     module=p.get("module"), covered=False, why="")
            ctx = p.get("context")
            ctxl = [] if not ctx or ctx is True else ([ctx] if isinstance(ctx, str) else list(ctx))
            if r["type"] != "lab":
                r["why"] = f"type {r['type']}"
            elif p.get("symbols"):
                r["why"] = "symbol allow-list"
            elif any(c in ("spy_prng", "disp_prev") for c in ctxl):
                r["why"] = "daily context column not in 2-year tables"
            else:
                try:
                    m = load_mod(name, p["module"])
                    g = p.get("geom") or getattr(m, "GEOM", "t1s1")
                    if g not in GEOMS:
                        r["why"] = f"geom {g}"
                    else:
                        w = p.get("window") or [950, 1500]
                        r.update(covered=True, side=m.SIDE, geom=g, w_lo=int(w[0]), w_hi=int(w[1]),
                                 min_adv=float(p.get("min_adv", 0) or 0), refire=bool(p.get("refire", False)),
                                 cooldown=int(p.get("refire_cooldown", 1)), prefilter=p.get("prefilter") or "")
                except Exception as e:  # noqa: BLE001
                    r["why"] = f"load: {type(e).__name__}"
            rows.append(r)
    return pd.DataFrame(rows)


def walk(h, l, c, tod, entry, s, R, up, dn, trail, flat=1555):
    """Stop first (conservative inside a bar); target up*R (None = no target); trail (holdtr): once the best close-side
    excursion reached +1R the stop trails 1R behind the best high (long) / low (short), updated after the bar."""
    stop = entry - s * dn * R
    tgt = None if up is None else entry + s * up * R
    best = entry
    for k in range(len(c)):
        if tod[k] > flat:
            break
        if (s == 1 and l[k] <= stop) or (s == -1 and h[k] >= stop):
            return stop, tod[k], 1
        if tgt is not None and ((s == 1 and h[k] >= tgt) or (s == -1 and l[k] <= tgt)):
            return tgt, tod[k], 2
        if tod[k] == flat:
            return c[k], tod[k], 0
        if trail:
            best = max(best, h[k]) if s == 1 else min(best, l[k])
            if s * (best - entry) >= R:
                stop = max(stop, best - R) if s == 1 else min(stop, best + R)
    k = max(0, min(len(c), np.searchsorted(tod, flat, side="right")) - 1)
    return (c[k], tod[k], 0) if len(c) else (entry, flat, 0)


def market_table(f: pd.DataFrame) -> pd.DataFrame:
    """Per (date, tod): SPY vwap side, VXX and the 11 sector ETFs' 30-minute return (close vs 6 bars earlier, same day),
    all as of the bar close (point-in-time)."""
    out = None
    for sym in ["SPY", "VXX"] + SECTORS:
        g = f.loc[f.symbol == sym, ["date", "tod", "close", "vwapDistPct", "fromOpen"]].copy()
        if not len(g):
            continue
        g["r30"] = (g.close / g.groupby("date").close.shift(6) - 1) * 100
        g["r30"] = g["r30"].fillna(g["fromOpen"])        # before 10:20: return since the open (< 30 min, point-in-time)
        cols = {"r30": f"{sym}_r30"}
        if sym == "SPY":
            cols["vwapDistPct"] = "spy_vwap"
        g = g.rename(columns=cols)[["date", "tod", *cols.values()]]
        out = g if out is None else out.merge(g, on=["date", "tod"], how="outer")
    return out


def signals(f: pd.DataFrame, SET: list, errs: list) -> pd.DataFrame:
    tod = f["tod"].to_numpy(); adv = f["adv20"].fillna(0).to_numpy(); atr = f["atr_d"].to_numpy(float)
    gap = f["gap"].to_numpy(float); okd = np.isfinite(f["close"].to_numpy(float))
    rows = []
    for st in SET:
        try:
            m = load_mod(st["setup"], st["module"])
            with np.errstate(invalid="ignore", divide="ignore"):
                mk = np.asarray(m.mask(f), bool)
        except Exception as e:  # noqa: BLE001
            errs.append((st["setup"], type(e).__name__)); continue
        ok = mk & (tod >= max(950, st["w_lo"])) & (tod <= min(1500, st["w_hi"])) & (adv >= st["min_adv"]) & (atr > 0) & okd
        pf = st["prefilter"] if isinstance(st["prefilter"], str) else ""
        if pf.startswith("gap_le:"):
            ok &= gap <= float(pf.split(":", 1)[1])
        elif pf.startswith("gap_ge:"):
            ok &= gap >= float(pf.split(":", 1)[1])
        hit = np.flatnonzero(ok)
        if not len(hit):
            continue
        idx = hit[chain(f["symbol"].to_numpy()[hit], f["date"].to_numpy()[hit], tod[hit], bool(st["refire"]), int(st["cooldown"]))]
        rows.append(pd.DataFrame({"setup": st["setup"], "row": idx, "side": 1 if st["side"] == "long" else -1, "geom": st["geom"]}))
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def run_frame(f: pd.DataFrame, tail: pd.DataFrame, SET: list, mkt=None, grank=None) -> tuple[pd.DataFrame, list]:
    """f: lab frames of one month (+context), sorted symbol/date/tod; tail: 5-minute h/l/c bars after 15:00
    (symbol, date, tod, high, low, close)."""
    errs = []
    f = f.reset_index(drop=True)
    f["symbol"] = f["symbol"].astype(str)
    sig = signals(f, SET, errs)
    if not len(sig):
        return pd.DataFrame(), errs
    # opening-range width so far (ATR units), and the value at 10:00 for later signals (point-in-time)
    f["rng_atr"] = (f["dist_hod_atr"].abs() + f["dist_lod_atr"].abs()).astype("float32")
    f["r30_own"] = ((f.close / f.groupby(["symbol", "date"]).close.shift(6) - 1) * 100).fillna(f["fromOpen"]).astype("float32")
    or10 = f.loc[f.tod == 1000, ["symbol", "date", "rng_atr"]].rename(columns={"rng_atr": "or30"})
    g0 = f.loc[f.groupby(["symbol", "date"]).tod.transform("min") == f.tod, ["symbol", "date", "gap"]]
    g0["gap_rank"] = g0.groupby("date").gap.rank(pct=True)
    if grank is not None:                       # T2 chunks: rank over the whole universe (pass A)
        g0 = g0.drop(columns="gap_rank").merge(grank, on=["symbol", "date"], how="left")
    P = pd.concat([f[["symbol", "date", "tod", "high", "low", "close"]], tail[["symbol", "date", "tod", "high", "low", "close"]]],
                  ignore_index=True).sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    key = (P.symbol.astype(str) + "|" + P.date.astype(str)).values
    brk = np.r_[True, key[1:] != key[:-1]]; st_ = np.flatnonzero(brk); en_ = np.r_[st_[1:], len(key)]
    rng = {k: (a_, b_) for k, a_, b_ in zip(key[st_], st_, en_)}
    Ph, Pl, Pc = (P[k].to_numpy(float) for k in ("high", "low", "close"))
    Pt = P["tod"].to_numpy()
    fs, fd, fc = f.symbol.to_numpy(), f.date.astype(str).to_numpy(), f.close.to_numpy(float)
    tod = f.tod.to_numpy(); atr = f.atr_d.to_numpy(float)
    out = {k: [] for k in ("xtod", "kind", "px")}
    for r in sig.itertuples():
        i = r.row; e = fc[i]; R = 0.25 * atr[i]
        up, dn = GEOMS[r.geom]
        a_, b_ = rng[fs[i] + "|" + fd[i]]; tt = Pt[a_:b_]; j = np.searchsorted(tt, tod[i], side="right")
        px, et, kd = walk(Ph[a_:b_][j:], Pl[a_:b_][j:], Pc[a_:b_][j:], tt[j:], e, r.side, dn * R, None if up is None else up / dn,
                          1.0, r.geom == "holdtr")
        out["xtod"].append(et); out["kind"].append(kd); out["px"].append(px)
    rows = sig.row.to_numpy()
    o = pd.DataFrame({"setup": sig.setup.values, "side": sig.side.values, "geom": sig.geom.values,
                      "symbol": fs[rows], "date": f.date.values[rows], "tod": tod[rows], **{k: np.asarray(v) for k, v in out.items()}})
    dn = o.geom.map(lambda g: GEOMS[g][1]).to_numpy(float)
    Rs = dn * 0.25 * atr[rows]                                        # stop distance in $
    o["entry"] = fc[rows]
    o["w_bps"] = Rs / o.entry * 1e4
    o["gross"] = o.side * (o.px - o.entry) / Rs                         # gross R in stop units
    for c in FEAT_ROW:
        o[c] = f[c].to_numpy()[rows] if c in f else np.nan
    o["rng_atr"] = f["rng_atr"].to_numpy()[rows]
    o = o.merge(or10, on=["symbol", "date"], how="left").merge(g0[["symbol", "date", "gap_rank"]], on=["symbol", "date"], how="left")
    o["orw"] = np.where(o.tod >= 1000, o.or30, o.rng_atr)               # never the 10:00 value before 10:00
    o = o.merge(market_table(f) if mkt is None else mkt, on=["date", "tod"], how="left")
    return o.drop(columns=["px", "or30"]), errs


def tail_open(month: str) -> pd.DataFrame:
    a = pd.Timestamp(month + "-01")
    ht = pd.read_parquet(HT, filters=[("date", ">=", a), ("date", "<", a + pd.offsets.MonthBegin(1))])
    ht = ht[ht.tod > 1500].rename(columns={"h": "high", "l": "low", "c": "close"})
    ht["symbol"] = ht["symbol"].astype(str); ht["date"] = pd.to_datetime(ht["date"]).dt.date
    no_locked(ht["date"].unique())
    return ht


def month_job(args):
    month, outdir = args
    t0 = time.time()
    SET = pd.read_csv(HERE / "out" / "inventory.csv").query("covered").to_dict("records")
    f = lib.load_month(month, context=True)
    no_locked(f["date"].unique())
    o, errs = run_frame(f, tail_open(month), SET)
    no_locked(o["date"].unique())
    o.to_parquet(Path(outdir) / f"tr_{month}.parquet")
    return month, len(o), errs, round(time.time() - t0, 1)


if __name__ == "__main__":
    if sys.argv[1] == "inventory":
        inv = inventory(); inv.to_csv(HERE / "out" / "inventory.csv", index=False)
        print(inv.groupby(["active", "covered"]).size()); print(inv[~inv.covered].groupby(["active", "why"]).size())
    elif sys.argv[1] == "open":
        S = Path(sys.argv[2]); S.mkdir(parents=True, exist_ok=True)
        ms = [m for m in lib.months() if m not in lib.LOCKED_MONTHS and not (S / f"tr_{m}.parquet").exists()]
        with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 2) as p:
            for r in p.imap_unordered(month_job, [(m, str(S)) for m in ms]):
                print(r[0], r[1], r[3], "errs:", r[2][:5], len(r[2]), flush=True)
