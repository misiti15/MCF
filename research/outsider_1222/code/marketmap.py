"""Market map (descriptive, no costs): which symbols/sectors are 'hot' or 'cold' by time of day, trend vs mean-revert,
day of week, and whether those patterns from the FIT period held in the CHECK period.
Outputs results/map_*.csv. Numbers are gross (no costs) means of returns; they describe, they are not setups."""
import os, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
import engine as E, panel
OUT = os.path.join(os.path.dirname(__file__), "..", "results")

def tstat(x):
    x = x[np.isfinite(x)]
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 else np.nan

def main():
    P = E.Panel()
    fit = (P.dates >= panel.FIT[0]) & (P.dates <= panel.FIT[1]); chk = (P.dates >= panel.CHECK[0]) & (P.dates <= panel.CHECK[1])
    slots = [(0, 30)] + [(a, a + 30) for a in range(30, 390, 30)]
    lab = ["09:30", "10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30", "14:00", "14:30", "15:00", "15:30"]
    rows = []
    for i, s in enumerate(P.syms):
        tr = P.traded[i]
        on = P.gap[i]
        for k, (a, b) in enumerate(slots):
            start = P.dopen[i] if a == 0 else P.c[i, :, a - 1]
            r = (P.c[i, :, b - 1] / start - 1) * 1e4
            for per, msk in [("fit", fit), ("check", chk)]:
                x = r[msk & tr]
                rows.append(dict(sym=s, etf=s in E.ETFS, slot=lab[k], period=per, mean_bp=np.nanmean(x), t=tstat(x), n=np.isfinite(x).sum()))
        for per, msk in [("fit", fit), ("check", chk)]:
            x = on[msk & tr] * 1e4
            rows.append(dict(sym=s, etf=s in E.ETFS, slot="overnight", period=per, mean_bp=np.nanmean(x), t=tstat(x), n=np.isfinite(x).sum()))
    tod = pd.DataFrame(rows); tod.to_csv(f"{OUT}/map_time_of_day.csv", index=False, float_format="%.3f")

    # trend vs mean reversion: variance ratio of 30-min vs 5-min returns within the day; first-hour -> rest-of-day correlation
    vr = []
    for i, s in enumerate(P.syms):
        c5 = P.c[i][:, 4::5]; r5 = np.diff(np.log(np.c_[P.dopen[i], c5]), axis=1)
        c30 = P.c[i][:, 29::30]; r30 = np.diff(np.log(np.c_[P.dopen[i], c30]), axis=1)
        fh = P.c[i, :, 59] / P.dopen[i] - 1; rest = P.c[i, :, 389] / P.c[i, :, 59] - 1
        for per, msk in [("fit", fit), ("check", chk)]:
            m = msk & P.traded[i]
            v5 = np.nanvar(r5[m]); v30 = np.nanvar(r30[m])
            ok = m & np.isfinite(fh) & np.isfinite(rest)
            cc = np.corrcoef(fh[ok], rest[ok])[0, 1] if ok.sum() > 30 else np.nan
            # daily open->close drift and up-day share
            oc = (P.dclose[i] / P.dopen[i] - 1)[m] * 1e4
            vr.append(dict(sym=s, etf=s in E.ETFS, period=per, var_ratio_30_5=v30 / (6 * v5), firsthour_rest_corr=cc,
                           open_close_mean_bp=np.nanmean(oc), open_close_t=tstat(oc), up_day_share=np.nanmean(oc > 0),
                           gap_mean_bp=np.nanmean(P.gap[i][m] * 1e4), n=int(m.sum())))
    vrd = pd.DataFrame(vr); vrd.to_csv(f"{OUT}/map_trend_vs_revert.csv", index=False, float_format="%.4f")

    # day of week, open->close, by symbol
    dw = []
    for i, s in enumerate(P.syms):
        oc = (P.dclose[i] / P.dopen[i] - 1) * 1e4
        for per, msk in [("fit", fit), ("check", chk)]:
            for wd, nm in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri"]):
                m = msk & P.traded[i] & (P.dates.weekday == wd)
                dw.append(dict(sym=s, etf=s in E.ETFS, period=per, weekday=nm, mean_bp=np.nanmean(oc[m]), t=tstat(oc[m]), n=int(m.sum())))
    pd.DataFrame(dw).to_csv(f"{OUT}/map_day_of_week.csv", index=False, float_format="%.3f")

    # persistence: correlation of fit vs check slot means across (sym, slot)
    pv = tod.pivot_table(index=["sym", "slot"], columns="period", values="mean_bp")
    print("time-of-day slot means: corr(fit, check) =", round(pv.corr().iloc[0, 1], 3), "n =", len(pv))
    pv2 = vrd.pivot_table(index="sym", columns="period", values="var_ratio_30_5")
    print("variance ratio: corr(fit, check) =", round(pv2.corr().iloc[0, 1], 3))
    pv3 = vrd.pivot_table(index="sym", columns="period", values="open_close_mean_bp")
    print("open->close drift: corr(fit, check) =", round(pv3.corr().iloc[0, 1], 3))
    pv4 = vrd.pivot_table(index="sym", columns="period", values="firsthour_rest_corr")
    print("first-hour->rest corr: corr(fit, check) =", round(pv4.corr().iloc[0, 1], 3))
    # aggregate time-of-day (equal-weight all symbols) by slot
    agg = tod.groupby(["slot", "period"]).mean_bp.mean().unstack()
    print(agg.round(2))
    print(vrd.groupby("period")[["var_ratio_30_5", "firsthour_rest_corr"]].median())

if __name__ == "__main__":
    main()
