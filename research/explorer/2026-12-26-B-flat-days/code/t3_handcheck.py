"""B14 Part 3 hand check: 12 random trades (2 per event and period, seed 2026) rebuilt from the raw 5-minute parquet bars with plain pandas / python loops, sharing no code with panel.py, lib.py or sim.py: quiet label, ATR20, eligibility, beta, trigger values, first-slot rule, entry, stop, path, exit, cost.
Only the trade list, the peer list and the split factor table are taken as given. B14_DATA=... python t3_handcheck.py . Educational only - not financial advice."""
import os, pickle
from pathlib import Path
import numpy as np, pandas as pd
D = Path(os.environ["B14_DATA"]); RES = Path(__file__).resolve().parents[1] / "results"; NO = {"2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24", "2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"}
HALF = NO - {"2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"}; EV = {"A": (.5, True), "B": (.5, False), "C": (.5, True)}; C_ = {}; FAC = pd.read_parquet(D / "factor.parquet"); SL = ["10:30", "11:00", "11:30", "12:00", "12:30", "13:00", "13:30", "14:00", "14:30"]
def bars(s, rg):
    """{day: DataFrame indexed by HH:MM}"""
    if (s, rg) not in C_:
        d = pd.read_parquet(D / f"5Min_{rg}" / f"{s.replace('/', '_')}.parquet").drop_duplicates("ts"); t = d.ts.dt.tz_convert("America/New_York"); d["day"], d["hm"] = t.dt.strftime("%Y-%m-%d"), t.dt.strftime("%H:%M"); d = d[(d.hm >= "09:30") & (d.hm < "16:00")]; assert not d.day.between("2024-11-01", "2025-02-28").any()
        d = d[~(d.day.isin(HALF) & (d.hm >= "13:00"))]; C_[s, rg] = {k: g.set_index("hm") for k, g in d.groupby("day")}
    return C_[s, rg]
def add(hm, m): x = int(hm[:2]) * 60 + int(hm[3:]) + m; return f"{x // 60:02d}:{x % 60:02d}"
def px(g, hm): q = g[g.index < hm]; return q.close.iloc[-1]                                    # last price known at hm
def usable(s, rg, day, n): return [x for x in sorted(bars("SPY", rg)) if x < day and x not in NO][-n:]
GRID = [add("09:30", 5 * k) for k in range(1, 79)]
def r5(g): p = g.close.reindex([add(x, -5) for x in GRID]).ffill().to_numpy(); return p / np.r_[g.open.iloc[0], p[:-1]] - 1
def okday(b, x, cal):
    if x not in b or "09:30" not in b[x].index: return False
    q = [y for y in cal if y < x and y in b]; return bool(q) and abs(b[x].open.iloc[0] / b[q[-1]].close.iloc[-1] - 1) <= .4
def beta(s, rg, day):
    b, m, cal = bars(s, rg), bars("SPY", rg), sorted(bars("SPY", rg)); xy = xx = 0; n = 0
    for x in usable(s, rg, day, 60):
        if okday(b, x, cal): a, k = r5(b[x]), r5(m[x]); xy += a @ k; xx += k @ k; n += 1
    return min(max(xy / xx, .2), 2.5), n
def win(g, c, k):                                                                             # raw return of the window ending at c: own (09:50 open) or last 60 minutes
    return px(g, c) / g.open["09:50"] - 1 if k == "own" else px(g, c) / (px(g, add(c, -60)) if add(c, -60) > "09:30" else g.open.iloc[0]) - 1
def zval(f, m, bt, days, day):                                                                # f(day) -> return or nan
    a = np.array([f(x) - bt * m(x) for x in days]); a = a[np.isfinite(a)]; return (f(day) - bt * m(day)) / np.sqrt((a ** 2).mean()), len(a)
def spy(rg, x, c): g = bars("SPY", rg)[x]; q = g[(g.index >= "09:50") & (g.index < c)]; o = g.open["09:50"]; return abs(q.close.iloc[-1] / o - 1), (q.high.max() - q.low.min()) / o
def check(r):
    b, cal, day, c, rg = bars(r.symbol, r.rg), sorted(bars("SPY", r.rg)), r.date, r.slot, r.rg; g = b[day]; m = bars("SPY", rg); L60 = usable(r.symbol, rg, day, 60); L20 = L60[-20:]; o = dict(event=r.ev, symbol=r.symbol, date=day, side=r.side, slot=c)
    mv, rn = spy(rg, day, c); h = np.array([spy(rg, x, c) for x in L60]); o |= dict(spy_move=mv, spy_move_med=np.median(h[:, 0]), spy_range=rn, spy_range_med=np.median(h[:, 1])); o["quiet_ok"] = mv <= o["spy_move_med"] and rn <= o["spy_range_med"]
    pcl = lambda x: b[[y for y in cal if y < x and y in b][-1]].close.iloc[-1]; tr = [max(b[x].high.max(), pcl(x)) - min(b[x].low.min(), pcl(x)) for x in L20]; atr = np.mean(tr); pc = pcl(day); prev = [y for y in cal if y < day][-1]; f0 = FAC[(FAC.symbol == r.symbol) & (FAC.date == prev)].f.iloc[0]
    adv = np.mean([(b[x].close * b[x].volume).sum() for x in L20]); o["elig_ok"] = pc * f0 >= 5 and adv >= 50e6 and .015 <= atr / pc <= .12 and abs(g.open.iloc[0] / pc - 1) <= .4 and {"09:30", "09:50"} <= set(g.index)
    bt, nb = beta(r.symbol, rg, day); mo = lambda k, cc: (lambda x: win(m[x], cc, k))
    ff = lambda bb, k, cc: (lambda x: win(bb[x], cc, k) if okday(bb, x, cal) and "09:50" in bb[x].index else np.nan)
    if r.ev == "B":
        P = pickle.load(open(D / f"peers_{rg}.pkl", "rb")); S = pickle.load(open(D / f"meta_{rg}.pkl", "rb"))["sym"]; key = max(x for x in P if x <= day); ok, pr, _ = P[key]; pe = [S[j] for j in pr[list(ok).index(r.i)]]; PB = [bars(p, rg) for p in pe]; bp = np.mean([beta(p, rg, day)[0] for p in pe])
    def trig(cc):
        """the event's condition at slot cc"""
        if r.ev == "A":
            q = g[(g.index >= "09:50") & (g.index < cc)]; H, L = q.high.max(), q.low.min(); v = lambda x: b[x][b[x].index < cc].volume.sum(); rv = v(day) / np.mean([v(x) for x in L20]); R, p = (H - L) / atr, (px(g, cc) - L) / (H - L); return R >= .5 and rv < 1.5 and (p <= .1 if r.side > 0 else p >= .9), f"range {R:.3f} ATR, place {p:.3f}, RVOL {rv:.3f}"
        if r.ev == "C":
            v = lambda x: b[x][b[x].index < cc].volume.sum(); rv = v(day) / np.mean([v(x) for x in L20]); z, _ = zval(ff(b, "own", cc), mo("own", cc), bt, L60, day); return rv >= 2 and r.side * z >= 2.5, f"z {z:.3f}, RVOL {rv:.3f}"
        z, _ = zval(ff(b, "60", cc), mo("60", cc), bt, L60, day)
        def comp(x): a = [ff(q, "60", cc)(x) for q in PB]; a = [y for y in a if np.isfinite(y)]; return np.mean(a) if len(a) >= 7 else np.nan
        zp, _ = zval(comp, mo("60", cc), bp, L60, day); return abs(z) <= .5 and r.side * zp >= 1.5, f"own z {z:.3f}, peer z {zp:.3f}"
    t = [trig(x) for x in SL[:SL.index(c) + 1]]; o |= dict(trigger=t[-1][1], trigger_ok=bool(t[-1][0]), first_slot_ok=not any(x[0] for x in t[:-1]), beta=bt)
    # the trade
    f, tg = EV[r.ev]; e0 = add(c, 5); E = g.open[e0]; R = f * atr; stop, tgt = E - r.side * R, E + r.side * R; end = "15:50" if tg else add(e0, 55); kind = "time"; hit = x = None
    for hm, z in g[(g.index >= e0) & (g.index <= end)].iterrows():
        x, hit = z.close, hm
        if (z.low <= stop) if r.side > 0 else (z.high >= stop): kind = "stop"; x = min(stop, z.open) if r.side > 0 else max(stop, z.open); break
        if tg and ((z.high >= tgt) if r.side > 0 else (z.low <= tgt)): kind, x = "target", tgt; break
    cent = .01 / f0; cost = cent + E * 1e-4 + E * 1.4e-4 + (0 if kind == "target" else cent + x * 1e-4) + (2 * cent + E * 3e-4 if kind == "stop" else 0)
    if abs(g.open.iloc[0] / pc - 1) >= .2: cost = 3 * (cost - E * (1.4e-4 + 3e-4 * (kind == "stop"))) + E * (1.4e-4 + 3e-4 * (kind == "stop"))
    G = r.side * (x - E) / R; o |= dict(entry_bar=e0, entry=E, atr=atr, raw_factor=f0, stop=stop, target=tgt if tg else np.nan, exit_bar=hit, exit=x, kind=kind, gross_R=G, cost_R=cost / R, net_R=G - cost / R, code_gross=r.g, code_cost=r.c, code_net=r.r, code_atr=r.atr, code_beta=r.beta)
    o["match"] = abs(G - r.g) < 1e-3 and abs(cost / R - r.c) < 1e-3 and kind == {0: "time", 1: "target", 2: "stop"}[r.kind] and all(bool(o[k]) for k in ("quiet_ok", "elig_ok", "trigger_ok", "first_slot_ok")); return o
if __name__ == "__main__":
    e = pd.read_pickle(D.parent / "t3_check_trades.pkl"); d = e.groupby(["ev", "per"]).sample(2, random_state=2026); o = pd.DataFrame([check(r) for r in d.itertuples()]); o.round(5).to_csv(RES / "t3_handcheck.csv", index=False); print(o.round(4).T.to_string()); print("matched", o.match.sum(), "of", len(o))
