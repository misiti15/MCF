"""I12 / T3 2-year screen, SKEPTIC step 1 (inputs): independent rebuild of what the analyst's screen rows rest on. Own code: nothing imported from mslib / t3_screen_* / the pack.
For every screen signal (symbol, date, tod, side, setup, geom, r from SCREEN_DIR/ck/*.sig) this rebuilds, from the 1-min SIP bars only:
  (a) the 6 readings at the last 3-min bar (09:30 grid) that closed at or before the signal clock time, with plain causal loops over bars <= that bar of the same session
      (definitions re-typed from PREREG "The 16 readings"; a 3-min bar without a trade carries the last close; bars before the session's first trade are not a reading);
  (b) the same readings of the same stock at the same clock time on the PREVIOUS session (a wrong-day placebo reading, [added]);
  (c) the side-signed return of that last 3-min bar and of the 3 bars before the signal (controls, [added]);
  (d) the entry price = close of the 1-min bar that starts one minute before the signal time (to check the frame row really closes at hh:mm, i.e. the reading is not later than entry);
  (e) a GROSS R of my own for the fixed geometries (target / stop in units of R = 0.25 x atr_d, walked on 1-min bars after the entry minute, flat at 15:55), no costs,
      to check the screen R is below gross by a cost (costs are in). holdtr (trailing) is not rebuilt.
usage: skeptic_t3screen_inputs.py SCREEN_DIR BARS1 OUT.parquet
Educational only - not financial advice."""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
X, B1, OUT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; NY = "America/New_York"
GEO = {"t1s1": (1.0, 1.0), "t05s1": (0.5, 1.0), "t1s05": (1.0, 0.5), "t05s05": (0.5, 0.5), "hold": (0.0, 1.0)}
RD = ["clv0", "ms_streak", "ms_pos3", "ms_body3", "ms_wick3", "ms_hhll"]


def readings(o, h, l, c, first):
    """causal loop over one session's 130 three-minute bars; returns dict reading -> (130,) ; value at bar b uses bars <= b only"""
    n = len(c); R = {k: np.full(n, np.nan) for k in RD + ["ret1", "ret3"]}; up = dn = hh = ll = 0
    for b in range(n):
        if not np.isfinite(c[b]): break
        d = np.sign(c[b] - o[b]) if b == 0 else np.sign(c[b] - c[b - 1]); up = up + 1 if d > 0 else 0; dn = dn + 1 if d < 0 else 0
        hh = hh + 1 if (b > 0 and h[b] > h[b - 1]) else 0; ll = ll + 1 if (b > 0 and l[b] < l[b - 1]) else 0
        if b < first: continue                                   # no trade yet this session: not a reading
        rg = h[b] - l[b]; R["clv0"][b] = ((c[b] - l[b]) - (h[b] - c[b])) / rg if rg > 0 else 0.0
        R["ms_streak"][b] = max(-8, min(8, up - dn)); R["ms_hhll"][b] = max(-8, min(8, hh - ll))
        if b >= 1: R["ret1"][b] = c[b] / c[b - 1] - 1
        if b >= 3: R["ret3"][b] = c[b] / c[b - 3] - 1
        if b >= 2:
            H3 = max(h[b - 2:b + 1]); L3 = min(l[b - 2:b + 1]); w = H3 - L3
            R["ms_pos3"][b] = ((c[b] - L3) - (H3 - c[b])) / w if w > 0 else 0.0; R["ms_body3"][b] = (c[b] - o[b - 2]) / w if w > 0 else 0.0
            sr = sum(h[j] - l[j] for j in (b - 2, b - 1, b)); lw = sum(min(o[j], c[j]) - l[j] for j in (b - 2, b - 1, b)); uw = sum(h[j] - max(o[j], c[j]) for j in (b - 2, b - 1, b))
            R["ms_wick3"][b] = (lw - uw) / sr if sr > 0 else 0.0
    return R


def bars3(m):
    """m: one session's 1-min bars indexed by minute-of-session 0..389 (missing minutes absent) -> o, h, l, c (130,), first traded bar. No-trade bar = last close; before the first trade = first close (as Hunch)."""
    o = np.full(130, np.nan); h = o.copy(); l = o.copy(); c = o.copy(); k = (m.index.to_numpy() // 3)
    for b, g in m.groupby(k):
        o[b] = g.open.iloc[0]; h[b] = g.high.max(); l[b] = g.low.min(); c[b] = g.close.iloc[-1]
    tr = np.isfinite(c)
    if not tr.any(): return o, h, l, c, 999
    first = int(tr.argmax()); last = np.nan
    for b in range(130):
        if tr[b]: last = c[b]
        elif np.isfinite(last): o[b] = h[b] = l[b] = c[b] = last
    o[:first] = h[:first] = l[:first] = c[:first] = c[first]; return o, h, l, c, first


def gross(m, mi, side, Rv, up, dn):
    """entry at the close of minute mi (the minute that ends at the signal time); walk later 1-min bars to 15:55; stop first in a bar; flat at the last close <= 15:55"""
    if mi not in m.index or not (Rv > 0): return np.nan, np.nan
    e = m.close.loc[mi]; p = m.loc[mi + 1:384]
    if not len(p): return e, np.nan
    stop = e - side * dn * Rv; tgt = e + side * up * Rv
    for hi, lo in zip(p.high.to_numpy(), p.low.to_numpy()):
        if side * ((lo if side == 1 else hi) - stop) <= 0: return e, -dn
        if up > 0 and side * ((hi if side == 1 else lo) - tgt) >= 0: return e, up
    return e, side * (p.close.iloc[-1] - e) / Rv


if __name__ == "__main__":
    t = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(X / "ck" / "*.sig")))], ignore_index=True); t["date"] = t.date.astype(str); t["symbol"] = t.symbol.astype(str)
    assert t.date.min() >= "2026-01-01" and t.date.max() <= "2026-09-15"
    fr = pd.concat([pd.read_parquet(f, columns=["symbol", "date", "tod", "close", "atr_d"]) for f in glob.glob(str(X / "h2y" / "frames" / "month=*" / "*.parquet"))]); fr["date"] = fr.date.astype(str); fr["symbol"] = fr.symbol.astype(str)
    t = t.merge(fr.rename(columns={"close": "frame_close"}), on=["symbol", "date", "tod"], how="left", validate="m:1"); t["mins"] = t.tod // 100 * 60 + t.tod % 100 - 570; t["bb"] = t.mins // 3 - 1
    rows = []
    for si, (s, g) in enumerate(t.groupby("symbol")):
        b = pd.concat([pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", pd.Timestamp(a, tz=NY)), ("t", "<", pd.Timestamp(z, tz=NY))]) for a, z in (("2025-12-15", "2026-04-01"), ("2026-07-15", "2026-09-16"))])
        b.index = b.index.tz_convert(NY); b = b[~b.index.duplicated()].sort_index(); mn = b.index.hour * 60 + b.index.minute - 570; b = b[(mn >= 0) & (mn < 390)]; b["d"] = b.index.strftime("%Y-%m-%d"); b["m"] = (b.index.hour * 60 + b.index.minute - 570)
        assert not ((b.d >= "2024-11-01") & (b.d <= "2025-02-28")).any() and not ((b.d >= "2026-04-01") & (b.d <= "2026-06-30")).any() and b.d.max() <= "2026-09-15"
        days = sorted(b.d.unique()); S = {d: m.set_index("m") for d, m in b.groupby("d")}; F = {}
        def feats(d):
            if d not in F: o, h, l, c, first = bars3(S[d]); F[d] = (readings(o, h, l, c, first), first)
            return F[d]
        for d, gd in g.groupby("date"):
            if d not in S: rows.append(gd.assign(sk_missing=True)[["symbol", "date", "tod", "setup", "sk_missing"]]); continue
            R, first = feats(d); i = days.index(d); Rp = feats(days[i - 1])[0] if i > 0 else None; bb = gd.bb.to_numpy(); q = gd[["symbol", "date", "tod", "setup"]].copy(); q["sk_missing"] = False; q["sk_first"] = first; q["prev_date"] = days[i - 1] if i > 0 else ""
            for k in RD + ["ret1", "ret3"]:
                q["sk_" + k] = R[k][bb]
                if k in RD: q["pv_" + k] = Rp[k][bb] if Rp is not None else np.nan
            m = S[d]; E = {}
            for mi, side, Rv, ge in zip(gd.mins.to_numpy() - 1, gd.side.to_numpy(), 0.25 * gd.atr_d.to_numpy(float), gd.geom.to_numpy()):
                key = (mi, side, ge)
                if key not in E: E[key] = gross(m, mi, side, Rv, *GEO[ge]) if ge in GEO else ((m.close.loc[mi] if mi in m.index else np.nan), np.nan)
            q["sk_entry"] = [E[(mi, sd, ge)][0] for mi, sd, ge in zip(gd.mins.to_numpy() - 1, gd.side.to_numpy(), gd.geom.to_numpy())]; q["sk_gross"] = [E[(mi, sd, ge)][1] for mi, sd, ge in zip(gd.mins.to_numpy() - 1, gd.side.to_numpy(), gd.geom.to_numpy())]
            rows.append(q)
        if si % 20 == 0: print(si, s, flush=True)
    q = pd.concat(rows, ignore_index=True); assert len(q) == len(t); t = t.merge(q, on=["symbol", "date", "tod", "setup"], how="left", validate="1:1"); t.to_parquet(OUT, index=False); print("DONE", len(t), "rows ->", OUT)
