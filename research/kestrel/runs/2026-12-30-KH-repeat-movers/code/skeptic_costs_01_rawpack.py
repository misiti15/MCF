# Educational only — not financial advice
"""KH-04 costs skeptic, step 1: rebuild the trade form of EVERY eligible name-session from the raw 1-minute packs with
own code (pandas pivot + loops over numpy rows; no builder function is imported except nothing: the pack is fetched
with curl here). For each (session, symbol) in the builder's universe (only the keys session / symbol / atr14 are
taken from it, all known before 09:50) this writes: entry minute and price (open of the first bar starting
09:51..09:55), the 90-minute time exit, the 1R stop path for a long and for a short (1R = 0.25 x ATR14; stop first;
gap through -> the bar open), and bar facts used by the later cost checks.
Source: 2-year history bars (to 2026-10-05) / Live session bars (from 2026-10-06) release assets. A bar study.
Locked block: only packs dated 2025-04-07 or later are opened; the footer min(ts) is checked before reading.
Usage: python skeptic_costs_01_rawpack.py --shard i/n
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from skeptic_costs_common import S, SK

URL = "https://github.com/misiti15/mcf/releases/download/{tag}/{name}"
LIVE_FROM = dt.date(2026, 10, 6)
FIRST_OK = dt.date(2025, 4, 7)
NMIN = 390


def fetch(day: dt.date, assets: dict) -> str:
    assert day >= FIRST_OK
    tag = f"bars-{day:%Y-%m}" if day >= LIVE_FROM else f"bars2y-{day:%Y-%m}"
    name = f"1min-{day}.parquet"
    dest = f"{SK}/raw/{name}"
    for k in range(5):
        r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "--retry-delay", "3", "-o", dest,
                            URL.format(tag=tag, name=name)], capture_output=True, text=True)
        if r.returncode == 0 and os.path.getsize(dest) == assets[tag][name]:
            return dest
        time.sleep(5 * (k + 1))
    raise RuntimeError(f"download failed {name}")


def footer_min(path: str) -> pd.Timestamp:
    f = pq.ParquetFile(path)
    i = f.schema_arrow.names.index("ts")
    return pd.Timestamp(min(f.metadata.row_group(r).column(i).statistics.min for r in range(f.metadata.num_row_groups)))


def one_session(day: dt.date, keys: pd.DataFrame, assets: dict) -> pd.DataFrame:
    path = fetch(day, assets)
    lo = footer_min(path)
    assert lo.tz_convert("America/New_York").date() == day and lo >= pd.Timestamp("2025-03-01", tz="UTC")
    b = pd.read_parquet(path, columns=["symbol", "ts", "open", "high", "low", "close", "volume"])
    os.remove(path)
    b = b[b.symbol.isin(set(keys.symbol))]
    et = b.ts.dt.tz_convert("America/New_York")
    b = b.assign(m=(et.dt.hour * 60 + et.dt.minute - 570).to_numpy())
    b = b[(b.m >= 0) & (b.m < NMIN) & (b.low > 0)].drop_duplicates(["symbol", "m"], keep="last")
    g = {s: x.sort_values("m") for s, x in b.groupby("symbol")}
    out = []
    for s, atr in zip(keys.symbol, keys.atr14):
        x = g.get(s)
        rec = {"session": str(day), "symbol": s}
        if x is None:
            out.append(rec)
            continue
        m, O, H, L, C, V = (x[c].to_numpy() for c in ("m", "open", "high", "low", "close", "volume"))
        e = np.flatnonzero((m >= 21) & (m <= 25))
        pre = m < 20
        rec["k_c950"] = C[pre][-1] if pre.any() else np.nan
        i50 = np.flatnonzero(m == 20)
        rec["k_c_bar950"] = C[i50[0]] if len(i50) else np.nan          # close of the skipped 09:50 bar
        rec["k_v_bar950"] = V[i50[0]] if len(i50) else 0.0
        if not len(e):
            out.append(rec)
            continue
        i0 = e[0]
        me, pe = int(m[i0]), float(O[i0])
        r1 = 0.25 * atr
        rec.update(k_m_e=me, k_p_e=pe, k_lo_pre=float(L[:i0].min()) if i0 > 0 else np.nan,
                   k_hi_pre=float(H[:i0].max()) if i0 > 0 else np.nan,
                   k_eb_h=float(H[i0]), k_eb_l=float(L[i0]), k_eb_c=float(C[i0]), k_eb_v=float(V[i0]))
        wi = np.flatnonzero((m >= me) & (m <= me + 89))
        last = wi[-1]
        valid = m[last] >= me + 85
        rec["k_valid90"] = bool(valid)
        rec["k_px90"] = float(C[last]) if valid else np.nan
        rec["k_mx90"] = int(m[last])
        rec["k_nbars90"] = int(len(wi))
        rng = (H[wi] - L[wi]) / C[wi]
        rec["k_med_rng_bp"] = float(np.median(rng) * 1e4)
        rec["k_dv90"] = float((C[wi] * V[wi]).sum())
        # smallest price increment seen in the 90-minute window (a proxy for sub-penny / odd pricing)
        for tag, sd in (("l", 1), ("s", -1)):
            stop = pe - sd * r1
            hit = np.flatnonzero(L[wi] <= stop) if sd > 0 else np.flatnonzero(H[wi] >= stop)
            if len(hit):
                j = wi[hit[0]]
                fill = min(O[j], stop) if sd > 0 else max(O[j], stop)
                rec.update({f"k_{tag}_stopped": True, f"k_{tag}_fill": float(fill), f"k_{tag}_stop_min": int(m[j]),
                            f"k_{tag}_gap": bool((O[j] < stop) if sd > 0 else (O[j] > stop)),
                            f"k_{tag}_worst": float(L[j] if sd > 0 else H[j]),      # the bar's extreme (pessimistic bound)
                            f"k_{tag}_gross": float(sd * (fill - pe))})
            else:
                rec.update({f"k_{tag}_stopped": False, f"k_{tag}_fill": np.nan, f"k_{tag}_stop_min": -1,
                            f"k_{tag}_gap": False, f"k_{tag}_worst": np.nan,
                            f"k_{tag}_gross": float(sd * (C[last] - pe)) if valid else np.nan})
        out.append(rec)
    return pd.DataFrame(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", default="0/1")
    a = ap.parse_args()
    i, n = map(int, a.shard.split("/"))
    assets = json.load(open(f"{S}/meta/assets.json"))
    u = pd.concat([pd.read_parquet(f"{S}/universe_{b}.parquet", columns=["session", "symbol", "atr14"])
                   for b in ("dev", "holdout")], ignore_index=True)
    days = sorted(u.session.unique())
    for k, s in enumerate(days):
        if k % n != i:
            continue
        dest = f"{SK}/reb/{s}.parquet"
        if os.path.exists(dest):
            continue
        t0 = time.time()
        r = one_session(dt.date.fromisoformat(s), u[u.session == s], assets)
        r.to_parquet(dest + ".tmp")
        os.replace(dest + ".tmp", dest)
        print(f"{s} rows {len(r)} {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
