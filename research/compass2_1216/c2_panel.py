"""COMPASS2 step 1: point-in-time 15-min mark panel (09:45..15:45) for every open-history session, with the live W60
reading recomputed exactly as mcf.report.compass_live.compute does (vectorised; parity checked in c2_parity.py).
Inputs (c2_fetch.py): SPY/QQQ/IWM 1-min SIP bars, 200 Hunch names + 11 sectors 15-min SIP bars. The close of the 15-min
bar that starts at T-15 is the last 1-minute close before T, so breadth_open at a 15-min mark equals the live value.
Half days are dropped (COMPASS-HALF). Locked block 2024-11-01..2025-02-28 never fetched and asserted absent.
    python c2_panel.py <datadir>   -> <datadir>/panel.parquet (one row per date x mark), <datadir>/days.parquet
Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from mcf.report import compass_live as CL  # noqa: E402

D = Path(sys.argv[1])
MARKS = CL.MARKS
NM = 390
U = CL.universe()


def day_arrays(g):
    m = (g.ts.dt.hour * 60 + g.ts.dt.minute).values - 570
    C = np.full(NM, np.nan); C[m] = g.close.values
    C = pd.Series(C).ffill().values
    H = np.full(NM, np.nan); H[m] = g.high.values
    L = np.full(NM, np.nan); L[m] = g.low.values
    tp = np.zeros(NM); v = np.zeros(NM)
    tp[m] = (g.high.values + g.low.values + g.close.values) / 3; v[m] = g.volume.values
    return dict(o=float(g.open.values[0]), c=C, h=H, l=L, ctpv=np.cumsum(tp * v), cv=np.cumsum(v), first=int(m.min()),
                last=int(m.max()))


def main():
    ix = pd.read_parquet(D / "idx1m.parquet")
    nm = pd.read_parquet(D / "names15.parquet")
    for x in (ix, nm):
        x["date"] = x.ts.dt.strftime("%Y-%m-%d")
        assert not ((x.date >= "2024-11-01") & (x.date <= "2025-02-28")).any()
    nm = nm[nm.symbol.isin(U)]
    nm["k"] = ((nm.ts.dt.hour * 60 + nm.ts.dt.minute) - 570) // 15
    nmd = {d: g for d, g in nm.groupby("date")}
    rows, drows = [], []
    spyd = ix[ix.symbol == "SPY"].groupby("date")
    prev_close = None
    closes = []
    for d, g in ix.groupby("date"):
        a = {s: day_arrays(gg.sort_values("ts")) for s, gg in g.groupby("symbol")}
        if "SPY" not in a or a["SPY"]["last"] < 385 or a["SPY"]["first"] > 2:
            prev_close = a["SPY"]["c"][-1] if "SPY" in a else prev_close
            continue                                   # half day / broken day
        S = a["SPY"]
        # names: open and close per 15-min bar index k (0..25), ffilled; presence from the first bar
        gn = nmd.get(d)
        if gn is None:
            continue
        piv = gn.pivot_table(index="symbol", columns="k", values="close", aggfunc="last").reindex(columns=range(26))
        first_k = gn.groupby("symbol").k.min().reindex(piv.index)
        op = gn.sort_values("ts").groupby("symbol").open.first().reindex(piv.index)
        pc = piv.ffill(axis=1).values
        ER = slice(0, 20)                              # 09:30..09:49 = the 09:30-09:50 range
        er_hi, er_lo = np.nanmax(S["h"][ER]), np.nanmin(S["l"][ER])
        p950 = S["c"][19]
        q950 = a["QQQ"]["c"][19] / a["QQQ"]["o"] - 1 if "QQQ" in a else np.nan
        i950 = a["IWM"]["c"][19] / a["IWM"]["o"] - 1 if "IWM" in a else np.nan
        closes.append((d, S["c"][-1]))
        st = {}
        for T in MARKS:
            i = T - 570 - 1                            # last minute index closed by T
            k = (T - 570 - 1) // 15
            have = (first_k.values <= k)
            up = pc[have, k] > op.values[have]
            bo = 0.5 if T == 585 else (float(np.mean(up)) if have.sum() else np.nan)
            vw = S["ctpv"][i] / S["cv"][i]
            r = dict(date=d, T=T, spy_px=S["c"][i], spy_fo=S["c"][i] / S["o"] - 1, spy_vw=S["c"][i] / vw - 1,
                     qqq_fo=a["QQQ"]["c"][i] / a["QQQ"]["o"] - 1 if "QQQ" in a else np.nan,
                     iwm_fo=a["IWM"]["c"][i] / a["IWM"]["o"] - 1 if "IWM" in a else np.nan, bo=bo, bn=int(have.sum()),
                     hi_sofar=np.nanmax(S["h"][:i + 1]), lo_sofar=np.nanmin(S["l"][:i + 1]))
            rows.append(r)
        drows.append(dict(date=d, open=S["o"], close=S["c"][-1], prev_close=prev_close, p950=p950, q950_fo=q950, i950_fo=i950, er_hi=er_hi,
                          er_lo=er_lo, hi=np.nanmax(S["h"]), lo=np.nanmin(S["l"]),
                          t_hi=int(np.nanargmax(S["h"][20:]) + 20), t_lo=int(np.nanargmin(S["l"][20:]) + 20),
                          spy_c=S["c"].round(4).tolist()))
        prev_close = S["c"][-1]
    p = pd.DataFrame(rows)
    dd = pd.DataFrame(drows)
    # prev_close only valid when the previous session is the previous trading day in the data (gap across the
    # locked block / a dropped day is set NaN)
    dd["prev_date"] = dd.date.shift(1)
    bd = pd.to_datetime(dd.date)
    ok = (bd - pd.to_datetime(dd.prev_date)).dt.days <= 4
    dd.loc[~ok, "prev_close"] = np.nan
    p.to_parquet(D / "panel.parquet"); dd.to_parquet(D / "days.parquet")
    print(len(dd), "days", len(p), "marks")


if __name__ == "__main__":
    main()
