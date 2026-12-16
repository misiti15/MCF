"""Per-parent live-trade evidence for DIAGNOSIS.md: component tables on ALL live trades and on the FIT half, 5 worst /
5 best live trades with MFE / MAE from 1-minute bars, symptoms -> parts. Writes WBT/diag/<parent>.json.
R = LR8 after-cost R of the live journals (identical signals once). Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import evalx as E
SP = E.SP
split = json.load(open(SP / "split.json"))
tx = pd.read_pickle(SP / "tx.pkl")  # journals run_id 1, all accounts, LR8 R, 10-09..12-03 (rebuilt 1204)
out = SP / "diag"; out.mkdir(exist_ok=True)
ctx = pd.concat([pd.read_parquet(p) for p in sorted((E.B.DATA / "context").glob("month=2026-1*.parquet"))] +
                [pd.read_parquet(p) for p in sorted(SP.glob("ctx_new_month=*.parquet"))], ignore_index=True)
ctx["date"] = ctx["date"].astype(str)
spy_close = ctx[ctx.tod == 1500].groupby("date").spy_fo.first()


def grp(x, key):
    g = x.groupby(key).r.agg(["size", "mean", "sum"]).round(3)
    return {str(k): [int(v["size"]), float(v["mean"]), float(v["sum"])] for k, v in g.iterrows()}


def mfe(r):
    try:
        b = E.bars_for(r.symbol, r.date, r.date)
    except Exception:
        return None, None
    if b is None or not len(b):
        return None, None
    a = pd.Timestamp(r.entry_time, tz="UTC").tz_convert(E.B.TZ); z = pd.to_datetime(r.exit_time, utc=True).tz_convert(E.B.TZ)
    w = b[(b.index >= a.floor("min")) & (b.index <= z)]
    if not len(w):
        return None, None
    R = abs(r.entry - r.stop)
    if R <= 0:
        return None, None
    if r.side == 1:
        return round((w.high.max() - r.entry) / R, 2), round((w.low.min() - r.entry) / R, 2)
    return round((r.entry - w.low.min()) / R, 2), round((r.entry - w.high.max()) / R, 2)


for p in sys.argv[1:] or list(split):
    sp = split[p]
    x = tx[(tx.strategy == p)].copy()
    et = pd.to_datetime(x.entry_time, utc=True).dt.tz_convert(E.B.TZ)
    x["et"] = et.dt.strftime("%H:%M"); x["hour"] = et.dt.hour
    xt = pd.to_datetime(x.exit_time, utc=True, format="ISO8601").dt.tz_convert(E.B.TZ)
    x["xt"] = xt.dt.strftime("%H:%M"); x["hold"] = ((xt - et).dt.total_seconds() / 60).round(0)
    x["half"] = np.where(x.date <= sp["fit_last"], "fit", "check")
    x["spyday"] = x.date.map(spy_close).map(lambda v: "na" if v != v else ("up" if v >= 0.3 else ("down" if v <= -0.3 else "flat")))
    x["dow"] = pd.to_datetime(x.date).dt.day_name().str[:3]
    x = x.sort_values(["date", "entry_time"])
    x["nth"] = x.groupby(["symbol", "date"]).cumcount().clip(upper=2).map({0: "1st", 1: "2nd", 2: "3rd+"})
    d = {"n": len(x)}
    for nm, y in (("all", x), ("fit", x[x.half == "fit"])):
        d[nm] = {"exit_reason": grp(y, "exit_reason"), "hour": grp(y, "hour"), "spy_day": grp(y, "spyday"),
                 "dow": grp(y, "dow"), "nth_entry_symday": grp(y, "nth"), "account": grp(y, "account")}
    rows = []
    for lab, y in (("worst", x.nsmallest(5, "r")), ("best", x.nlargest(5, "r"))):
        for r in y.itertuples():
            f, a = mfe(r)
            rows.append(dict(kind=lab, date=r.date, symbol=r.symbol, side="long" if r.side == 1 else "short", entry_et=r.et,
                             entry=round(r.entry, 2), stop=round(r.stop, 2), target=None if r.target != r.target else round(r.target, 2),
                             exit_et=r.xt, exit=round(r.exit, 2), reason=r.exit_reason, r=round(r.r, 2), mfe_r=f, mae_r=a,
                             hold_min=r.hold, half=r.half, account=r.account))
    d["trades"] = rows
    # losers' give-back on the fit half: share of losers that were +0.5R / +1R first (sample of up to 60 losers)
    lo = x[(x.half == "fit") & (x.r < 0)].nsmallest(60, "r")
    mf = [mfe(r)[0] for r in lo.itertuples()]
    mf = [m for m in mf if m is not None]
    d["fit_losers_mfe"] = dict(n=len(mf), ge05=int(sum(m >= 0.5 for m in mf)), ge1=int(sum(m >= 1.0 for m in mf)))
    json.dump(d, open(out / f"{p}.json", "w"), indent=1, default=str)
    print(p[:44], len(x), d["fit_losers_mfe"], flush=True)

# Comeback teardown (GY-REVIEW 1204): per-day table + what the best day shared vs the losing days.
if __name__ == "__main__" and len(sys.argv) > 1:
    for p in sys.argv[1:]:
        if not split[p].get("comeback"):
            continue
        x = tx[(tx.strategy == p)].copy()
        et = pd.to_datetime(x.entry_time, utc=True).dt.tz_convert(E.B.TZ)
        x["hour"] = et.dt.hour + et.dt.minute / 60
        day = x.groupby("date").agg(n=("r", "size"), R=("r", "sum"), avg=("r", "mean"), win=("r", lambda v: (v > 0).mean()),
                                    first_h=("hour", "min"), med_h=("hour", "median"), syms=("symbol", "nunique")).round(3)
        day["spy_close_fo"] = day.index.map(spy_close).astype(float).round(3)
        o = ctx[ctx.tod == 950].groupby("date")[["spy_fo", "qqq_fo", "breadth"]].first().round(3)
        day = day.join(o.add_suffix("_0950"), how="left")
        best = day.R.idxmax()
        los = day[day.R < 0]
        d = json.load(open(out / f"{p}.json"))
        d["days"] = day.reset_index().to_dict("records")
        d["best_day"] = best
        d["best_vs_losing"] = {c: [float(day.loc[best, c]) if day.loc[best, c] == day.loc[best, c] else None,
                                   float(los[c].mean()) if len(los) else None] for c in day.columns}
        json.dump(d, open(out / f"{p}.json", "w"), indent=1, default=str)
        print(p[:40], "best", best, round(float(day.loc[best, "R"]), 1), "losing days", len(los), "of", len(day))
