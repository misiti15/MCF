"""Part 0c: what bars_since_hod / rvol_day / bear_div really measure (no R scored). Educational only - not financial advice."""
import json, sys, io, contextlib
from pathlib import Path
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    from p0_gate import P, a, day, tod, sd, OUT
C = Path("/home/user/MCF/data/cache_hist/1Min"); rng = np.random.default_rng(2)
mism = tot = 0; recent = q3 = 0; sc = np.asarray(P.sym_codes)
for s in ("NVDA", "AMD", "JPM", "XOM", "COIN", "PLTR"):
    m = pd.read_parquet(C / f"{s}.parquet"); m.index = m.index.tz_convert("America/New_York")
    f = m.resample("5min").agg({"high": "max", "close": "last"}).dropna(); dd = f.index.strftime("%Y-%m-%d")
    hh = f.high.groupby(dd).cummax(); e = f.index + pd.Timedelta(minutes=5)
    t = pd.DataFrame({"d": dd, "tod": e.hour * 100 + e.minute, "chod": (f.close >= hh).to_numpy(), "newhigh": (f.high > hh.groupby(dd).shift(1).fillna(-1)).to_numpy()})
    t = t[(t.tod >= 950) & (t.tod <= 1500)]; g = t.groupby("d")
    since = lambda c: g[c].transform(lambda x: pd.Series(np.arange(len(x)) - pd.Series(np.where(x, np.arange(len(x)), np.nan)).ffill().to_numpy(), x.index))
    t["bsc"], t["bsn"] = since("chod"), since("newhigh")
    k = np.flatnonzero(sc == np.flatnonzero(P.sym_names == s)[0])
    p = pd.DataFrame({"d": P.days[day[k]], "tod": tod[k], "v": a["bars_since_hod"][k].astype(float)}).merge(t, on=["d", "tod"])
    same = (p.v == p.bsc) | (p.v.isna() & p.bsc.isna()); mism += int((~same).sum()); tot += len(p)
    z = p[p.v >= 3]; q3 += len(z); recent += int((z.bsn < 3).sum())
out = {"rows_checked": tot, "mismatch_if_defined_as_close_at_HOD": mism, "rows_bars_since_hod_ge3": q3, "of_those_real_new_high_in_last_3_bars": recent}
u = np.flatnonzero((tod >= 1100) & (tod <= 1400) & (a["spy_fo"] > np.float16(.25))); u = u[a["adv20"][u] >= 95e6]
v = u[a["ret_since950_atr"][u] >= .5]; out["S2_leader_rows"] = len(v); out["S2_leader_rows_bars_since_hod_NaN"] = float(np.isnan(a["bars_since_hod"][v]).mean())
u = np.flatnonzero((tod >= 1030) & (tod <= 1400) & (a["spy_fo"] > np.float16(.25))); u = u[a["adv20"][u] >= 95e6]
u = u[(a["bear_div"][u] == 1) & (a["fromOpen_atr"][u] >= .5)]; out["S4_rows_before_rvol"] = len(u); out["S4_share_rvol_day_le_1"] = float((a["rvol_day"][u] <= 1).mean())
print(json.dumps(out, indent=1)); (OUT / "p0_semantics.json").write_text(json.dumps(out, indent=1))
