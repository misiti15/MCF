"""LOCKIN-1130 Part 1 on the 2-year bench: the base Primary book's open+closed curve (bench_base.py) per split.
Peak time, give-back, P(regain the running max | fell D x FIT sd below it) vs the within-day shuffle null, 5-minute
autocorrelation, curve drift per open lot-hour by time of day, open lots at the peak vs later, give-back vs SPY move
signed against the book, and the SPY 10:00 reversal base rate (live window vs the bench).
Usage: python bench_anatomy.py BUILD_DIR LIVE_DIR OUTDIR. Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathstats import BUCKETS, bucket, recover_events, shuffle_null, ac5, day_summary  # noqa: E402
from bench_base import load  # noqa: E402

B, LIVE, OUT = sys.argv[1:4]
C = load(); Z = np.load(f"{B}/base.npz"); I = np.load(f"{B}/idx.npz")
PER = C.groupby("date").per.first()
dates = list(Z["dates"]); CU = Z["curve"].astype(float); NO = Z["nopen"].astype(int); NS = Z["nshort"].astype(int)
SPY = dict(zip(I["dates"], I["SPY"].astype(float)))
dayR = pd.Series(CU[:, -1], index=dates)
SD = dayR[PER.reindex(dayR.index) == "FIT"].std()
rng = np.random.default_rng(1130)
rows, rec, drift = [], [], []
for i, d in enumerate(dates):
    cu = CU[i]; s = day_summary(cu); k = s["peak_m"] - 570
    sp = SPY.get(d); after = np.nan; ext = np.nan
    if sp is not None and np.isfinite(sp[k]) and np.isfinite(sp[-1]):
        after = (sp[-1] / sp[k] - 1) * 100
    netshort = NS[i, k] > NO[i, k] - NS[i, k]
    signed = (after if netshort else -after) if NO[i, k] > 0 and np.isfinite(after) else np.nan
    okm = NO[i] >= 3
    maj = (np.maximum(NS[i], NO[i] - NS[i])[okm] / NO[i][okm]).mean() if okm.any() else np.nan
    majpk = max(NS[i, k], NO[i, k] - NS[i, k]) / NO[i, k] if NO[i, k] else np.nan
    rows.append(dict(date=d, per=PER[d], **s, peak_bucket=bucket(s["peak_m"]), mkt_against=signed, open_at_peak=int(NO[i, k]),
                     open_max_after=int(NO[i, k:].max()), maj_pk=majpk, maj_base=maj))
    for D in (0.5, 1.0, 2.0):
        h, r = recover_events(cu, D * SD)
        hn, rn = shuffle_null(cu, D * SD, rng, n=50)
        rec.append(dict(date=d, per=PER[d], D=D, hit=h, rec=r, nh=hn, nr=rn))
    for a0, b0, lab in BUCKETS:
        i0, i1 = a0 - 570, b0 - 570
        drift.append(dict(per=PER[d], bucket=lab, dR=cu[min(i1, 389)] - cu[i0], lotmin=NO[i, i0:i1].sum()))
    rows[-1]["ac5"] = ac5(cu)[0]
R = pd.DataFrame(rows); RC = pd.DataFrame(rec); DR = pd.DataFrame(drift)
os.makedirs(OUT, exist_ok=True); R.to_csv(f"{OUT}/bench_days.csv", index=False)
T = []
for p in ("FIT", "CHECK", "T2"):
    x = R[R.per == p]; up = x[x.peak >= 0.25 * SD]
    T.append(dict(per=p, days=len(x), R_day=x.close.mean(), red=int((x.close <= 0).sum()), peak_med=x.peak.median(),
                  giveback_mean=x.giveback.mean(), up_days=len(up), up_red=int((up.close <= 0).sum()),
                  up_kept_half=int((up.close >= 0.5 * up.peak).sum()), up_pk_before_1100=(up.peak_m < 660).mean(),
                  up_pk_after_1400=(up.peak_m >= 840).mean(), open_at_peak=x.open_at_peak.mean(),
                  open_max_after=x.open_max_after.mean(), maj_pk=x.maj_pk.mean(), maj_base=x.maj_base.mean(), ac5=x.ac5.mean()))
T = pd.DataFrame(T)
G = RC.groupby(["per", "D"]).agg(events=("hit", "sum"), recovered=("rec", "sum"), nh=("nh", "sum"), nr=("nr", "sum"))
G["P_obs"] = G.recovered / G.events; G["P_null"] = G.nr / G.nh
PB = R[R.peak >= 0.25 * SD].groupby(["per", "peak_bucket"]).size().unstack(fill_value=0)
D2 = DR.groupby(["per", "bucket"]).sum(); D2["R_per_lot_hour"] = D2.dR / D2.lotmin * 60
up = R[(R.peak >= 0.25 * SD) & R.mkt_against.notna()].copy(); up["gb_sd"] = up.giveback / SD
reg = []
for p, x in up.groupby("per"):
    b = np.polyfit(x.mkt_against, x.gb_sd, 1); rr = np.corrcoef(x.mkt_against, x.gb_sd)[0, 1]
    reg.append(dict(per=p, n=len(x), slope_sd_per_pct=b[0], r=rr, r2=rr ** 2, against_share=(x.mkt_against > 0).mean(),
                    gb_sd_against=x[x.mkt_against > 0].gb_sd.mean(), gb_sd_with=x[x.mkt_against <= 0].gb_sd.mean()))
REG = pd.DataFrame(reg)
# SPY 10:00 reversal base rate: open->10:00 move >= 0.4% (either sign); reversal = 10:00->11:00 moves the other way
def rev_stats(grids):
    out = []
    for d, g in grids.items():
        if g is None or not np.isfinite(g[[0, 30, 60, 89, 389]]).all():
            continue
        m1 = g[30] / g[0] - 1; m2 = g[90] / g[30] - 1; m3 = g[-1] / g[30] - 1
        out.append(dict(date=d, m1=m1 * 100, m2=m2 * 100, m3=m3 * 100))
    x = pd.DataFrame(out)
    big = x[x.m1.abs() >= 0.4]
    return dict(days=len(x), big_moves=len(big), rev_by_1100=float((np.sign(big.m2) == -np.sign(big.m1)).mean()) if len(big) else np.nan,
                rev_to_close=float((np.sign(big.m3) == -np.sign(big.m1)).mean()) if len(big) else np.nan,
                med_retrace_1100=float((-big.m2 / big.m1).median()) if len(big) else np.nan,
                all_rev_by_1100=float((np.sign(x.m2) == -np.sign(x.m1)).mean()))
bench_rev = {p: rev_stats({d: SPY.get(d) for d in dates if PER[d] == p}) for p in ("FIT", "CHECK", "T2")}
IL = pd.read_parquet(f"{LIVE}/idx_live.parquet"); IL["ts"] = pd.to_datetime(IL.ts, utc=True).dt.tz_convert("America/New_York")
IL = IL[IL.symbol == "SPY"]; IL["d"] = IL.ts.dt.strftime("%Y-%m-%d"); IL["m"] = IL.ts.dt.hour * 60 + IL.ts.dt.minute - 570
lg = {}
for d, g in IL.groupby("d"):
    a = pd.Series(np.nan, index=range(390)); g = g[(g.m >= 0) & (g.m < 390)]; a.loc[g.m.to_numpy()] = g.close.to_numpy()
    lg[d] = a.ffill().bfill().to_numpy()
live_rev = rev_stats(lg)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
txt = f"BENCH base Primary book (P4, LIVE-L). FIT daily sd {SD:.2f}R\n" + T.round(3).to_string(index=False)
txt += "\n\nPEAK TIME BUCKETS, days with peak >= 0.25 sd\n" + PB.to_string()
txt += "\n\nP(regain running max | fell D x sd below it, while up) vs within-day shuffle null\n" + G.round(3).to_string()
txt += "\n\nCURVE DRIFT PER OPEN LOT-HOUR BY TIME OF DAY\n" + D2.R_per_lot_hour.unstack().round(3).to_string()
txt += "\n" + (D2.lotmin.unstack() / 60).round(0).to_string()
txt += "\n\nGIVE-BACK (in sd) vs SPY move peak->close signed against the book (days with peak >= 0.25 sd)\n" + REG.round(3).to_string(index=False)
txt += "\n\nSPY 10:00 reversal base rate (|open->10:00| >= 0.4%): bench " + str({p: {k: round(v, 3) if isinstance(v, float) else v for k, v in s.items()} for p, s in bench_rev.items()})
txt += "\nlive window 10-23..11-27: " + str({k: round(v, 3) if isinstance(v, float) else v for k, v in live_rev.items()})
open(f"{OUT}/bench_anatomy_out.txt", "w").write(txt + "\n\nEducational only - not financial advice.\n"); print(txt)
