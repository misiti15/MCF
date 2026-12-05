"""Pyramid round 5 (2026-12-04/05) shared driver around the WB-TOP30-1204 pipeline (research/workbench/wb_top30_1204/code:
wbcore raw hits, evalx build / 1-minute walk / testing book; bench10 add_r = LR8 basis) with LIVE-L costs added
(primshorts_1126 cells_live.json via round4 r4lib.livel_cost; +1.2 bp borrow on shorts). The -2R latch of the book runs
on LIVE-L R for the verdict book and on LR8 R for the LR8 book. No new simulator (ENG1-A).
Run with cwd = an engine root (live-trunk checkout with mcf/, research/ modules, research/ultimate_1119/top10/etb_rate.parquet).
Env: WBT = the WB-TOP30 scratch dir (blocks_live.json, raw/). T1 1-minute cache = $WBT/root/data/cache_hist/1Min (read with
the locked-block filter). T2 data = $R5_T2 (cache/1Min, data/, head.parquet). Locked block 2024-11-01..2025-02-28 never read.
Educational only - not financial advice."""
from __future__ import annotations
import json, math, os, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
WBT = Path(os.environ.setdefault("WBT", "/tmp/claude-0/s/804116598332/scratchpad/wbt"))
T2 = Path(os.environ.get("R5_T2", "/tmp/claude-0/s/804116598332/scratchpad/t2r5"))
T3 = Path(os.environ.get("R5_T3", "/tmp/claude-0/s/804116598332/scratchpad/t3r5"))  # addendum 1: 2021-01-04..2022-12-30
sys.path.insert(0, str(HERE.parents[1] / "workbench/wb_top30_1204/code"))
sys.path.insert(0, str(HERE.parent / "round4_1204"))
import wbcore as W  # noqa: E402
import evalx as E  # noqa: E402
import r4lib as L4  # noqa: E402

B = W.B
T1CACHE = WBT / "root/data/cache_hist/1Min"
T1DATA = Path("/home/user/MCF/research/history2y/data")
B.CACHE = T1CACHE
EXTRA: dict = {}


def add_extra(blocks: dict):
    """extra setups {id: block} (lane 1 BearDiv and variants) into the evalx inventory."""
    EXTRA.update(blocks)
    for x in W.inventory(blocks):
        E.INV[x["setup"]] = x


def split_of(d):
    d = pd.Series(np.asarray(d).astype(str))
    return np.select([(d >= "2021-01-04") & (d <= "2022-12-30"), (d >= "2023-01-03") & (d <= "2024-09-13"), (d >= "2024-10-01") & (d <= "2024-10-31"),
                      (d >= "2025-03-01") & (d <= "2025-09-30"), (d >= "2025-10-01") & (d <= "2026-10-08"),
                      (d >= "2026-10-09") & (d <= "2026-12-03")], ["T3", "T2", "FIT", "FIT", "CHECK", "LIVE"], "OUT")


def use_cache(which):
    B.CACHE = {"T1": T1CACHE, "T2": T2 / "cache/1Min", "T3": T3 / "cache/1Min"}[which]


def costs(a):
    """a = bench10.add_r output. Adds r8 (LR8 = add_r's r), rl (LIVE-L), rg (gross)."""
    a = a.copy()
    a["r8"] = a["r"]; a["rg"] = a["r_gross"]
    kind = np.where(a.kind == 2, "target", np.where(a.kind == 1, "stop", "market"))
    wbps = a.risk / a.entry * 1e4
    bor = np.where(a.side < 0, 1.2e-4 * a.entry / a.risk, 0.0)
    a["rl"] = a.r_gross - L4.livel_cost(a.entry.to_numpy(float), wbps.to_numpy(float), kind) - bor
    a["kname"] = kind
    return a


def score_trades(T, workers=2, cache="T1"):
    """T: built trades with column 'var'. Returns {var: {'L': LIVE-L book, '8': LR8 book}}."""
    use_cache(cache)
    if not len(T):
        return {}
    T = T.reset_index(drop=True)
    S = E.walk_all(T, workers=workers)
    out = {}
    for v, g in S.groupby("var", sort=False):
        a = costs(B.add_r(g))
        bl = B.book(a.assign(r=a.rl), E.RULES, E.ETB)
        b8 = B.book(a.assign(r=a.r8), E.RULES, E.ETB)
        out[v] = {"L": bl, "8": b8}
    return out


def raw_month(month, setups, data, head=None):
    """raw hits of `setups` (ids in E.INV) for one month of frames under `data` (T1DATA or T2/data)."""
    import research.history2y.lib as lib
    lib.DATA = Path(data)
    inv = [E.INV[s] for s in setups]
    mods = {st["setup"]: W.load_mod(st["setup"], st["module"]) for st in inv}
    f = lib.load_month(month, context=True)
    f = f[[c for c in f.columns if not c.startswith(("win_", "r_long", "r_short"))]]
    f["symbol"] = f["symbol"].astype(str); f["date"] = f["date"].astype(str)
    if month <= "2022-12":
        f = f[(f.date >= "2021-01-04") & (f.date <= "2022-12-30")]
    elif month <= "2024-09":
        f = f[(f.date >= "2023-01-03") & (f.date <= "2024-09-13")]
    f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    B.no_locked(f["date"].unique())
    fx = f
    if any(st["cwt"] for st in inv):
        if head is not None:
            B.HT = Path(head)
        fx = B.with_head(f, B.head_rows_t1(month, f))
    return W.raw_hits(f, fx, inv, mods)


def dstats(t, col="r"):
    if t is None or not len(t):
        return dict(n=0)
    r = t[col].to_numpy(float); d = t.date.astype(str).to_numpy()
    o = L4.dstats(r, d)
    o["sessions_traded"] = o.get("days")
    o["win"] = round(float((r > 0).mean()), 3)
    if "kname" in t:
        # break-even win%: average loss / (average win + average loss) on this record
        w, l = r[r > 0], -r[r <= 0]
        o["be_win"] = round(float(l.mean() / (w.mean() + l.mean())), 3) if len(w) and len(l) else None
        o["kinds"] = {k: int(v) for k, v in pd.Series(t.kname).value_counts().items()}
    if "em" in t and "xm" in t:
        o["med_hold"] = float(np.median(t.xm - t.em))
    o["by_year"] = {y: round(float(g.mean()), 4) for y, g in pd.Series(r).groupby(pd.Series(d).str[:4])}
    return o


def card(books, var, sessions=None):
    """per window stats for one var: LIVE-L verdict book + LR8 + gross means."""
    bl, b8 = books[var]["L"], books[var]["8"]
    out = {}
    for w in ("T3", "T2", "FIT", "CHECK", "LIVE"):
        x = bl[split_of(bl.date) == w]; y = b8[split_of(b8.date) == w]
        if not len(x) and not len(y):
            continue
        st = dstats(x, "rl")
        st["lr8"] = round(float(y.r8.mean()), 4) if len(y) else None
        st["gross"] = round(float(x.rg.mean()), 4) if len(x) else None
        if sessions and w in sessions:
            st["trades_per_session"] = round(len(x) / sessions[w], 3)
        out[w] = st
    return out


def tier(c2y, cT2):
    """lane T / lane 2 rule (PREREG sections 1, 3)."""
    t = cT2 or {}
    if not t.get("n"):
        return "FAIL (no T2 trades)"
    holds = (t["avg"] > 0 and t.get("wo_best", -1) > 0 and t.get("wo_top2", -1) > 0 and (t.get("best_share") or 1) < 0.5
             and t.get("day_t", 0) >= 1.5 and t["n"] >= 30)
    if holds:
        y = c2y or {}
        ok2 = all((y.get(w) or {}).get("avg", -1) > 0 for w in ("FIT", "CHECK")) or (y.get("ALL", {}).get("avg", -1) > 0)
        if (t.get("lr8") or -1) > 0 and (t.get("rand_pct") or 0) >= 95 and ok2:
            return "TIER A"
        return "HOLDS-T2 (TIER A conditions not all met)"
    if t["avg"] > 0 and t.get("wo_best", -1) > 0 and (t.get("best_share") or 1) < 0.5:
        return "TIER B"
    return "FAIL"
