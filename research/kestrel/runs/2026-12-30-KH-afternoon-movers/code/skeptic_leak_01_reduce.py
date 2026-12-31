# Educational only — not financial advice
"""KH-05 leak skeptic, step 1: OWN reduce of every raw 1-minute pack (public release assets).

Independent of build_kh05.py / build_kh04.py / build_kh03.py: nothing is imported from them. Only the release URL
pattern and the asset index (meta/assets.json, a listing) are shared. Source labels: "2-year history bars"
(bars2y-* tags, sessions to 2026-10-05) and "Live session bars" (bars-* tags, from 2026-10-06). Bar study only:
no Alpaca request, no order, no config. The parquet footer (min / max time stamp) is checked BEFORE any row is
read: a pack with a stamp before 2025-03-01 or off its session date is refused (locked block 2024-11-01..2025-02-28
is never read). Sessions after 2026-12-23 are never opened.

Per pack -> <out>/red/<day>.parquet (one row per pack symbol) + <out>/red/<day>.json (session facts, SPY minute
open / close, bars-per-minute coverage, the pack's own metadata: universe source, fetch time, adjustment, feed).
The raw pack is deleted after the reduce.

Run: python skeptic_leak_01_reduce.py --out /home/user/kh05-scratch/skl --shard 0/4
"""
import argparse, datetime as dt, json, os, subprocess, sys, time
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

URL = "https://github.com/misiti15/mcf/releases/download/{tag}/1min-{day}.parquet"
ASSETS = "/home/user/kh05-scratch/meta/assets.json"
FIRST, LAST = dt.date(2025, 3, 3), dt.date(2026, 12, 23)
LIVE_FROM = dt.date(2026, 10, 6)
NY = ZoneInfo("America/New_York")
N = 390
M12 = 150          # the bar that STARTS 12:00
CAP = 384          # the bar that starts 15:54


def tag_of(day):
    return ("bars-" if day >= LIVE_FROM else "bars2y-") + day.strftime("%Y-%m")


def fetch(day, dest, size):
    for k in range(5):
        r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "--retry-delay", "3", "-o", dest,
                            URL.format(tag=tag_of(day), day=day)], capture_output=True, text=True)
        if r.returncode == 0 and os.path.getsize(dest) == size:
            return
        time.sleep(4 * (k + 1))
    raise RuntimeError(f"download failed {day}: {r.stderr[:200]}")


def ffill_rows(a):
    """Row-wise forward fill of a (symbols x minutes) array; also the minute index the value came from."""
    idx = np.where(np.isnan(a), -1, np.arange(a.shape[1])[None, :])
    idx = np.maximum.accumulate(idx, axis=1)
    out = np.where(idx >= 0, np.take_along_axis(a, np.maximum(idx, 0), axis=1), np.nan)
    return out, idx


def best_moves(Hm, Lm, cnt_cum, ref_close, first, last, cap, frac=False):
    """Best move per symbol and side over decision minutes first..last step 5. Reference = the forward-filled close
    of the minute before the decision minute; window = bars starting in [m, min(m + 89, cap)], >= 5 bars.
    Hm / Lm: highs / lows with -inf / +inf where there is no bar. Returns up, down (price units or fraction of the
    reference), the decision minute of each, and the reference price of each."""
    n = Hm.shape[0]
    bu, bd = np.full(n, np.nan), np.full(n, np.nan)
    mu, md = np.full(n, -1), np.full(n, -1)
    ru, rd = np.full(n, np.nan), np.full(n, np.nan)
    for m in range(first, last + 1, 5):
        e = min(m + 89, cap)
        nb = cnt_cum[:, e + 1] - cnt_cum[:, m]
        ref = ref_close[:, m - 1]
        ok = (nb >= 5) & np.isfinite(ref)
        hi = Hm[:, m:e + 1].max(axis=1)
        lo = Lm[:, m:e + 1].min(axis=1)
        with np.errstate(all="ignore"):
            up = (hi - ref) / (ref if frac else 1.0)
            dn = (ref - lo) / (ref if frac else 1.0)
        tu = ok & (np.isnan(bu) | (up > bu))
        td = ok & (np.isnan(bd) | (dn > bd))
        bu[tu], mu[tu], ru[tu] = up[tu], m, ref[tu]
        bd[td], md[td], rd[td] = dn[td], m, ref[td]
    return bu, bd, mu, md, ru, rd


def reduce_day(day, out, assets, cut=None, sub="red"):
    """cut=150: OWN SEAM TEST - every bar starting at or after 12:00 is thrown away before anything is computed
    (written to <out>/<sub>/); the columns known at 12:00 must then be identical to the full reduce."""
    dest = os.path.join(out, sub, f"{day}.parquet")
    if os.path.exists(dest):
        return
    assert FIRST <= day <= LAST
    raw = os.path.join(out, "raw", f"{day}.{os.getpid()}.parquet")
    fetch(day, raw, assets[tag_of(day)][f"1min-{day}.parquet"])
    # ---- footer check before any row is read
    f = pq.ParquetFile(raw)
    ci = f.schema_arrow.names.index("ts")
    mins = [f.metadata.row_group(i).column(ci).statistics.min for i in range(f.metadata.num_row_groups)]
    maxs = [f.metadata.row_group(i).column(ci).statistics.max for i in range(f.metadata.num_row_groups)]
    lo, hi = pd.Timestamp(min(mins)), pd.Timestamp(max(maxs))
    assert lo.tz_convert(NY).date() == day and hi.tz_convert(NY).date() == day and day >= dt.date(2025, 3, 1), \
        f"{day}: footer {lo}..{hi} refused"
    pm = json.loads((f.schema_arrow.metadata or {}).get(b"mcf_pack", b"{}"))
    t = f.read().to_pandas()
    os.remove(raw)
    t["symbol"] = t["symbol"].astype(str)
    # minute of day from the UTC stamp and the New York offset of that calendar day (own arithmetic)
    off = dt.datetime(day.year, day.month, day.day, 12, tzinfo=NY).utcoffset().total_seconds() / 60.0
    tsn = t["ts"].dt.tz_convert("UTC").dt.tz_localize(None)
    mins_utc = ((tsn - pd.Timestamp(day)) / pd.Timedelta(minutes=1)).to_numpy()
    mm = mins_utc + off - 570.0
    not_min = int((np.abs(mm - np.round(mm)) > 1e-9).sum())
    mm = np.floor(mm + 1e-9).astype(int)
    n_raw = len(t)
    keep = (mm >= 0) & (mm < (N if cut is None else cut))
    t, mm = t[keep].reset_index(drop=True), mm[keep]
    key = t["symbol"] + "|" + pd.Series(mm).astype(str)
    dup = key.duplicated(keep="last").to_numpy()
    t, mm = t[~dup].reset_index(drop=True), mm[~dup]
    bad = ~(t["low"].to_numpy(float) > 0)
    t, mm = t[~bad].reset_index(drop=True), mm[~bad]
    syms = np.array(sorted(t["symbol"].unique()))
    row = np.searchsorted(syms, t["symbol"].to_numpy())
    G = {}
    for k in ("open", "high", "low", "close", "volume"):
        a = np.full((len(syms), N), np.nan)
        a[row, mm] = t[k].to_numpy(float)
        G[k] = a
    O, H, L, C, V = (G[k] for k in ("open", "high", "low", "close", "volume"))
    has = np.isfinite(C)
    cnt_cum = np.concatenate([np.zeros((len(syms), 1), int), np.cumsum(has, axis=1)], axis=1)
    Cff, Cidx = ffill_rows(C)
    Hm, Lm = np.where(has, H, -np.inf), np.where(has, L, np.inf)
    V0 = np.where(has, V, 0.0)
    n_s = len(syms)
    r = np.arange(n_s)

    def rng(a, b):                       # high / low of bars starting in [a, b]
        anyb = (cnt_cum[:, b + 1] - cnt_cum[:, a]) > 0
        return np.where(anyb, Hm[:, a:b + 1].max(axis=1), np.nan), np.where(anyb, Lm[:, a:b + 1].min(axis=1), np.nan)

    def first_bar(a, b):
        w = has[:, a:b + 1]
        return np.where(w.any(axis=1), a + w.argmax(axis=1), -1)

    d = {"symbol": syms}
    fb = first_bar(0, N - 1)
    lb = Cidx[:, N - 1]
    d["d_open"] = O[r, fb]
    d["d_high"], d["d_low"] = rng(0, N - 1)
    d["d_close"] = Cff[:, N - 1]
    d["d_dv"] = (np.where(has, C, 0.0) * V0).sum(axis=1)
    d["d_nbars"] = cnt_cum[:, N]
    d["d_lastmin"] = lb
    # 09:30..09:49
    f20 = first_bar(0, 19)
    d["n20"] = cnt_cum[:, 20]
    d["late5"] = (cnt_cum[:, 20] - cnt_cum[:, 15]) > 0
    d["o930"] = np.where(f20 >= 0, O[r, np.maximum(f20, 0)], np.nan)
    d["hi20"], d["lo20"] = rng(0, 19)
    d["vol20"] = V0[:, :20].sum(axis=1)
    d["c950"] = Cff[:, 19]
    # 09:30..11:59
    d["n150"] = cnt_cum[:, M12]
    d["late5_12"] = (cnt_cum[:, M12] - cnt_cum[:, M12 - 5]) > 0
    d["hi_am"], d["lo_am"] = rng(0, M12 - 1)
    d["hi60"], d["lo60"] = rng(90, M12 - 1)
    d["hi30"], d["lo30"] = rng(120, M12 - 1)
    d["vol_am"] = V0[:, :M12].sum(axis=1)
    d["vol60"] = V0[:, 90:M12].sum(axis=1)
    tp = np.where(has, (H + L + C) / 3.0, 0.0) * V0
    d["tpv_am"] = tp[:, :M12].sum(axis=1)
    d["c1159"] = Cff[:, M12 - 1]
    d["c1159_min"] = Cidx[:, M12 - 1]
    # seam variant of the facts (post-hoc robustness): the same state cut 5 minutes earlier, at the 11:54 close
    d["hi_am54"], d["lo_am54"] = rng(0, M12 - 6)
    d["c1154"] = Cff[:, M12 - 6]
    # morning list (decision 09:50..11:30, windows capped at the 11:59 bar)
    d["am_u"], d["am_d"], _, _, d["am_ref_u"], d["am_ref_d"] = best_moves(Hm, Lm, cnt_cum, Cff, 20, 120, M12 - 1)
    # afternoon list (decision 12:00..15:30, capped at the 15:54 bar)
    d["aft_u"], d["aft_d"], d["aft_mu"], d["aft_md"], d["aft_ref_u"], d["aft_ref_d"] = \
        best_moves(Hm, Lm, cnt_cum, Cff, M12, 360, CAP)
    d["aftp_u"], d["aftp_d"], *_ = best_moves(Hm, Lm, cnt_cum, Cff, M12, 360, CAP, frac=True)
    # post-hoc seam-separated label: decision points 12:05..15:30 only (reference = the 12:04 close or later)
    d["aft5_u"], d["aft5_d"], *_ = best_moves(Hm, Lm, cnt_cum, Cff, M12 + 5, 360, CAP)
    # post-hoc "tradable reference" label: the 12:00 decision point referenced to the OPEN of the first bar starting
    # 12:00..12:04 instead of the 11:59 close (other decision points unchanged)
    f12 = first_bar(M12, M12 + 4)
    o12 = np.where(f12 >= 0, O[r, np.maximum(f12, 0)], np.nan)
    d["o1200"] = o12
    e = min(M12 + 89, CAP)
    nb = cnt_cum[:, e + 1] - cnt_cum[:, M12]
    with np.errstate(all="ignore"):
        d["aft0o_u"] = np.where((nb >= 5) & np.isfinite(o12), Hm[:, M12:e + 1].max(axis=1) - o12, np.nan)
        d["aft0o_d"] = np.where((nb >= 5) & np.isfinite(o12), o12 - Lm[:, M12:e + 1].min(axis=1), np.nan)
    # whole day
    d["wd_u"], d["wd_d"], *_ = best_moves(Hm, Lm, cnt_cum, Cff, 20, 360, CAP)
    # entry 12:01..12:05 and CLOSE exit (last bar starting <= 15:54, itself starting 15:50 or later)
    me = first_bar(M12 + 1, M12 + 5)
    d["m_e"] = me
    d["p_e"] = np.where(me >= 0, O[r, np.maximum(me, 0)], np.nan)
    lx = Cidx[:, CAP]
    okx = (me >= 0) & (lx >= CAP - 4) & (lx >= me)
    d["m_x"] = np.where(okx, lx, -1)
    d["p_x"] = np.where(okx, Cff[:, CAP], np.nan)
    d["c_net"] = np.where(lx >= M12, Cff[:, CAP], np.nan)
    d["n_pm"] = cnt_cum[:, CAP + 1] - cnt_cum[:, M12]
    d["n_after1300"] = cnt_cum[:, N] - cnt_cum[:, 210]
    d["n_after1500"] = cnt_cum[:, N] - cnt_cum[:, 330]
    pd.DataFrame(d).to_parquet(dest + ".tmp", index=False)
    if cut is not None:
        os.replace(dest + ".tmp", dest)
        return
    i_spy = int(np.searchsorted(syms, "SPY"))
    assert syms[i_spy] == "SPY"
    meta = {"session": str(day), "tag": tag_of(day), "n_raw": n_raw, "n_outside": int((~keep).sum()),
            "n_dup": int(dup.sum()), "n_bad": int(bad.sum()), "n_not_on_minute": not_min,
            "footer_min": str(lo), "footer_max": str(hi), "n_symbols": int(n_s),
            "spy_bars": int(has[i_spy].sum()), "n_late330": int((d["n_after1500"] > 0).sum()),
            "bars_per_minute": has.sum(axis=0).tolist(),
            "spy_open": [None if not np.isfinite(x) else float(x) for x in O[i_spy]],
            "spy_close": [None if not np.isfinite(x) else float(x) for x in C[i_spy]],
            "pack": {k: v for k, v in pm.items() if k != "universe"},
            "pack_universe_n": len(pm.get("universe", []) or []),
            "pack_universe_not_in_bars": int(len(set(pm.get("universe", []) or []) - set(syms)))}
    json.dump(meta, open(dest[:-8] + ".json", "w"))
    os.replace(dest + ".tmp", dest)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--seam", default="", help="comma list of sessions: seam test, bars from 12:00 removed -> red_cut/")
    a = ap.parse_args()
    for s in ("red", "raw", "red_cut"):
        os.makedirs(os.path.join(a.out, s), exist_ok=True)
    assets = json.load(open(ASSETS))
    if a.seam:
        for x in a.seam.split(","):
            reduce_day(dt.date.fromisoformat(x), a.out, assets, cut=M12, sub="red_cut")
        print("seam: done", a.seam)
        return
    days = []
    d = FIRST
    while d <= LAST:
        if f"1min-{d}.parquet" in assets.get(tag_of(d), {}):
            days.append(d)
        d += dt.timedelta(days=1)
    i, n = map(int, a.shard.split("/"))
    days = [x for k, x in enumerate(days) if k % n == i]
    t0 = time.time()
    for k, x in enumerate(days):
        reduce_day(x, a.out, assets)
        if k % 20 == 0:
            print(f"[{a.shard}] {x} {k + 1}/{len(days)} {time.time() - t0:.0f}s", flush=True)
    print(f"[{a.shard}] done {len(days)} sessions {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
