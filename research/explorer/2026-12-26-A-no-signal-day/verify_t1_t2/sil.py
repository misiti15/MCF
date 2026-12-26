"""My full-universe hits vs T1 on silent days; my class counts for CONDS modules vs T1's."""
from vlib import *; from pop import d as POP
done = [d for d in DAYS if (W / f"C_{d}.parquet").exists()]; K = ["date", "account", "setup"]; H = pd.concat(pd.read_parquet(W / f"H_{d}.parquet") for d in done); C = pd.concat(pd.read_parquet(W / f"C_{d}.parquet") for d in done)
T = pd.read_parquet(S / "hits.parquet"); CL = pd.read_parquet(S / "classes.parquet"); s = CL[CL.date.isin(done)]; c = K + ["symbol", "tod"]
j = H.merge(s[K], on=K)[c].merge(T.merge(s[K], on=K)[c], on=c, how="outer", indicator=True); print(len(done), "sessions, silent setup-days", len(s), "hits", j._merge.value_counts().to_dict()); print(j[j._merge != "both"].to_string())
mine = set(map(tuple, H.merge(s[K], on=K)[K].drop_duplicates().to_numpy())); print("silent days with a hit, mine", len(mine), "T1", int(s.cls.str.startswith("1").sum()))
x = C[C.nosig].merge(CL[K + ["cls", "cls_raw", "bars_gate_on", "names"]], on=K, suffixes=("", "_t1")); print("tradable-name count equal", (x.names == x.names_t1).mean(), "max diff", (x.names - x.names_t1).abs().max())
q = x[x.conds & (x.bars > 0)].copy(); hasg = q.bars_gate_on >= 0
def f(r, g):
    if r.both > 0: return "1"
    if g and r.gate_bars == 0: return "2"
    return "4" if r.stock == 0 else "3"
q["me"] = [f(r, g) for r, g in zip(q.itertuples(), hasg)]; q["t"] = q.cls_raw.str[0]; print("CONDS silent days", len(q), "split != mask on", int((q.bad > 0).sum()), "errors", q.err.notna().sum(), "gate NaN days", int((q.gnan > 0).sum())); print(pd.crosstab(q.me, q.t)); print(pd.crosstab(q.me, q.cls)); print(q[q.me != q.t][K + ["names", "bars", "gate_bars", "bars_gate_on", "stock", "gnan", "bad", "me", "cls_raw"]].to_string())
