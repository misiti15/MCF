"""IDX1/2/3/5: find_trigger + the setup's own signals() on SPY / QQQ and the traded ETF, every session 11-05..12-24 (11-05..12-01 = positive
control), minute by minute as the runner calls it. Writes idx_days.csv (dip against threshold)."""
from t4_lib import *
from mcf.strategies.index_dip import find_trigger
IDX = {"IDX1-qqq100-0955-TQQQ-hold": "explore1", "IDX1-qqq100-0955-TQQQ-trail": "livelab", "IDX2-spy075-0945-3x-trail": "testing", "IDX3-spy075-0955-3x-trail": "testingf", "IDX5-spy050-0945-3x-trail": "testinge"}
J = pd.read_pickle(OUT / "coded_rows.pkl"); J = J[(J.run_id == 1) & J.strategy.str.startswith("IDX")]; rows = []
for d in [y for y in ALLD if y >= "2026-11-05"]:
    x = rd(pack(d)) if False else store.read_pack(pack(d), ["SPY", "QQQ", "TQQQ", "SPXL", "UPRO"]); x["ts"] = x.ts.dt.tz_convert(NY); m = mos(x.ts); x = x[(m >= 0) & (m < 390)]
    B = {s: g.drop(columns="symbol").set_index("ts") for s, g in x.groupby("symbol")}
    for name, acc0 in IDX.items():
        acc = acc0
        if d < "2026-12-02":       # where it was enabled that day
            acc = next((a for a in ("explore1", "livelab", "testing", "testingf", "testinge", "testingd", "testing2", "gen") if (S / f"live/{a}/setups/{d}.json").exists() and account_cfg(a, d)["strategies"].get(name, {}).get("enabled")), None)
        if acc is None: rows.append(dict(date=d, setup=name, account=None)); continue
        cfg = account_cfg(acc, d); p = cfg["strategies"][name]; st = build_strategies({**cfg, "strategies": {name: p}})[0]
        i = B[p["signal_symbol"]]; o = float(i.open.iloc[0]); hh = i.index.strftime("%H:%M")
        low = lambda t: (1 - i.low[(i.index + pd.Timedelta(minutes=1)).strftime("%H:%M") <= t].min() / o) * 100
        trig = find_trigger(i, p["dip_pct"], p["dip_by"], p["entry_from"], p["entry_until"], p["trigger"], p["recovery_frac"]); sig = []
        for cut in range(5, 40):
            t = pd.Timestamp(f"{d} 09:30", tz=NY) + pd.Timedelta(minutes=cut); pe = {s: b[b.index < t] for s, b in B.items()}
            for s in st.tradeable():
                c = DayContext(s, t.date(), pe[s], 1, 1, 1, 1, 1e9, peers=pe)
                sig += [(s, f"{t:%H:%M}") for g in st.signals(c) if g.bar_index == len(pe[s]) - 1]
        pol = [q for q in polls(acc, d) if "09:49" <= q["lm"] <= "10:04"] if d >= "2026-12-02" else []; unis = None; bl = None
        need = {p["signal_symbol"], *st.tradeable()}
        if d >= "2026-12-02":
            unis = need <= set(pd.read_csv(S / f"uni/{acc}_{d}.csv.gz", keep_default_na=False, usecols=["symbol"]).symbol); bl = sorted(need & set(json.load(open(S / f"live/{acc}/earnings/{d}.json"))["symbols"]))
        lv = J[(J.day == d) & (J.strategy == name)]
        rows.append(dict(date=d, setup=name, account=acc, index=p["signal_symbol"], dip_by=p["dip_by"], threshold_pct=p["dip_pct"], max_dip_pct=round(low(p["dip_by"]), 3), short_by_pct=round(p["dip_pct"] - low(p["dip_by"]), 3),
                         max_dip_by_1005=round(low("10:05"), 3), index_bars_0930_1005=int((hh <= "10:04").sum()), trigger=f"{trig['ts']:%H:%M}" if trig else "", signals=" ".join(f"{s}@{t}" for s, t in sig),
                         live_rows=" ".join(f"{a}@{b[11:16]}" for a, b in zip(lv.symbol, lv.ts)), in_universe=unis, blackout=" ".join(bl) if bl else "", pinned=need <= pinned_symbols(cfg), window_minutes_polled=len({q["lm"] for q in pol}), names_late_or_none=sum(any(s in L for L in [*q["late"].values(), q["none"]] for s in need) for q in pol)))
r = pd.DataFrame(rows); r.to_csv(Path(__file__).parent / "idx_days.csv", index=False)
a = r[r.date >= "2026-12-02"]; c = r[(r.date < "2026-12-02") & r.account.notna()]
print(a.drop_duplicates(["date", "index", "dip_by"])[["date", "index", "dip_by", "threshold_pct", "max_dip_pct", "short_by_pct", "max_dip_by_1005", "index_bars_0930_1005", "trigger"]].sort_values(["index", "dip_by", "date"]).to_string(index=False))
print("window: days", len(a), "triggers", (a.trigger != "").sum(), "signals", (a.signals != "").sum(), "universe", a.in_universe.all(), "pinned", a.pinned.all(), "blackout", (a.blackout != "").sum(), "late", a.names_late_or_none.sum()); print(a.groupby("setup").short_by_pct.agg(["min", "median"])); print(a.groupby(["date", "account"]).window_minutes_polled.first().unstack().to_string())
print("control: setup-days", len(c)); print(c[(c.trigger != "") | (c.live_rows != "")][["date", "setup", "account", "max_dip_pct", "trigger", "signals", "live_rows"]].to_string())
print(c.groupby("setup").date.agg(["min", "max", "size"]))
