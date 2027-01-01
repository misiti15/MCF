"""Educational only - not financial advice

KH-16 SKEPTIC LEAK, step 1: independent rebuild from RAW packs for a sample of sessions.
Own code (pandas long frames; nothing imported from build_kh*.py).  Source labels: 2-year history bars
(bars2y-*) / Live session bars (bars-*), public release assets.  No Alpaca, no MarcoFlow.  The locked block
2024-11-01..2025-02-28 is never read: only sessions >= 2025-08 are sampled (1day packs there start >= 2025-05).

Per sampled session s:
  * reference close pc = close of the previous date row (previous SPY date) in 1day-s; pc2 / yesterday low -> carry
  * line = 0.90 * pc; trip minute = first 09:30..15:59 bar with low <= line; open-under; rfrom
  * pre-market / post-market bars present in the raw pack (count)
  * D950 rebuilt: universe + atr14 from the panel (pre-open facts), moves from raw bars (decision every 5 min
    09:50..15:30, decision price = close of the last bar starting before it, lowest low of the next 90 bars capped
    at 15:54, >= 5 bars), top 25 in ATR units, BLK and RSIZE; compared with the panel list.
  * atr14 from the DAILY pack (Wilder-free simple mean TR of the prior 14 daily rows) against the panel's
    minute-built atr14, and the list re-ranked with it.
  * a second reference: official-style prior close = the daily pack; against the last minute bar of the previous
    session's own minute pack when that pack is also sampled.
Writes skeptic_leak/01_*.csv.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

S = "/home/user/kh16-scratch"
RAW = S + "/skraw"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_leak")
URL = "https://github.com/misiti15/mcf/releases/download/{tag}/{name}"

SAMPLE = ["2025-08-12", "2026-01-14",                                   # DEV (2-year history bars)
          "2026-06-10", "2026-07-15", "2026-09-10", "2026-10-02", "2026-10-05",   # HOLDOUT 2-year
          "2026-10-08", "2026-10-20", "2026-10-29", "2026-10-30", "2026-11-05", "2026-11-06", "2026-11-17",
          "2026-12-03", "2026-12-09", "2026-12-17", "2026-12-22"]       # HOLDOUT Live


def tag_of(day: str) -> str:
    return ("bars-" if day >= "2026-10-06" else "bars2y-") + day[:7]


def get(day: str, kind: str) -> str:
    assert day >= "2025-08-01" and day <= "2026-12-23"
    name = f"{kind}-{day}.parquet"
    dest = os.path.join(RAW, name)
    if not os.path.exists(dest):
        r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "-o", dest + ".tmp",
                            URL.format(tag=tag_of(day), name=name)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[:200]
        os.replace(dest + ".tmp", dest)
    return dest


def minute_frame(day: str) -> tuple[pd.DataFrame, dict]:
    d = pd.read_parquet(get(day, "1min"))
    assert d.ts.min() >= pd.Timestamp("2025-03-01", tz="UTC")
    d["symbol"] = d["symbol"].astype(str)
    et = d.ts.dt.tz_convert("America/New_York")
    d["m"] = (et.dt.hour * 60 + et.dt.minute) - 570
    info = {"n_raw": len(d), "n_pre": int((d.m < 0).sum()), "n_post": int((d.m >= 390).sum()),
            "n_other_date": int((et.dt.strftime("%Y-%m-%d") != day).sum())}
    d = d[(d.m >= 0) & (d.m < 390)].sort_values(["symbol", "m"]).reset_index(drop=True)
    return d, info


def daily_frame(day: str) -> pd.DataFrame:
    d = pd.read_parquet(get(day, "1day"))
    d["symbol"] = d["symbol"].astype(str)
    d["date"] = d.ts.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
    assert d.date.min() >= "2025-03-01"
    return d[d.date <= day]


def restriction(day: str, mn: pd.DataFrame, dl: pd.DataFrame) -> pd.DataFrame:
    spy = sorted(dl[dl.symbol == "SPY"].date.unique())
    prior = [x for x in spy if x < day]
    p1, p2 = prior[-1], prior[-2]
    a = dl[dl.date == p1].set_index("symbol")
    b = dl[dl.date == p2].set_index("symbol")
    r = pd.DataFrame(index=sorted(mn.symbol.unique()))
    r["pc"] = a.close.reindex(r.index)
    r["pd_low"] = a.low.reindex(r.index)
    r["pc2"] = b.close.reindex(r.index)
    r["carry"] = (r.pd_low <= 0.90 * r.pc2).fillna(False)
    r["line"] = 0.90 * r.pc
    mn = mn.join(r.line, on="symbol")
    first = mn.groupby("symbol").first()
    r["o_first"] = first.open
    r["m_first"] = first.m
    hit = mn[mn.low <= mn.line].groupby("symbol").first()
    r["t10"] = hit.m.reindex(r.index).fillna(-1).astype(int)
    r["trip_open"] = hit.open.reindex(r.index)
    r["open_under"] = (~r.carry) & (r.o_first <= r.line)
    rf = np.where(r.carry | r.open_under, 0,
                  np.where(r.t10 >= 0, np.where(r.trip_open <= r.line, r.t10, r.t10 + 1), -1))
    r["rfrom"] = np.where(r.pc.notna(), rf, -9)
    r["day_low"] = mn.groupby("symbol").low.min()
    # how marginal is the trip: bars with low <= line, bars with CLOSE <= line
    r["n_bars_low_under"] = mn[mn.low <= mn.line].groupby("symbol").size().reindex(r.index).fillna(0).astype(int)
    r["n_bars_close_under"] = mn[mn.close <= mn.line].groupby("symbol").size().reindex(r.index).fillna(0).astype(int)
    hitc = mn[mn.close <= mn.line].groupby("symbol").first()
    r["t10_close"] = hitc.m.reindex(r.index).fillna(-1).astype(int)
    r["p1"], r["p2"] = p1, p2
    return r.reset_index(names="symbol")


def d950(mn: pd.DataFrame, names: pd.DataFrame, atr_col: str) -> pd.DataFrame:
    """Own catalogue rebuild on dense arrays built here (not the builder's grid loader)."""
    syms = names.symbol.to_numpy()
    idx = {s: i for i, s in enumerate(syms)}
    sub = mn[mn.symbol.isin(idx)]
    n = len(syms)
    O = np.full((n, 390), np.nan); H = O.copy(); L = O.copy(); C = O.copy()
    ri = sub.symbol.map(idx).to_numpy(); mi = sub.m.to_numpy()
    O[ri, mi], H[ri, mi], L[ri, mi], C[ri, mi] = sub.open, sub.high, sub.low, sub.close
    Cf = pd.DataFrame(C).ffill(axis=1).to_numpy()
    best = np.full(n, -np.inf); t0 = np.full(n, -1); t1 = np.full(n, -1); ext = np.full(n, np.nan); dec = ext.copy()
    for m0 in range(20, 361, 5):
        c = Cf[:, m0 - 1]
        k = min(m0 + 89, 384)
        w = L[:, m0:k + 1]
        cnt = (~np.isnan(w)).sum(axis=1)
        ok = (cnt >= 5) & np.isfinite(c)
        wl = np.where(np.isnan(w), np.inf, w)
        lo = wl.min(axis=1); am = wl.argmin(axis=1)
        mv = c - lo
        upd = ok & (mv > best)
        best[upd], t0[upd], t1[upd], ext[upd], dec[upd] = mv[upd], m0, (m0 + am)[upd], lo[upd], c[upd]
    out = names[["symbol", atr_col, "rfrom_mine", "line"]].copy()
    out["t0"], out["t1"], out["dec_px"], out["ext_px"] = t0, t1, dec, ext
    out["S"] = np.where(np.isfinite(best), best, np.nan) / out[atr_col].to_numpy()
    out = out[out.S.notna() & out[atr_col].notna()].sort_values(["S", "symbol"], ascending=[False, True]).head(25).copy()
    out["blocked"] = (out.rfrom_mine >= 0) & (out.t0 >= out.rfrom_mine)
    # S_after: blocked -> S; trip with t0 <= T < t1 -> max(0, min(dec, open at T+1) - ext) / atr; else 0
    sa = []
    for _, x in out.iterrows():
        i = idx[x.symbol]
        if x.blocked:
            sa.append(x.S); continue
        T = x.rfrom_mine - 1 if x.rfrom_mine > 0 else -1      # not blocked, so rfrom = t10 + 1 or t10 (open under line)
        # recover the true trip minute from the bars
        line_hit = np.where(L[i] <= x.line)[0] if np.isfinite(x.line) else []
        T = int(line_hit[0]) if len(line_hit) else -1
        if T >= 0 and x.t0 <= T < x.t1 and T + 1 < 390 and np.isfinite(O[i, T + 1]):
            sa.append(max(0.0, min(x.dec_px, O[i, T + 1]) - x.ext_px) / x[atr_col])
        else:
            sa.append(0.0)
    out["S_after"] = sa
    return out


def main() -> None:
    os.makedirs(OUT, exist_ok=True); os.makedirs(RAW, exist_ok=True)
    per_s, diffs, lists = [], [], []
    for day in SAMPLE:
        held = day >= "2026-06-01"
        nm = pd.read_parquet(S + "/panel/" + ("holdout_outcomes_names.parquet" if held else "names_dev.parquet"),
                             filters=[("session", "==", day)])
        li = pd.read_parquet(S + "/panel/" + ("holdout_outcomes_lists.parquet" if held else "lists_dev.parquet"),
                             filters=[("session", "==", day)])
        r16 = pd.read_parquet(f"{S}/r16/{day}.parquet")
        mn, info = minute_frame(day)
        dl = daily_frame(day)
        R = restriction(day, mn, dl)
        # --- restriction facts against r16 (every pack name)
        z = R.merge(r16[["symbol", "pc", "carry", "tdn_1000", "o_first"]], on="symbol", suffixes=("", "_b"), how="outer", indicator=True)
        both = z[z._merge == "both"]
        hasref = both.pc.notna() | both.pc_b.notna()
        d_pc = int(((both.pc - both.pc_b).abs() > 1e-9).sum() + (both.pc.isna() != both.pc_b.isna()).sum())
        d_carry = int((both.carry.astype(bool) != both.carry_b.fillna(False).astype(bool)).sum())
        d_t10 = int((both.t10[both.pc.notna()] != both.tdn_1000[both.pc.notna()]).sum())
        # --- names panel (U-wide) rfrom
        y = nm[["symbol", "in_uliq", "ref_ok", "atr14", "rfrom", "state", "pc", "carry", "t10"]].merge(
            R.rename(columns={"rfrom": "rfrom_mine", "pc": "pc_mine", "carry": "carry_mine", "t10": "t10_mine"}), on="symbol", how="left")
        ok = y[y.ref_ok]
        d_rfrom = int((ok.rfrom != ok.rfrom_mine).sum())
        # --- daily ATR14 (simple mean of true range over the prior 14 daily rows; independent of minute packs)
        dd = dl[dl.date < day].sort_values(["symbol", "date"]).copy()
        dd["pcl"] = dd.groupby("symbol").close.shift(1)
        dd["tr"] = np.fmax(dd.high - dd.low, np.fmax((dd.high - dd.pcl).abs(), (dd.low - dd.pcl).abs()))
        tail = dd.groupby("symbol").tail(14)
        atrd = tail.groupby("symbol").tr.agg(["mean", "count"])
        y["atr_daily"] = y.symbol.map(atrd["mean"].where(atrd["count"] == 14))
        ul = y[y.in_uliq & y.ref_ok].copy()
        rat = (ul.atr_daily / ul.atr14).dropna()
        # --- D950 rebuilt two ways
        mine = d950(mn, ul, "atr14")
        mine2 = d950(mn, ul[ul.atr_daily.notna()], "atr_daily")
        pl = li[(li.list == "D950")]
        plr = pl[pl.ref_ok]
        def blk(x, b="blocked"):
            return 100 * x.S[x[b]].sum() / x.S.sum()
        common = len(set(mine.symbol) & set(pl.symbol))
        per_s.append({"session": day, "tier": "Live session bars" if day >= "2026-10-06" else "2-year history bars",
                      "block": "HOLDOUT" if held else "DEV", **info,
                      "pack_names": len(R), "names_no_ref_mine": int(R.pc.isna().sum()),
                      "diff_pc": d_pc, "diff_carry": d_carry, "diff_trip_minute": d_t10, "uwide_rows": len(ok),
                      "diff_rfrom_uwide": d_rfrom, "trips_pack_mine": int((R.t10 >= 0).sum()),
                      "carry_pack_mine": int(R.carry.sum()),
                      "uliq_trips_single_bar": int(((ul.t10_mine >= 0) & (ul.n_bars_low_under == 1)).sum()),
                      "uliq_trips_no_close_under": int(((ul.t10_mine >= 0) & (ul.n_bars_close_under == 0)).sum()),
                      "uliq_trips": int((ul.t10_mine >= 0).sum()),
                      "d950_names_common": common, "d950_panel_rows_no_ref": int((~pl.ref_ok).sum()),
                      "BLK_panel": blk(plr), "BLK_mine": blk(mine), "BLK_mine_dailyATR": blk(mine2),
                      "RSIZE_panel": 100 * plr.S_after.sum() / plr.S.sum(),
                      "RSIZE_mine": 100 * mine.S_after.sum() / mine.S.sum(),
                      "d950_names_common_dailyATR": len(set(mine2.symbol) & set(pl.symbol)),
                      "atr_daily_over_minute_median": float(rat.median()), "atr_ratio_p05": float(rat.quantile(.05)),
                      "atr_ratio_p95": float(rat.quantile(.95))})
        mine["session"] = day; mine["src"] = "mine_minuteATR"; mine2["session"] = day; mine2["src"] = "mine_dailyATR"
        lists += [mine, mine2.rename(columns={"atr_daily": "atr14"})]
        bad = ok[ok.rfrom != ok.rfrom_mine]
        if len(bad):
            bad = bad.assign(session=day); diffs.append(bad)
        R.assign(session=day).to_parquet(f"{RAW}/restr_{day}.parquet")
        print(json.dumps(per_s[-1]), flush=True)
    pd.DataFrame(per_s).to_csv(OUT + "/01_rebuild_per_session.csv", index=False, float_format="%.4f")
    pd.concat(lists).to_csv(OUT + "/01_rebuilt_d950_lists.csv", index=False, float_format="%.6f")
    if diffs:
        pd.concat(diffs).to_csv(OUT + "/01_rfrom_differences.csv", index=False)


if __name__ == "__main__":
    main()
