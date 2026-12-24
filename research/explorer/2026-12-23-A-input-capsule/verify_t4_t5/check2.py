"""Follow-ups on check.py's lots: anchored split, net vs gross closed mismatches, own re-build of T5's offline stop estimate, breadth cut-offs. Educational only."""
import sys; sys.argv = [sys.argv[0], sys.argv[1]]
src = open(__file__.replace("check2.py", "check.py")).read().split("# discordance K2 vs K1")[0].replace('ARMS = ["K0", "K1", "K2", "LEAK", "LEAKSIP", "K3a", "K3b"]', 'ARMS = ["K0", "K1", "K2", "LEAKSIP"]').split('out["compare"]')[0]
exec(compile(src, "check", "exec")); o2 = {}
QR = {}
for d in DAYS:
    for f in (R / d / "quotes").glob("*.jsonl"):
        for l in open(f):
            q = json.loads(l)
            if q.get("bid") and q["ask"] >= q["bid"]: QR.setdefault((f.stem, pd.Timestamp(q["t"]).tz_convert("UTC").floor("s")), []).append((fam(q["strat"]), q["strat"], q["sym"], q["bid"], q["ask"]))
def polls(X, sg, n, tm):
    g = {k_: v.sort_values("t") for k_, v in sg.groupby([n, "D", "symbol"])}; r = []
    for x in X.itertuples():
        t = U([getattr(x, tm)])[0] + pd.Timedelta("1s"); q = g.get((x.setup, x.D, x.symbol)); q = q[(q.t <= t) & (t - q.t < pd.Timedelta("300s"))] if q is not None else []
        r.append(q.t.iloc[-1].floor("s") if len(q) else None)
    return r
for a in ("K1", "K2"):
    L, P = LOT[a]; s = SIG[a].copy(); s["t"] = pd.to_datetime(U(s.ts).values, utc=True); L, P = L.copy(), P.copy()
    L["p"], P["p"] = polls(L, G, "strategy", "signal_time"), polls(P, s, "setup", "sig")
    for X in (L, P): X["anc"] = [any(q[0] != fam(n) for q in QR.get((c, p), [])) for n, c, p in zip(X.setup, X.account, X.p)]
    o2[f"anchored_{a}"] = {str(v): [int((L.anc == v).sum()), round(100 * L[L.anc == v].m.mean(), 2), round(100 * (~P[P.anc == v].m).sum() / (L.anc == v).sum(), 2)] for v in (True, False)}
# gross / net closure
k_ = lambda X: set(zip(X.setup, X.D, X.symbol, X.e.dt.floor("s"))); a, b = LOT["K2"], LOT["LEAKSIP"]
miss = [k_(x[0][~x[0].m]) for x in (a, b)]; ex = [k_(x[1][~x[1].m]) for x in (a, b)]
o2["K2_mismatch"], o2["LEAKSIP_mismatch"] = len(miss[0]) + len(ex[0]), len(miss[1]) + len(ex[1])
o2["K2_mismatches_gone_in_LEAKSIP"] = len(miss[0] - miss[1]) + len(ex[0] - ex[1]); o2["new_in_LEAKSIP"] = len(miss[1] - miss[0]) + len(ex[1] - ex[0])
# stop estimate: closed + open R of the engine's lots, fills at the clock-second quote, checked at every live account signal second
for arm in ("LEAKSIP", "K2"):
    L, P = LOT[arm]; s = SIG[arm]; s = s[s.status == "submitted"].copy(); s["t"] = pd.to_datetime(U(s.ts).values, utc=True).floor("s"); sub = {k: sorted(g.t) for k, g in s.groupby(["setup", "D", "symbol"])}
    gone = []
    for d in DAYS:
        B = pd.read_parquet(R / d / "bars/1min.parquet", columns=["symbol", "ts", "close"]); B["ts"] = pd.to_datetime(B.ts, utc=True) + pd.Timedelta("1min"); need = set(P[P.D == d].symbol); B = {k: (g.ts.values, g.close.values) for k, g in B[B.symbol.isin(need)].groupby("symbol", observed=True)}
        for (n, c), g in P[(P.D == d) & (P.kind == "lot")].groupby(["setup", "account"]):
            cf = json.loads((R / d / f"config/merged/{c}.json").read_text()); z = json.loads((R / d / f"setups/{c}.json").read_text())["strategies"][n]; lim = z.get("max_setup_daily_loss_r", cf["account"].get("max_setup_daily_loss_r"))
            if not lim: continue
            opn = cf["risk"].get("latch_counts_open") and c in cf["risk"].get("latch_counts_open_accounts", [c])
            q_eng = {(x[0], pd.Timestamp(x[2]).tz_convert("UTC").floor("s")): x[4:6] for x in json.load(open(S / f"eng/runs/test_{arm}/{c}/{d}/{n}.quotes.json")) if x[4]}; lots = []
            for i, x in g.iterrows():
                en = U([x.sig])[0]; p = max([t for t in sub.get((n, d, x.symbol), []) if t <= en], default=None); q = None
                if arm == "LEAKSIP": q = next((y[3:5] for y in QR.get((c, p), []) if y[1] == n and y[2] == x.symbol), None)
                q = q or q_eng.get((x.symbol, p)); f = x.entry if q is None else q[x.side == 1]; lots.append((i, en, x.xt, x.side, f, x.stop, x.r + .036 - x.side * (f - x.entry) / abs(x.entry - x.stop), x.symbol))
            for t in sorted(set(G[(G.account == c) & (G.D == d)].t.dt.floor("s"))):
                tot = 0.
                for i, en, xt, sd, f, sp, r, y in lots:
                    if en >= t: continue
                    if xt <= t: tot += r; continue
                    if not opn: continue
                    j = np.searchsorted(B[y][0], t.to_datetime64() if B[y][0].dtype.kind == "M" else t, side="right") - 1
                    if j >= 0: tot += (sd * (B[y][1][j] - f) - max(.01, 1e-4 * B[y][1][j])) / max(1e-9, abs(f - sp))
                if tot <= -lim: gone += [i for i, en, *_ in lots if en >= t - pd.Timedelta("1s")]; break
    X = P.loc[gone]; m, e = int(P.m.sum()) - int(X.m.sum()), int((~P.m).sum()) - int((~X.m).sum())
    o2[f"stop_estimate_{arm}"] = dict(extra_removed=int((~X.m).sum()), matched_lost=int(X.m.sum()), match=round(100 * m / len(L), 2), extra=round(100 * e / len(L), 2), matched_lost_by=X[X.m].groupby(["setup", "D"]).size().astype(int).reset_index().values.tolist())
import glob
for d, t in (("2026-12-15", "13:00"), ("2026-12-02", "14:45"), ("2026-12-23", "11:35")):
    b = pd.read_parquet(glob.glob(str(S / f"eng/cache/cap/{d}_*/breadth_{d}.parquet"))[0]); o2[f"breadth_{d}"] = b.loc[[i for i in b.index if t[:3] in str(i)] or b.index[:0]].round(4).astype(str).reset_index().values.tolist()[:14] or [str(b.head(3))]
json.dump(o2, open(H / "results2.json", "w"), indent=1, default=str); print(json.dumps(o2, default=str, indent=0))
