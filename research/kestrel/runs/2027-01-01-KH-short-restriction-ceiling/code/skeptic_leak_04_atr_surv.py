"""Educational only - not financial advice

KH-16 SKEPTIC LEAK, step 4 (bar study, HOLDOUT Live session bars, 53 sessions; nothing re-tuned, post-hoc rows):
  a) A1 / A2 with the ATR taken from the session's own DAILY pack (mean true range of the prior 14 daily rows)
     instead of the minute-built ATR that spans the short packs 2026-12-02 / 12-15 -> 04_atr_rerank.csv
  b) survivorship inside the true-universe tier: names that are in no Live pack of the last 5 sessions
     (2026-12-17..12-23) = "gone by the end"; their share of liquid rows, trips, list rows, blocked size; A1 on
     the names still there (what a survivor-only tier would have shown) -> 04_survivor.csv
  c) A1 by the seam facts: D950 rows with a reference close that differs from the previous pack's own close.
Daily packs are downloaded (public release assets) and deleted after use.  No Alpaca.
"""
import glob
import os
import subprocess

import numpy as np
import pandas as pd

S = "/home/user/kh16-scratch"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_leak")
URL = "https://github.com/misiti15/mcf/releases/download/{tag}/{name}"


def stat(x, null=5.0):
    x = pd.Series(x).dropna()
    se = x.std(ddof=1) / np.sqrt(len(x))
    return {"mean": x.mean(), "day_t_vs_null": (x.mean() - null) / se, "sessions": len(x),
            "wo_best": x.sort_values().iloc[:-1].mean(), "wo_top2": x.sort_values().iloc[:-2].mean(),
            "ci_lo": x.mean() - 1.96 * se, "ci_hi": x.mean() + 1.96 * se}


def main():
    ses = pd.read_csv(S + "/panel/sessions.csv", keep_default_na=False)
    live = ses[(ses.tier == "live") & (ses.scored.astype(str) == "True")].session.tolist()
    nm = pd.read_parquet(S + "/panel/holdout_outcomes_names.parquet",
                         columns=["session", "symbol", "tier", "in_uliq", "ref_ok", "atr14", "pc", "pc_min", "rfrom",
                                  "t10", "state", "a950_mv_d", "a950_mdec_d", "a950_mext_d", "a950_decpx_d",
                                  "a950_extpx_d", "o_aft10", "dn950_rank"])
    nm = nm[(nm.tier == "live") & nm.in_uliq & nm.session.isin(live)].copy()
    # ---- a) daily ATR
    parts = []
    for day in live:
        name = f"1day-{day}.parquet"
        dest = f"{S}/skraw/{name}"
        had = os.path.exists(dest)
        if not had:
            r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "-o", dest,
                                URL.format(tag="bars-" + day[:7], name=name)], capture_output=True, text=True)
            assert r.returncode == 0, r.stderr[:200]
        d = pd.read_parquet(dest)
        d["symbol"] = d.symbol.astype(str)
        d["date"] = d.ts.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
        assert d.date.min() >= "2025-03-01"
        d = d[d.date < day].sort_values(["symbol", "date"])
        d["pcl"] = d.groupby("symbol").close.shift(1)
        d["tr"] = np.fmax(d.high - d.low, np.fmax((d.high - d.pcl).abs(), (d.low - d.pcl).abs()))
        t = d.groupby("symbol").tail(14).groupby("symbol").tr.agg(["mean", "count"])
        parts.append(pd.DataFrame({"session": day, "symbol": t.index, "atr_daily": t["mean"].where(t["count"] == 14).to_numpy()}))
        if not had:
            os.remove(dest)
    nm = nm.merge(pd.concat(parts), on=["session", "symbol"], how="left")
    nm["ratio"] = nm.atr_daily / nm.atr14

    def lists(df, atr):
        x = df[df.ref_ok & df[atr].notna() & df.a950_mv_d.notna()].copy()
        x["S"] = x.a950_mv_d / x[atr]
        x = x.sort_values(["session", "S", "symbol"], ascending=[True, False, True]).groupby("session").head(25)
        x["blocked"] = (x.rfrom >= 0) & (x.a950_mdec_d >= x.rfrom)
        trip_in = (~x.blocked) & (x.t10 >= x.a950_mdec_d) & (x.t10 < x.a950_mext_d) & (x.t10 >= 0)
        aft = np.maximum(0, np.minimum(x.a950_decpx_d, x.o_aft10) - x.a950_extpx_d) / x[atr]
        x["S_after"] = np.where(x.blocked, x.S, np.where(trip_in, aft.fillna(0), 0.0))
        g = x.groupby("session")
        return pd.DataFrame({"BLK": 100 * g.apply(lambda q: q.S[q.blocked].sum() / q.S.sum()),
                             "RSIZE": 100 * g.apply(lambda q: q.S_after.sum() / q.S.sum()), "rows": g.size()}), x

    rows = []
    a, la = lists(nm, "atr14")
    b, lb = lists(nm, "atr_daily")
    ov = la.merge(lb, on=["session", "symbol"]).groupby("session").size()
    for lab, t in (("panel ATR (minute-built; reproduces A1 / A2)", a), ("daily-pack ATR", b)):
        rows.append({"row": "A1 BLK", "atr": lab, **stat(t.BLK)})
        rows.append({"row": "A2 RSIZE", "atr": lab, **stat(t.RSIZE)})
    r = pd.DataFrame(rows)
    r["names_common_of_25_mean"] = ov.mean(); r["names_common_min"] = ov.min()
    r.to_csv(OUT + "/04_atr_rerank.csv", index=False, float_format="%.4f")
    print(r.to_string())
    q = nm.groupby("session").ratio.median()
    pd.DataFrame({"atr_daily_over_minute_median": q, "BLK_panelATR": a.BLK, "BLK_dailyATR": b.BLK,
                  "names_common": ov}).to_csv(OUT + "/04_atr_per_session.csv", float_format="%.4f")
    print("sessions with median ratio outside 0.98..1.02:", q[(q < .98) | (q > 1.02)].round(3).to_dict())

    # ---- b) survivors
    last5 = sorted(live)[-5:]
    alive = set()
    for d in last5:
        alive |= set(pd.read_parquet(f"{S}/r16/{d}.parquet", columns=["symbol"]).symbol.astype(str))
    nm["gone"] = ~nm.symbol.isin(alive)
    early = nm[nm.session < "2026-12-10"]
    out = []
    restr = early.rfrom >= 0
    out.append({"what": "liquid name-sessions before 2026-12-10", "all": len(early), "gone_by_end": int(early.gone.sum())})
    out.append({"what": "of them restricted at some minute that day", "all": int(restr.sum()), "gone_by_end": int((restr & early.gone).sum())})
    d9 = early[early.dn950_rank.between(1, 25)]
    out.append({"what": "D950 rows", "all": len(d9), "gone_by_end": int(d9.gone.sum())})
    bl = d9[(d9.rfrom >= 0) & (d9.a950_mdec_d >= d9.rfrom)]
    out.append({"what": "D950 rows blocked", "all": len(bl), "gone_by_end": int(bl.gone.sum())})
    s, _ = lists(nm[~nm.gone], "atr14")
    out.append({"what": "A1 on names still in the packs 12-17..12-23 (all 53 sessions)", "all": a.BLK.mean(), "gone_by_end": s.BLK.mean()})
    pd.DataFrame(out).to_csv(OUT + "/04_survivor.csv", index=False, float_format="%.4f")
    print(pd.DataFrame(out).to_string())
    # ---- c) reference against the old minute reference
    d9 = nm[nm.dn950_rank.between(1, 25) & nm.ref_ok]
    dif = (d9.pc / d9.pc_min - 1).abs()
    print("D950 Live rows", len(d9), "pc vs last minute bar of prior good session: >25bp", int((dif > .0025).sum()),
          ">1%", int((dif > .01).sum()), ">3%", int((dif > .03).sum()))


if __name__ == "__main__":
    main()
