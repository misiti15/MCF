"""B16 skeptic 1: second pass. My first pass dropped sessions with under 60 paired bars from the beta window (not in PREREG.md). Redo only the symbols that lost events with that rule off.
python sk1_thin.py old|new ; then SK1_DIR=sk1_thin SK1_SFX=_all python sk1_compare.py old|new . Educational only - not financial advice."""
import glob, pickle, sys, time
import pandas as pd, sk1_rebuild as S
rg = sys.argv[1]; S.MINP = 1; T2 = S.TMP.parent / "sk1_thin"; T2.mkdir(exist_ok=True); z = pd.read_parquet(S.TMP / f"diff_{rg}.parquet"); redo = sorted(z[(z._merge == "right_only") & (z.ev != 15)].symbol.unique()); ctx = S.context(rg); t0 = time.time()
for f in sorted(glob.glob(str(S.TMP / f"{rg}_*.pkl"))):
    a, o, days = pickle.load(open(f, "rb")); mine = [s for s in redo if s in o]; a = [a[~a.symbol.isin(mine)]]
    for s in mine: e, ok, pct, A, _ = S.one(s, S.read(s, rg), ctx); a.append(e); o[s] = (S.np.flatnonzero(ok), pct[ok], A[:, ok].astype("f4"))
    pickle.dump((pd.concat(a), o, days), open(T2 / f.split("/")[-1], "wb"))
print(rg, len(redo), "symbols redone", round(time.time() - t0), "s")
