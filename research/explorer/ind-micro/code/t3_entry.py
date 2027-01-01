"""I12 / T3 Live, step 2 (BLIND): the bar micro-structure readings at entry for every closed Live trade (run kind "paper"), Graveyard included as its own account.
This script never reads R, P/L, exit or price columns of the journals: the SQL selects ids, setup, side, date, symbol and signal time only.
usage: MCF_ROOT=/home/user/mcf-code python t3_entry.py JOURNALS BARS1 LIVEBARS SCRATCH [PACK]       env END=YYYY-MM-DD (default 2026-12-31)
Reading (PREREG "T3"): the traded stock's own Hunch 3-min bars (mcf.hunch.data.bars3 with the exchange close, built from its 1-min SIP bars: BARS1 for Hunch's 200 names,
LIVEBARS = fetch_live.py for the rest), `mslib.ms_feats` on that session's bars (the pack's own function) + clv0 (v2's close location of the last bar, the same formula),
taken at the LAST 3-MIN BAR THAT CLOSED AT OR BEFORE THE SIGNAL TIME: bar b covers 09:30 + 3b .. + 3b + 3 min, so b = floor(seconds since 09:30 / 180) - 1.
Point in time: ms_feats at bar b uses bars 0 .. b of the same session only. bars3 back-fills the bars before a name's first trade of the session with that first close, so a
reading is kept only when the name had traded by bar b (first traded bar <= b); otherwise it is "no bar yet" (dropped, counted), like b < 0.
ms_pin is not a T3 reading, so no ATR is needed (passed as missing). Readings are stored UNSIGNED; t3_live.py multiplies by the side.
PACK given: input-against-input check for trades on Hunch's 200 names whose bar is in the pack (b 6..126): the reading here against the pack's own cell (float16 tolerance).
writes SCRATCH/t3_entry.parquet and SCRATCH/t3_entry_coverage.csv.      Educational only - not financial advice."""
import glob, os, sqlite3, sys, json
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/mcf-code"))
from mslib import ms_feats  # noqa: E402
READ = ["clv0", "ms_streak", "ms_pos3", "ms_body3", "ms_wick3", "ms_hhll"]; PRIM = READ[:2]      # x = side x reading; x1 = clv0, x2 = ms_streak primary (PREREG T3)
A = "2026-10-06"; NY = "America/New_York"
NAME = {"mcf-data": "Testing H", "mcf-data-testing": "Testing G", "mcf-data-testing2": "Testing A", "mcf-data-explore1": "Testing B", "mcf-data-livelab": "Testing C", "mcf-data-testingd": "Testing D", "mcf-data-testinge": "Testing E",
        "mcf-data-testingf": "Testing F", "mcf-data-gen": "Setup Generator", "mcf-data-graveyard": "Graveyard"}
SQL = "select t.id, t.symbol, t.strategy as setup, t.side, t.date, t.signal_time from trades t join runs r on r.id = t.run_id where r.kind = 'paper' and t.exit_time is not null"    # no R, no P/L, no prices


def readings(m1):
    """one symbol's 1-min bars (tz-aware ET index; open, high, low, close, volume) -> one row per (date, Hunch bar b): the 6 readings + first traded bar + flags"""
    from mcf.hunch import data as D
    from mcf.data.bars import close_min
    b3 = D.bars3(m1.sort_index(), close_for=close_min); b3["date"] = b3.date.astype(str); o, h, l, c = (b3[k].to_numpy(float) for k in "ohlc")
    F = ms_feats(b3.date, o, h, l, c, np.full(len(b3), np.nan)); rng = h - l
    with np.errstate(divide="ignore", invalid="ignore"): F["clv0"] = np.where(rng > 0, ((c - l) - (h - c)) / rng, 0.0)
    F["date"], F["b"], F["filled"], F["norange"] = b3.date.to_numpy(), b3.b.to_numpy(int), b3.filled.to_numpy(int), (rng <= 0).astype(int)
    F["b_first"] = pd.Series(np.where(F.filled == 0, F.b, 10 ** 6)).groupby(F.date.to_numpy()).transform("min").to_numpy()
    return F[["date", "b", "b_first", "filled", "norange"] + READ]
def bar_at(sig_ns, date):
    """index of the last 3-min Hunch bar closed at or before the signal time (-1 if none yet)"""
    d0 = pd.Timestamp(date + " 09:30", tz=NY).tz_convert("UTC").tz_localize(None).to_datetime64(); s = (np.asarray(sig_ns, "datetime64[ns]") - d0) / np.timedelta64(1, "s"); return (np.floor(s / 180) - 1).astype(int), s


if __name__ == "__main__":
    J, B1, LB, SC = (Path(a) for a in sys.argv[1:5]); PK = Path(sys.argv[5]) if len(sys.argv) > 5 else None; SC.mkdir(parents=True, exist_ok=True); end = os.environ.get("END", "2026-12-31"); P = []
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard" / "*.db"))):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); q = pd.read_sql(SQL, c); c.close(); q.insert(0, "account", NAME[Path(f).stem]); P.append(q)
    t = pd.concat(P, ignore_index=True); t["date"] = t.date.str[:10]; n = len(t); out = int((~t.date.between(A, end)).sum()); t = t[t.date.between(A, end)].reset_index(drop=True); assert t.date.min() > "2025-02-28"
    t["side"] = t.side.map({"long": 1, "short": -1, "buy": 1, "sell": -1, 1: 1, -1: -1}).astype(int) if t.side.dtype == object else t.side.astype(int)
    t["sig"] = pd.to_datetime(t.signal_time, utc=True, format="mixed"); print(f"closed Live trades {n} | outside {A}..{end}: {out} | kept {len(t)} ({(t.account == 'Graveyard').sum()} Graveyard), sessions {t.date.nunique()}, no signal time {int(t.sig.isna().sum())}")
    t["b"] = -9; t["sec"] = np.nan
    for d, g in t.groupby("date"): b, s = bar_at(g.sig.dt.tz_convert("UTC").dt.tz_localize(None).to_numpy(dtype="datetime64[ns]"), d); t.loc[g.index, "b"] = b; t.loc[g.index, "sec"] = s
    have = {p.stem for p in B1.glob("*.parquet")}; t["in200"] = t.symbol.isin(have); lo, hi = pd.Timestamp(A, tz=NY), pd.Timestamp(end, tz=NY) + pd.Timedelta(days=1); F = []
    L = pd.concat([pd.read_parquet(f) for f in sorted(LB.glob("*.parquet"))], ignore_index=True).rename(columns=dict(o="open", h="high", l="low", c="close", v="volume")); L = {s: g.set_index("t").drop(columns="symbol") for s, g in L.groupby("symbol", sort=False)}
    for s, g in t.groupby("symbol"):
        days = set(g.date)
        if s in have: m1 = pd.read_parquet(B1 / f"{s}.parquet", filters=[("t", ">=", lo), ("t", "<", hi)]); m1 = m1[np.isin(m1.index.strftime("%Y-%m-%d"), list(days))]
        else: m1 = L.get(s)
        if m1 is None or not len(m1): continue
        f = readings(m1.astype(float)); f = f[f.date.isin(days)]; f.insert(0, "symbol", s); F.append(f)
    F = pd.concat(F, ignore_index=True); t = t.merge(F, on=["symbol", "date", "b"], how="left", validate="m:1")
    t["why_missing"] = np.where(t.b < 0, "signal before the first 3-min bar closed (09:33)", np.where(t.b_first.isna(), "no 1-min bars for the symbol-day (or bar past the session close)", np.where(t.b_first > t.b, "name had not traded yet by that bar", "")))
    for r in READ: t.loc[t.why_missing != "", r] = np.nan
    t = t.drop(columns="signal_time"); t.to_parquet(SC / "t3_entry.parquet", index=False); t["pool"] = np.where(t.account == "Graveyard", "Live Graveyard", "Live")
    c = t.groupby("pool").apply(lambda g: pd.Series(dict(trades=len(g), sessions=g.date.nunique(), symbols=g.symbol.nunique(), symbol_days=g.groupby(["symbol", "date"]).ngroups, trades_on_the_200_names=int(g.in200.sum()),
        dropped_signal_before_0933=int((g.b < 0).sum()), dropped_no_bars=int(g.why_missing.str.startswith("no 1-min").sum()), dropped_not_traded_yet=int(g.why_missing.str.startswith("name had").sum()),
        **{f"no_{r}": int(g[r].isna().sum()) for r in READ}, reading_bar_had_no_trade=int((g.filled == 1).sum()), reading_bar_had_no_range=int((g.norange == 1).sum()), clv0_exactly_plus_or_minus_1=int((g.clv0.abs() == 1).sum()),
        distinct_symbol_date_bar=g.groupby(["symbol", "date", "b"]).ngroups, long_share=float((g.side == 1).mean()))))
    c.T.to_csv(SC / "t3_entry_coverage.csv"); pd.set_option("display.width", 220); print(c.T.round(3).to_string()); print(t[READ].describe(percentiles=[.01, .25, .5, .75, .99]).round(4).T.to_string())
    print("ms_streak (unsigned) counts:", t.ms_streak.value_counts().sort_index().to_dict()); print("side x ms_streak counts:", (t.side * t.ms_streak).value_counts().sort_index().to_dict())
    print("seconds from the 5-min bar boundary to the signal:", (t.sec % 300).describe(percentiles=[.5, .9, .99]).round(0).to_dict()); print("seconds from the reading bar's close to the signal:", (t.sec - (t.b + 1) * 180).describe(percentiles=[.5, .9, .99]).round(0).to_dict()); print("reading bar b:", t.b.describe(percentiles=[.01, .5, .99]).round(0).to_dict())
    if PK is not None:                                                    # input against input: the pack's own cells for the same (session, bar, name)
        m = json.load(open(PK / "meta.json")); di = {d: i for i, d in enumerate(m["dates"])}; si = {s: i for i, s in enumerate(m["symbols"])}; g0 = m["g0"]
        u = t[t.in200 & t.date.isin(di) & t.b.between(g0, g0 + 120) & (t.why_missing == "")].drop_duplicates(["symbol", "date", "b"]); i = u.date.map(di).to_numpy(); j = (u.b - g0).to_numpy(); k = u.symbol.map(si).to_numpy()
        for r in READ:
            a = np.load(PK / f"{r}.npy", mmap_mode="r"); p = np.asarray(a[i, j, k], float); d = np.abs(p - u[r].to_numpy(float)); ok = np.isfinite(p) & np.isfinite(d)
            print(f"pack check {r}: cells {len(u)}, both present {int(ok.sum())}, max abs diff {np.nanmax(d[ok]):.5f}, cells differing by > 0.002: {int((d[ok] > 0.002).sum())}, missing here only {int((np.isfinite(p) & u[r].isna().to_numpy()).sum())}, missing in the pack only {int((~np.isfinite(p) & u[r].notna().to_numpy()).sum())}")
