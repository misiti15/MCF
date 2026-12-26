from vlib import *; from pop import d as POP; import mcf.strategies.lab_context as LC
mn = lambda s: int(s[:2]) * 60 + int(s[3:5]); K = ["date", "account", "setup", "symbol"]; o = {}
for a, d, s, D in [("explore1", "2026-12-02", "NWL", 605), ("explore1", "2026-12-04", "ATRC", 630), ("livelab", "2026-12-18", "STAG", 591)]:
    p = [mn(q["lm"]) for q in polls(a, d)]; x = minute(d); m = x[x.symbol == s].ts; m = (m.dt.hour * 60 + m.dt.minute).tolist(); print(a, d, s, "first poll lm", min(p), "polls lm near", [q for q in p if abs(q - D) < 4], "bars near", [q for q in m if abs(q - D) < 4])
SG = pd.read_csv("/home/user/rs/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz"); SG = SG[(SG.date >= "2026-12-02") & (SG.account != "graveyard")]
ts = pd.to_datetime(SG.ts); SG["m"] = ts.dt.hour * 60 + ts.dt.minute; T = pd.read_parquet(S / "hits.parquet"); X = T[T.emit & T.geom_ok]; lab = POP[POP.type == "lab"]
nf = lab.groupby("setup").nosig.agg(["min", "size"]); nf = nf[nf["min"]]; print("never-fired setups", len(nf), "setup-days", int(nf["size"].sum()))
rows = SG.groupby(K).m.apply(set).to_dict(); ns = SG[SG.reason.astype(str).str.contains("shortable|borrow", case=False) | (SG.bucket == "not_shortable")].groupby(K).m.min().to_dict(); lost = {"thin": [0, 0], "other_after_first": [0, 0]}; quiet = un = got = 0; ul = []
for d, g in X.groupby("date"):
    x = minute(d); x = x[x.symbol.isin(set(g.symbol))]; mi = (x.ts.dt.hour * 60 + x.ts.dt.minute).to_numpy(); ms = {s: mi[i] for s, i in x.groupby("symbol").indices.items()}; L = {a: np.array(sorted({mn(q["lm"]) for q in polls(a, d)})) for a in ACC}
    for r in g.itertuples():
        m = ms[r.symbol]; c = r.tod // 100 * 60 + r.tod % 100; k = min(np.searchsorted(m, c - 1), len(m) - 1); D = m[k]; n = m[k + 1] if k + 1 < len(m) else 9999; l = L[r.account]; ok = ((l >= D) & (l < n)).any(); key = (r.date, r.account, r.setup, r.symbol)
        if D >= l[0]: z = lost["thin" if D >= c else "other_after_first"]; z[1] += 1; z[0] += not ok
        if ok:
            if any(D < q <= D + 4 for q in rows.get(key, ())): got += 1
            elif ns.get(key, 9999) <= D: quiet += 1
            else: un += 1; ul.append((d, r.symbol, r.setup[:25]))
print("lost by kind", lost, "evaluated with row", got, "quiet repeats of a not-shortable name", quiet, "no row, unexplained", un, ul[:14])
n = "GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long-WB5"
for d in ("2026-12-08", "2026-12-11", "2026-12-16"):
    b = daybars(d); w = (uni("testingd", d) - earn("testingd", d)) | {"SPY", "QQQ"}; t = LC.context_table({s: b[s] for s in w if s in b}, ("breadth",)).breadth; h = t.index.hour * 60 + t.index.minute + 5; b0 = t[h == 590].iloc[0]; v = t[(h >= 840) & (h <= 870)]; print(d, "WB5 breadth 09:50", round(b0, 3), "14:00-14:30 min change", round((v - b0).min(), 3), "gate needs <= 0.20 and breadth > 0.5; open bars", int(((v > .5) & (v - b0 <= .2)).sum()))
