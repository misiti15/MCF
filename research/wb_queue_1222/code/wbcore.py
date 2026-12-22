"""WB-TOP25-1216 (repeats WB-TOP30-1204 unchanged) core: parent inventory from the live config, raw signal hits with gate features, vectorised 1-minute
exit walk, testing-account book, costs (bench10 add_r: LR8 research basis + borrow). Educational only - not financial advice.
Run with cwd = engine root (a checkout of the live trunk: mcf/, config/, research/ modules)."""
from __future__ import annotations
import json, math, os, re, sys
from pathlib import Path
import numpy as np, pandas as pd

# engine root = WBT/root (detached worktree of the live trunk origin/claude/intraday-trading-system-witis4 @ c15c6d19dd)
# when present, else the cwd (1204 behaviour); WB_ROOT overrides.
_SP0 = Path(os.environ.get("WBT", str(Path(__file__).resolve().parents[1])))
ROOT = Path(os.environ.get("WB_ROOT", str(_SP0 / "root" if (_SP0 / "root" / "mcf").exists() else Path.cwd())))
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research/ultimate_1119/top10"))
import bench10 as B  # noqa
from mcf.research.arena.indicators import compute, INDICATORS  # noqa
SP = Path(os.environ.get("WBT", str(Path(__file__).resolve().parents[1])))
# 1216: data paths of this round (B's absolute /home/user/MCF paths re-pointed; nothing is written there):
#   SP/data  = research/history2y/data frames + context months symlinked (locked/ NOT linked), month 2026-12 = the
#              existing 12-01..12-03 parts + the new 12-04..12-16 parts (frames_new), context 2026-12 rebuilt over both;
#   SP/m1    = one 1-minute cache (GET-only Alpaca SIP, locked block never requested).
B.DATA = Path(os.environ.get("WB_DATA", str(SP / "data")))
B.CACHE = Path(os.environ.get("WB_CACHE", str(SP / "m1")))
# WB-QUEUE-1222: head rows for CWT-style modules rebuilt from this round's 1-minute cache (code/headtail.py)
B.HT = Path(os.environ.get("WB_HT", str(SP / "headtail.parquet")))
LIVE_FIRST = "2026-10-09"
B.GEOMS.update({"hold": (float("nan"), 1.0), "holdtr": (float("nan"), 1.0)})
GENERIC = ['fromOpen_atr', 'from_pc_atr', 'gap_atr', 'ret3_atr', 'ret_since950_atr', 'ret1', 'ret3', 'ret6', 'ret12', 'rsi5',
           'rsi', 'rsi7', 'rsiSlope', 'vwap_atr', 'vwapDistPct', 'dist_hod_atr', 'dist_lod_atr', 'day_pos', 'atr_d_pct',
           'day_range_atr', 'day_vs_prev_range', 'volumeRatio', 'rvol_day', 'flow3', 'flow_shift', 'buyPressure', 'heat',
           'dist_pdh_atr', 'dist_pdl_atr', 'sma20_dist_pct', 'sma50_dist_pct', 'sma20_slope_pct', 'emaDiff', 'emaDiff_chg3',
           'macd_hist', 'adx7', 'z12', 'eff6', 'bb_pctb12', 'bar_range_atr', 'or_high_dist_atr', 'or_low_dist_atr',
           'upper_wick', 'lower_wick', 'new_hod', 'new_lod', 'bars_since_hod', 'bars_since_lod', 'orb_fail_up',
           'orb_fail_dn', 'vwap_cross_n', 'vwapReclaim', 'di_diff7',
           'rsi2']   # 1216: rsi2 added (a parent condition; the 1204 menu tightens every module condition)
CTX = ['spy_fo', 'qqq_fo', 'breadth', 'breadth_open', 'qqq_vwap']
FRAME = ['gap', 'fromOpen', 'adv20', 'atr_d']


def load_mod(name, module):
    import importlib.util
    p = ROOT / module
    sys.path.insert(0, str(p.parent))
    # WB-QUEUE-1222: load as "lab_<setup name>" exactly as the live LabStrategy does (H5V-style modules pick their leg
    # from the name suffix "-X"; the 1204/1216 re.sub name turned "-X" into "_X" and fell back to leg F)
    spec = importlib.util.spec_from_file_location(f"lab_{name}", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def inventory(extra: dict | None = None):
    """parents (blocks_live.json) + optional extra setups {id: block} (copies with their own module)."""
    bl = json.load(open(SP / "blocks_live.json"))
    items = [(s, v["block"]) for s, v in bl.items()] + list((extra or {}).items())
    only = os.environ.get("WB_ONLY")
    if only:
        keep = set(json.load(open(only)))
        items = [(s, b) for s, b in items if s in keep]
    out = []
    for name, p in items:
        m = load_mod(name, p["module"])
        w = p.get("window") or [950, 1500]
        geom = p.get("geom") or m.GEOM
        out.append(dict(setup=name, module=p["module"], side=1 if m.SIDE == "long" else -1, geom=geom,
                        w_lo=int(w[0]), w_hi=int(w[1]), min_adv=float(p.get("min_adv", 0) or 0),
                        refire=bool(p.get("refire", False)), cooldown=int(p.get("refire_cooldown", 1)),
                        prefilter=p.get("prefilter") or "", struct=geom not in B.GEOMS, cwt=("/cwt/" in p["module"]) or ("cwt_live_lib" in (ROOT / p["module"]).read_text()),
                        spy_exit=float(p.get("spy_exit_pct") or 0) or None, tstop=int(p.get("time_stop_min") or 0) or None,
                        tstop_r=float(p.get("time_stop_min_r") or 99)))
    return out


def raw_hits(f, fx, inv, mods, max_struct=8):
    """every bar where the setup would qualify (module mask, YAML window, min_adv, ATR > 0, prefilter) - BEFORE the
    first-hit / refire chain - with the gate features of that bar. f = lab frame (09:50-15:00), fx = f + head rows."""
    rows = []
    for st in inv:
        m = mods[st["setup"]]
        g = fx if st["cwt"] else f
        tod = g["tod"].to_numpy()
        with np.errstate(invalid="ignore", divide="ignore"):
            mk = np.asarray(m.mask(g), bool)
        adv = g["adv20"].fillna(0).to_numpy(float); atr = g["atr_d"].to_numpy(float); gap = g["gap"].to_numpy(float)
        ok = mk & (tod >= max(950, st["w_lo"])) & (tod <= min(1500, st["w_hi"])) & (adv >= st["min_adv"]) & (atr > 0)
        pf = st["prefilter"]
        if pf.startswith("gap_le:"):
            ok &= gap <= float(pf.split(":", 1)[1])
        elif pf.startswith("gap_ge:"):
            ok &= gap >= float(pf.split(":", 1)[1])
        hit = np.flatnonzero(ok)
        if not len(hit):
            continue
        sy = g["symbol"].astype(str).to_numpy(); dt = g["date"].astype(str).to_numpy(); c = g["close"].to_numpy(float)
        s = st["side"]; e = c[hit]
        stop = np.full(len(hit), np.nan); tgt = np.full(len(hit), np.nan)
        if st["struct"]:
            key = np.char.add(np.char.add(sy, "|"), dt)
            starts = np.flatnonzero(np.r_[True, key[1:] != key[:-1]]); ends = np.r_[starts[1:], len(key)]
            q = np.searchsorted(starts, hit, side="right") - 1
            rank = np.r_[0, np.cumsum(q[1:] == q[:-1])]
            # rank within symbol-day
            first = np.r_[True, q[1:] != q[:-1]]
            grp = np.cumsum(first) - 1
            rank = np.arange(len(q)) - np.flatnonzero(first)[grp]
            cache = {}
            for j, i in enumerate(hit):
                if rank[j] >= max_struct:
                    continue
                if q[j] not in cache:
                    cache = {q[j]: g.iloc[starts[q[j]]:ends[q[j]]].reset_index(drop=True)}
                sub = cache[q[j]]; k = i - starts[q[j]]
                stop[j] = float(m.stop_price(sub, k))
                if hasattr(m, "target_price"):
                    tgt[j] = float(m.target_price(sub, k, stop[j]))
        else:
            up, dn = B.GEOMS[st["geom"]]
            R = 0.25 * atr[hit]
            stop = e - s * dn * R; tgt = e + s * up * R
        rows.append(pd.DataFrame({"setup": st["setup"], "symbol": sy[hit], "date": dt[hit], "tod": tod[hit].astype(int),
                                  "side": s, "entry": e, "stop": stop, "tgt": tgt}))
    if not rows:
        return pd.DataFrame()
    o = pd.concat(rows, ignore_index=True)
    # gate features from the lab frame f (indicators over 09:50-15:00 bars)
    names = [n for n in GENERIC if n in INDICATORS]
    x = compute(f, names=names, context=False)
    ff = pd.DataFrame({"symbol": f["symbol"].astype(str).to_numpy(), "date": f["date"].astype(str).to_numpy(),
                       "tod": f["tod"].to_numpy().astype(int)})
    for n in names:
        ff[n] = x[n].to_numpy(np.float32)
    for n in FRAME + CTX:
        ff[n] = f[n].to_numpy(np.float32) if n in f.columns else np.float32(np.nan)
    o = o.merge(ff, on=["symbol", "date", "tod"], how="left")
    B.no_locked(o["date"].unique())
    o["setup"] = o["setup"].astype("category")
    return o
