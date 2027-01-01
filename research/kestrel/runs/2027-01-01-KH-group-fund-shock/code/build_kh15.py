# Educational only — not financial advice
"""Educational only — not financial advice

KH-15 data builder (PREREG.md sections 2-6, 9, 10 "Builder"): a group fund's one-minute shock as a direction-free
"this group is in play" tag.

Research only.  Reads public 1-minute bar packs (GitHub Release assets: "2-year history bars" bars2y-YYYY-MM to
2026-10-05, "Live session bars" bars-YYYY-MM from 2026-10-06) and writes ONLY to the scratch directory --out
(plus, stage `repo`, small count files in the run folder).  No orders, no Alpaca / MarcoFlow request, no config.
Prints COUNTS only, never an outcome statistic.  NO simulator: the one descriptive trade form is KH-05's
add_costs_trades12 arithmetic ("KH-04 bar-return event study with costs") with the entry moved to bar t + 2.

REUSE (ENG1-A): build_kh03.py (K3: pack listing / download / footer check / grid loader / z_series / LR8 helpers),
build_kh04.py (B4: the 09:50 reduce, session table, daily features, E(s) with its nine 09:50 facts, pct_rank,
rank_desc), build_kh05.py (B5: cat_raw day list, half-spread table).

Stages (re-runnable / resume-safe)
  list      release assets -> <out>/meta/assets.json
  reduce    pass 1, per pack session 2025-03-03..2026-12-23: download, footer check BEFORE the read, write
              daily/ catraw/ spy/     B4.reduce_arrays (KH-04's reduce, unchanged)
              day/<d>.parquet         B5.cat_raw(20, 360, 384): the day list's raw best moves
              sym15/<d>.parquet       per symbol: sd of 1-minute log returns 09:50..15:54, bar counts
              fund/<d>.npz            dense 390-minute C / V of the 33 candidate funds + SPY
              vol/<d>.npz             per-minute volume 09:30..14:24 of every pack symbol (clock norms)
            and DELETE the raw pack.
  plan      sessions.csv, E(s), member maps, sigmas, shocks, rank minutes -> <out>/plan/ (no outcome)
  rows      pass 2, per good session from 2025-04-07: download again, footer check, and at every rank minute
            (event minutes, M0 grid minutes, lane-A control minutes) write rows15/<d>.parquet; DELETE the pack.
  assemble  M0 (DEV-fit), the files of PREREG section 10, counts.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
K5DIR = os.path.join(ROOT, "research", "kestrel", "runs", "2026-12-30-KH-afternoon-movers")
sys.path.insert(0, os.path.join(K5DIR, "code"))
import build_kh05 as B5  # noqa: E402

B4, K3, log = B5.B4, B5.K3, B5.log
NMIN = 390
FOOTER_MIN = dt.date(2025, 3, 1)
LAST_DAY = dt.date(2026, 12, 23)
assert B4.LAST_DAY == LAST_DAY and K3.LAST_DAY == LAST_DAY and K3.FOOTER_MIN == FOOTER_MIN
T_LO, T_HI = 20, 294                         # shock minutes 09:50 .. 14:24 (bar starts)
M_CAP = 384                                  # the 15:54 bar
REFRACT = 31
K_SHOCK, K_JOLT = 3.0, 2.0
PRES_FLOOR = 350
GRID_M0 = tuple([20] + list(range(50, 291, 30)))          # 09:50, 10:20, ..., 14:20
GRID5 = tuple(range(20, 291, 5))                          # lane-A candidate control minutes 09:50 .. 14:20
FUNDS33 = ("XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC SMH SOXX XBI IBB KRE XOP OIH GDX GDXJ IGV ITB XHB XRT "
           "XME KWEB ARKK URA JETS CIBR COPX IBIT TAN").split()
GROUPS = {"SEMI": ("SMH", ("SMH", "SOXX")), "BIO": ("XBI", ("XBI", "IBB")), "GOLD": ("GDX", ("GDX", "GDXJ")),
          "ENER": ("XLE", ("XLE", "XOP", "OIH")), "BANK": ("KRE", ("KRE",)), "CHINA": ("KWEB", ("KWEB",)),
          "HOME": ("XHB", ("XHB", "ITB")), "SOFT": ("IGV", ("IGV",))}
POOLED = tuple(GROUPS)
ROT = ("SEMI", "GOLD", "SOFT", "ENER", "BIO", "BANK", "CHINA", "HOME")     # PB2 cycle: fund of ROT[i] tags ROT[i+1]
ROT_NEXT = {g: ROT[(i + 1) % len(ROT)] for i, g in enumerate(ROT)}
TRIG = {g: v[0] for g, v in GROUPS.items()}
TRIG["BTC"] = "IBIT"
GROUP_OF_TRIG = {f: g for g, f in TRIG.items()}
FAMILY = {f: g for g, v in GROUPS.items() for f in v[1]}
BTC18 = tuple(K3.STK)
MAP_WIN, MAP_MINRET, MAP_CORR, MAP_CAP = 120, 60, 0.40, 50
BASE9 = B4.BASE9
SOFAR7 = ("rng_sofar", "rng_30", "mv_open", "z1", "rvol_sofar", "rvol_5", "vwap_dist")
F16 = BASE9 + SOFAR7
DEV_FIT = ("2025-04-07", "2025-08-29")
DEV_SCORE = ("2025-09-09", "2026-05-21")
HOLD = ("2026-06-01", "2026-12-23")


def part_of(s: str) -> str:
    """The KH-15 block of a session (PREREG section 3)."""
    if s <= "2025-04-04":
        return "warmup"
    if s <= DEV_FIT[1]:
        return "devfit"
    if s < DEV_SCORE[0]:
        return "inner_purge"
    if s <= DEV_SCORE[1]:
        return "devscore"
    if s < HOLD[0]:
        return "purge"
    return "holdout"


# ----------------------------------------------------------------------------------------------------------
# pass 1: reduce
# ----------------------------------------------------------------------------------------------------------
def sd1_all(C: np.ndarray):
    """Per row: sd (ddof 1) of ln(C(t) / C(t-1)) over t = 09:50..15:54 where both bars exist (K3.session_stats'
    sd1, vectorised); NaN with fewer than 30 returns.  Also the number of returns."""
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.log(C[:, 20:385] / C[:, 19:384])
    ok = np.isfinite(r)
    n = ok.sum(axis=1)
    r0 = np.where(ok, r, 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        mu = r0.sum(axis=1) / n
        var = (np.where(ok, (r - mu[:, None]) ** 2, 0.0)).sum(axis=1) / (n - 1)
    return np.where(n >= 30, np.sqrt(var), np.nan), n


def reduce_extra(syms: np.ndarray, arr: dict):
    C, V = arr["close"], arr["volume"]
    pres = ~np.isnan(C)
    sd1, n1 = sd1_all(C)
    sym15 = pd.DataFrame({"symbol": syms, "sd1": sd1, "n_ret1": n1, "nb365": pres[:, 20:385].sum(axis=1)})
    want = list(FUNDS33) + ["SPY"]
    pos = {s: i for i, s in enumerate(syms)}
    fsy = [f for f in want if f in pos]
    ix = [pos[f] for f in fsy]
    fund = {"syms": np.array(fsy, dtype="U"), "C": C[ix], "V": V[ix]}
    vol = {"syms": syms.astype("U"), "V": np.nan_to_num(V[:, :T_HI + 1], nan=0.0).astype(np.float32)}
    day = pd.DataFrame({"symbol": syms, **B5.cat_raw(arr, 20, 360, M_CAP, False, "wd_")})
    return sym15, fund, vol, day


def reduce_session(day: dt.date, out: str, assets: dict, force: bool = False) -> None:
    meta_path = os.path.join(out, "meta", f"{day}.json")
    if os.path.exists(meta_path) and not force:
        return
    assert B4.FIRST_DAY <= day <= LAST_DAY and day >= FOOTER_MIN, f"{day} out of the allowed window"
    t0 = time.time()
    tier, tag = K3.tier_tag(day)
    for sub in ("daily", "catraw", "spy", "day", "sym15", "fund", "vol", "raw"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    p1m = K3.download(assets, day, os.path.join(out, "raw", f"1min-{day}.parquet"))
    syms, arr, stats = K3.load_minute_grid(p1m, day)     # footer check (min ts on the session date) before reading
    os.remove(p1m)
    daily, cat, _, spy = B4.reduce_arrays(syms, arr)
    sym15, fund, vol, dayl = reduce_extra(syms, arr)
    daily.to_parquet(os.path.join(out, "daily", f"{day}.parquet"), index=False)
    cat.to_parquet(os.path.join(out, "catraw", f"{day}.parquet"), index=False)
    dayl.to_parquet(os.path.join(out, "day", f"{day}.parquet"), index=False)
    sym15.to_parquet(os.path.join(out, "sym15", f"{day}.parquet"), index=False)
    np.savez_compressed(os.path.join(out, "spy", f"{day}.npz"), **spy)
    np.savez_compressed(os.path.join(out, "fund", f"{day}.npz"), **fund)
    np.savez_compressed(os.path.join(out, "vol", f"{day}.npz"), **vol)
    pres = ~np.isnan(arr["close"])
    spy_bars = int(daily.n_bars[daily.symbol == "SPY"].sum())
    n_late = int(pres[:, 330:].any(axis=1).sum())
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(spy_bars >= 385 and n_late >= 2000),
            "spy_bars": spy_bars, "n_symbols": int(len(syms)), "n_late330": n_late, **stats}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)
    log(f"reduce {day} {tier} full={meta['full']} syms={len(syms)} {time.time() - t0:.1f}s")


def shard_days(days: list, shard: str, contiguous: bool = False) -> list:
    i, n = map(int, shard.split("/"))
    if contiguous:
        k = -(-len(days) // n)
        return days[i * k:(i + 1) * k]
    return [d for k, d in enumerate(days) if k % n == i]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["list", "reduce", "plan", "rows", "assemble"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
    if a.stage == "list":
        K3.list_assets(a.out, refresh=True)
        return
    if a.stage == "reduce":
        assets = K3.list_assets(a.out)
        days = shard_days(K3.pack_days(assets), a.shard)
        log(f"reduce: {len(days)} sessions (shard {a.shard})")
        for d in days:
            reduce_session(d, a.out, assets, a.force)
        log("reduce: shard finished")
    elif a.stage == "plan":
        import stage2_kh15 as S2
        S2.plan(a.out)
    elif a.stage == "rows":
        import stage2_kh15 as S2
        S2.rows_stage(a.out, a.shard, a.force)
    else:
        import stage2_kh15 as S2
        S2.assemble(a.out)


if __name__ == "__main__":
    main()
