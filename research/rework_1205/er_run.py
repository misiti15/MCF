"""REWORK-1205 runner (PREREG.md). Earnings-event configs ER1..ER6 on the bench T3 / T2 windows.
Trade walk = the frozen FAMC function (research/guild/1110/evd1/famc_shadow.py::fade_trade, gross part);
costs = LIVE-L (round4 r4lib.livel_cost) + 1.2 bp borrow on shorts; -2R per-setup daily latch on LIVE-L R.
    python er_run.py WIN EARNINGS_YF OUTDIR [ids]     WIN = T3 | T2
Educational only - not financial advice."""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "research/guild/1110/evd1"))
sys.path.insert(0, str(ROOT / "research/pyramid_1124/round4_1204"))
import famc_shadow as F  # noqa: E402
import r4lib as L4  # noqa: E402

BC = Path(os.environ.get("BENCH", "/tmp/claude-0/s/804116598332/scratchpad/bench_cache"))
WIN = {"T3": ("t3", "2021-01-04", "2022-12-30"), "T2": ("t2", "2023-01-03", "2024-09-13")}
LOCK = ("2024-11-01", "2025-02-28")
CFG = {
    "ER1": dict(ev={"amc"}, side=-1, gmin=0.01, held=False, end=955),
    "ER2": dict(ev={"bmo"}, side=-1, gmin=0.01, held=False, end=955),
    "ER3": dict(ev={"amc"}, side=-1, gmin=0.03, held=False, end=955),
    "ER4": dict(ev={"amc"}, side=-1, gmin=0.01, held=True, end=955),
    "ER5": dict(ev={"amc", "bmo"}, side=+1, gmin=0.01, held=False, end=955),
    "ER6": dict(ev={"amc"}, side=-1, gmin=0.01, held=False, end=689),
}


def events(path, lo, hi, sessions):
    e = pd.read_parquet(path)
    e = e[e.session.isin(["amc", "bmo"])].copy()
    e["d"] = e.date.dt.strftime("%Y-%m-%d")
    ss = np.array(sessions)
    pos = np.searchsorted(ss, e.d.to_numpy(), side="left")
    # bmo: reaction = report date if it is a session, else the next session; amc: the next session after the report date
    react = []
    for d, p, s in zip(e.d, pos, e.session):
        if s == "amc":
            p = p + 1 if (p < len(ss) and ss[p] == d) else p
        react.append(str(ss[p]) if p < len(ss) else None)
    e["react"] = react
    e = e.dropna(subset=["react"])
    e = e[(e.react >= lo) & (e.react <= hi)].sort_values(["symbol", "react"])
    keep, last = [], {}
    for i, r in e.iterrows():
        t = pd.Timestamp(str(r.react))
        if r.symbol in last and (t - last[r.symbol]).days < 45:
            continue
        last[r.symbol] = t; keep.append(i)
    e = e.loc[keep]
    assert not ((e.react >= LOCK[0]) & (e.react <= LOCK[1])).any()
    return e[["symbol", "react", "session"]]


def main():
    w, ep, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    ids = sys.argv[4].split(",") if len(sys.argv) > 4 else list(CFG)
    sub, lo, hi = WIN[w]
    D = pd.read_parquet(BC / sub / "data/daily.parquet")
    D["date"] = D.date.astype(str); D = D.sort_values(["symbol", "date"])
    pc = D.groupby("symbol").close.shift(1)
    tr = np.maximum(D.high - D.low, np.maximum((D.high - pc).abs(), (D.low - pc).abs()))
    D["pc"] = pc
    D["atr"] = tr.groupby(D.symbol).transform(lambda s: s.shift(1).rolling(14, min_periods=10).mean())
    D["adv"] = D.groupby("symbol").dollar_volume.transform(lambda s: s.shift(1).rolling(20, min_periods=15).mean())
    D = D.set_index(["symbol", "date"])
    sessions = sorted(D.xs("SPY", level="symbol").index) if "SPY" in D.index.get_level_values(0) else sorted(set(D.index.get_level_values(1)))
    E = events(ep, lo, hi, sessions)
    have = {p.stem for p in (BC / sub / "cache/1Min").glob("*.parquet")}
    E = E[E.symbol.isin(have)]
    rows = []
    for sym, g in E.groupby("symbol"):
        m = pd.read_parquet(BC / sub / "cache/1Min" / f"{sym}.parquet")
        m = m[(m.index >= pd.Timestamp(lo, tz="America/New_York")) & (m.index < pd.Timestamp(hi, tz="America/New_York") + pd.Timedelta(days=1))]
        dstr = m.index.strftime("%Y-%m-%d"); mm = m.index.hour * 60 + m.index.minute
        for _, ev in g.iterrows():
            d = ev.react
            if (sym, d) not in D.index:
                continue
            dr = D.loc[(sym, d)]
            if not (dr.adv >= 60e6 and np.isfinite(dr.atr) and dr.atr > 0 and np.isfinite(dr.pc)):
                continue
            sel = dstr == d
            day = m[sel]; dm = mm[sel]
            o = day[dm == 570]
            c950 = day[dm == 589]
            if not len(o) or not len(c950):
                continue
            gap = float(o.open.iloc[0]) / float(dr.pc) - 1
            f950 = float(c950.close.iloc[0]) / float(dr.pc) - 1
            for cid in ids:
                c = CFG[cid]
                if ev.session not in c["ev"] or abs(gap) < c["gmin"]:
                    continue
                if c["held"] and not (np.sign(f950) == np.sign(gap) and abs(f950) >= 0.5 * abs(gap)):
                    continue
                x = day[(dm >= 591) & (dm <= c["end"])][["open", "high", "low", "close"]]
                x.columns = list("ohlc")
                if not len(x) or float(x.iloc[0].o) < 5:
                    continue
                side = c["side"] * int(np.sign(gap))
                r = F.fade_trade(x, side, float(dr.atr))
                if r is None:
                    continue
                net_prod, gross, kind, xi = r
                e = float(x.iloc[0].o)
                wbps = float(dr.atr) / e * 1e4
                kk = "stop" if kind == "stop" else "market"
                livel = gross - float(L4.livel_cost([e], [wbps], [kk])[0]) - (1.2e-4 * e / float(dr.atr) if side < 0 else 0.0)
                rows.append(dict(cfg=cid, symbol=sym, date=d, session=ev.session, gap=gap, side=side, entry=e,
                                 gross=gross, prod=net_prod, livel=livel, kind=kind))
    T = pd.DataFrame(rows)
    assert not len(T) or not ((T.date >= LOCK[0]) & (T.date <= LOCK[1])).any()
    # -2R per-setup latch: every entry is at 09:51 (one per symbol), so no trade closes before the others open
    # -> the closed-R latch never blocks an entry in this family (PREREG engine note); not applied.
    T.to_parquet(out / f"er_{w}.parquet")
    print(w, len(T), T.groupby("cfg").size().to_dict() if len(T) else {})


if __name__ == "__main__":
    main()
