"""B3 task 3 (POST HOC): entry-side cost in R per panel row. Price = last 1-min close at or before 09:50 of the symbol-day (day price, not the entry price);
R$ = 0.25 x ATR% x price; production cost = tier x (1c + 1 bp) x time-of-day multiplier. Writes scratch arrays px (rows). No locked dates are used.
Educational only - not financial advice.   carry_price.py <scratch dir>"""
import datetime as dt, sys
from multiprocessing import get_context
import pyarrow.parquet as pq
from common import *
T = Path(sys.argv[1]); D1 = Path(os.environ.get("MCF_ROOT")) / "data/cache_hist/1Min"


def one(sym):
    f = pq.ParquetFile(D1 / f"{sym}.parquet"); ix = [c for c in f.schema_arrow.names if c not in ("open", "high", "low", "close", "volume")][0]
    z = f.schema_arrow.field(ix).type.tz; ts = lambda s: pd.Timestamp(s, tz=z)
    d = pq.read_table(D1 / f"{sym}.parquet", columns=["close", ix], filters=[[(ix, "<", ts("2024-11-01"))], [(ix, ">=", ts("2025-03-01"))]]).to_pandas()
    t = pd.DatetimeIndex(d[ix] if ix in d else d.index).tz_convert("America/New_York"); m = t.hour * 60 + t.minute; k = (m >= 570) & (m < 590)
    s = pd.Series(d["close"].to_numpy()[k], index=t[k].strftime("%Y-%m-%d")); return sym, s.groupby(level=0).last()


if __name__ == "__main__":
    P = Panel(); di = {d: i for i, d in enumerate(P.days)}; M = np.full((len(P.sym_names), P.n_days), np.nan, np.float32); si = {s: i for i, s in enumerate(P.sym_names)}
    with get_context("fork").Pool(2) as p:
        for s, v in p.imap_unordered(one, [s for s in P.sym_names if (D1 / f"{s}.parquet").exists()], chunksize=8):
            assert not ((v.index >= "2024-11-01") & (v.index <= "2025-02-28")).any()
            k = [(di[d], x) for d, x in v.items() if d in di]
            if k: a, b = zip(*k); M[si[s], list(a)] = b
    # sym_codes are per symbol-day (sd) or per row: use whichever fits
    sc = np.asarray(P.sym_codes); sc = sc[P.sd] if len(sc) != P.n else sc
    px = M[sc, np.asarray(P.day)]; np.save(T / "px.npy", px.astype(np.float32)); print("missing price share", float(np.isnan(px).mean()))
    # check against the panel: a target fill of t05s05 pays only the entry cost, so 0.5 - r = entry cost in R
    g = np.random.default_rng(1).integers(0, P.n, 400000); g.sort(); atr = np.asarray(P.a["atr_d_pct"][g], np.float32); tod = np.asarray(P.a["tod"][g]); gap = np.asarray(P.a["gap"][g], np.float32)
    ec = np.where((np.abs(gap) >= 20) | (px[g] < 5), 3, 1) * (.01 + px[g] * 1e-4) * np.where(tod < 1030, 1.4, 1.) / (.25 * atr / 100 * px[g]); r = np.asarray(P.a["r_long_t05s05"][g], np.float32)
    k = np.isfinite(ec) & (r > 0) & (np.abs(.5 - r - ec) < .05); near = np.isfinite(ec) & (r > .2); q = (.5 - r - ec)[near]
    print("rows with r>0.2:", near.sum(), "share within 0.005R:", float((np.abs(q) < .005).mean()), "within 0.01R", float((np.abs(q) < .01).mean()), "median diff", float(np.median(q)), "ec quantiles", np.nanpercentile(ec, [5, 25, 50, 75, 95]))
