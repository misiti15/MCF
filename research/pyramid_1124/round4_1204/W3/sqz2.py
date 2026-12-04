"""Round 4 wave 3 SQZ2 (W3/PREREG.md): at the squeeze trigger, buy the names whose family short is still open.
Reuses scan.py's family proxy (fam_<month>.parquet rows index the month frame after the 09:50-15:00 filter).
    python sqz2.py SCANDIR OUTDIR        Educational only - not financial advice."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import r4lib as L  # noqa: E402


def mins(t):
    t = np.asarray(t); return (t // 100) * 60 + t % 100


def stop_tgt_times(f, fam):
    c = f.close.to_numpy(float); h = f.high.to_numpy(float); lo = f.low.to_numpy(float); tod = f.tod.to_numpy()
    key = np.char.add(np.char.add(f.symbol.to_numpy().astype(str), "|"), f.date.to_numpy().astype(str))
    starts = np.flatnonzero(np.r_[True, key[1:] != key[:-1]]); ends = np.r_[starts[1:], len(key)]
    seg = np.searchsorted(starts, fam.row.to_numpy(), side="right") - 1
    ex = np.full(len(fam), 9999); kind = np.array([""] * len(fam), dtype=object)
    for j, (i, sg) in enumerate(zip(fam.row.to_numpy(), seg)):
        R = 0.25 * f.atr_d.iat[i]; e = c[i]
        hs = np.flatnonzero(h[i + 1:ends[sg]] >= e + R); ht = np.flatnonzero(lo[i + 1:ends[sg]] <= e - R)
        a = hs[0] if len(hs) else 10**6; b = ht[0] if len(ht) else 10**6
        if min(a, b) < 10**6:
            k = min(a, b); ex[j] = tod[i + 1 + k]; kind[j] = "stop" if a <= b else "target"
    return ex, kind


def triggers(fm, bars):
    """fm: family rows of one date with entry tod, exit tod, kind. Returns {cfg: T}."""
    out = {}
    st = fm[fm.kind == "stop"].groupby("symbol").ex.min()
    for b in bars:
        mb = mins(b)
        if "S1" not in out and 1030 <= b <= 1430:
            if ((mins(st.to_numpy()) <= mb) & (mins(st.to_numpy()) > mb - 10)).sum() >= 10:
                out["S1"] = b
        for cfg, hi in (("S2", 1300), ("S3", 1430)):
            if cfg in out or not (1030 <= b <= hi):
                continue
            # symbols with an open short at some point in the last 30 minutes
            op = fm[(mins(fm.tod.to_numpy()) <= mb) & (mins(fm.ex.to_numpy()) > mb - 30)].symbol.unique()
            stp = st[(mins(st.to_numpy()) <= mb) & (mins(st.to_numpy()) > mb - 30)].index
            if len(stp) >= 5 and len(op) and len(set(stp) & set(op)) / len(op) >= 0.30:
                out[cfg] = b
    return out


if __name__ == "__main__":
    scan, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    rows, trig = [], []
    for p in sorted(scan.glob("fam_*.parquet")):
        m = p.stem.split("_", 1)[1]
        fam = pd.read_parquet(p, columns=["cfg", "symbol", "date", "tod", "row"])
        f = L.load_month(m)
        f = f[(f.tod >= 950) & (f.tod <= 1500)].reset_index(drop=True)
        assert (f.symbol.to_numpy()[fam.row.to_numpy()] == fam.symbol.to_numpy()).all()
        fam["ex"], fam["kind"] = stop_tgt_times(f, fam)
        idx = pd.Series(np.arange(len(f)), index=pd.MultiIndex.from_arrays([f.symbol.to_numpy(), f.date.to_numpy(), f.tod.to_numpy()]))
        for d, fm in fam.groupby("date"):
            bars = sorted(set(f.tod[f.date == d]))
            for cfg, T in triggers(fm, bars).items():
                trig.append(dict(date=d, cfg=cfg, T=T))
                openn = fm[(fm.tod < T) & (fm.ex > T)].symbol.unique()
                sel = [idx.get((s, d, T)) for s in openn]
                sel = np.array([i for i in sel if i is not None], int)
                if not len(sel):
                    continue
                s = f.iloc[sel]
                s = s[s.close >= 5]
                g, k, n, n8 = L.outcomes(s, "t1s1", 1)
                rows.append(pd.DataFrame({"cfg": cfg, "symbol": s.symbol.to_numpy(), "date": d, "tod": T, "gross": g,
                                          "kind": k, "net": n, "net8": n8}))
        print(m, len(trig), flush=True)
    R = pd.concat(rows, ignore_index=True); R = R[np.isfinite(R.net)]
    R["split"] = L.split_of(R.date); L.no_locked(R.date.unique())
    R.to_parquet(out / "sqz2_trades.parquet", index=False)
    G = pd.DataFrame(trig); G["split"] = L.split_of(G.date); G.to_parquet(out / "sqz2_trig.parquet", index=False)
    F = pd.concat([pd.read_parquet(q, columns=["date", "net", "split"]) for q in sorted(scan.glob("fam_*.parquet"))])
    for c in ("S1", "S2", "S3"):
        for w in ("FIT", "CHECK", "T2"):
            x = R[(R.cfg == c) & (R.split == w)]
            st = L.dstats(x.net, x.date)
            fd = F[F.split == w].groupby("date").net.sum()
            on = x.groupby("date").net.sum().reindex(fd.nsmallest(10).index, fill_value=0).sum() if len(x) else 0
            print(c, w, "trig days", int(((G.cfg == c) & (G.split == w)).sum()), st,
                  "lr8", round(x.net8.mean(), 4) if len(x) else None, "gross", round(x.gross.mean(), 4) if len(x) else None,
                  "R on book worst10", round(float(on), 2))
