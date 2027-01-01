"""I12 / T3 2-year screen, alignment check (INPUT AGAINST INPUT, no R, no outcome): every screen frame row against the pack's Hunch 3-min bar its reading is taken from.
usage: t3_screen_align.py SCREEN_DIR PACK RESULTS -> RESULTS/t3_screen_align.csv. On a 15-min mark the frame row's close must equal that 3-min bar's close. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pds
sys.path.insert(0, str(Path(__file__).resolve().parent)); import t3_screen_env as SE, t3_screen_ms as E  # noqa: E402
X, PACK, RES = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); BF, lib = SE.patch(X); pdates = json.load(open(f"{PACK}/meta.json"))["dates"]; o = []
for m in SE.MONTHS:
    df = pds.dataset(f"{lib.DATA}/frames/month={m}", format="parquet").to_table(columns=["symbol", "date", "tod", "close", "adv20"]).to_pandas(); df["date"] = df.date.astype(str).str[:10]; df = df[(df.date <= SE.LAST) & (df.adv20 >= 20e6) & (df.tod >= 950) & (df.tod <= 1500)]
    dates = sorted(df.date.unique()); miss = [d for d in dates if d not in pdates]; assert not miss, miss; G, gd, gs, first = E.grid(PACK, dates); ii = df.date.map({d: i for i, d in enumerate(gd)}).to_numpy(); ss = df.symbol.astype(str).map({x: i for i, x in enumerate(gs)}).to_numpy().astype(int); bb = E.bar_at(df.tod.to_numpy(int))
    nt = first[ii, ss] > bb; rc = np.asarray(np.load(f"{PACK}/raw_c.npy", mmap_mode="r")[np.array([pdates.index(d) for d in dates])], float); al = (df.tod.to_numpy(int) % 100 % 15 == 0) & ~nt; d_ = np.abs(df.close.to_numpy(float)[al] - rc[ii[al], bb[al], ss[al]])
    ck = E.check(PACK, G, dates); o.append(dict(month=m, sessions=len(dates), symbols=df.symbol.nunique(), rows_0950_1500_adv20m=len(df), not_traded_yet=int(nt.sum()), rows_on_15min_mark=int(al.sum()), close_mismatch_over_1c=int((d_ > 0.011).sum()), close_pack_missing=int(np.isnan(d_).sum()),
        pack_cells_checked=sum(v["stored"] for v in ck.values()), pack_cells_differ=sum(v["differ"] + v["recomputed_missing"] for v in ck.values()), **{f"missing_{r}": int(np.isnan(G[r][ii, bb, ss]).sum()) for r in E.READ}, first_tod=int(df.tod.min()), last_tod=int(df.tod.max())))
o = pd.DataFrame(o); o.to_csv(RES / "t3_screen_align.csv", index=False); pd.set_option("display.width", 250); print(o.T.to_string())
