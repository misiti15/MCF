# Independent re-computation of track T5 (own code). Live poll logs and journals. Educational only - not financial advice.
import gzip, json, sqlite3, collections, bisect
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
S = Path("/tmp/claude-0/-home-user-MCF/ef11b339-2159-527b-8efb-f9a55db8e490/scratchpad"); T = S/"data/tree"
HERE = Path(__file__).parent; NY = ZoneInfo("America/New_York")
ACC = dict(H="primary", G="testing", A="testing2", B="explore1", C="livelab", D="testingd", E="testinge", F="testingf")
def sec(h): a, b, c = h.split(":"); return int(a)*3600 + int(b)*60 + int(c)
def hm(x): return f"{x//3600:02d}:{x%3600//60:02d}"
seats, P, orders = {}, [], []
for L, k in ACC.items():
    for f in (T/k/"setups").glob("2026-12-*.json"):
        if f.stem >= "2026-12-07":
            seats[L, f.stem] = sum(1 for v in json.loads(f.read_text())["strategies"].values() if v and v.get("enabled") is True)
    for dd in (T/k/"polls").glob("2026-12-*"):
        if dd.name < "2026-12-07": continue
        byt = {}
        for f in sorted(dd.glob("*.gz")):
            for ln in gzip.open(f, "rt"):
                j = json.loads(ln); byt.setdefault(j["t"], j)
        ts = sorted(byt)
        for i, t in enumerate(ts):
            j = byt[t]; s = sec(t); n = byt[ts[i+1]] if i+1 < len(ts) else None
            P.append(dict(a=L, d=dd.name, t=s, sec0=s % 60, dec=int(j["lm"][-2:]) % 5 == 4, lm=j["lm"], ms=j["ms"],
                          D=np.nan if n is None else sec(n["t"]) - s//60*60 - 63, nx=np.nan if n is None else sec(n["t"]),
                          hand=n is not None and n["lms"] == 0, first=j["lms"] == 0))
    c = sqlite3.connect(f"file:{T/k/'journal.db'}?mode=ro", uri=True)
    seen = set()
    for oid, ts_, ca, side, ref, stop in c.execute("""select s.broker_order_id, s.ts, o.created_at, s.side, s.ref_price, s.stop from signals s
         join orders o on o.broker_order_id=s.broker_order_id and o.run_id=1 where s.run_id=1 and s.status='submitted' and s.day>='2026-12-07' and s.broker_order_id<>''"""):
        if oid in seen: continue
        seen.add(oid)
        orders.append((L, oid, datetime.fromisoformat(ts_).astimezone(NY), datetime.fromisoformat(ca).astimezone(NY), side, ref, stop))
P = pd.DataFrame(P).sort_values(["a", "d", "t"]); P["N"] = [seats[x] for x in zip(P.a, P.d)]
end = P.d.map(lambda d: sec("12:50:00") if d == "2026-12-24" else sec("15:50:00"))
inw = (P.t >= sec("09:35:00")) & (P.t <= end)
K = P[inw & P.dec & ~P.hand & P.D.between(0, 600) & (P.nx <= end)].copy()
R = dict(note="Educational only - not financial advice. Source: Live poll logs + journals, run 1, 12-07..12-24", kept=len(K), dec_in_window=int((inw & P.dec).sum()))
def sh(x, c=200): return round(100*float((x > c).mean()), 3)
R["late"] = {}; R["proj"] = {}
for nm, x in (("with_1224", K), ("without_1224", K[K.d != "2026-12-24"])):
    R["late"][nm] = {a: dict(n=len(g), med=float(g.D.median()), late=int((g.D > 200).sum()), pct=sh(g.D), gt297=int((g.D > 297).sum())) for a, g in [("pooled", x), *x.groupby("a")]}
    ad = x.assign(C=x.D - x.ms/1000).groupby(["a", "d"]).agg(N=("N", "first"), C=("C", "mean"), w=("C", "size")).reset_index()
    def slope(z):   # weighted two-way within transform by alternating projection
        w = z.w.to_numpy(float); ia = pd.factorize(z.a)[0]; idd = pd.factorize(z.d)[0]; out = []
        for v in (z.N, z.C):
            v = v.to_numpy(float).copy()
            for _ in range(200):
                for g in (ia, idd): v -= (np.bincount(g, w*v)/np.bincount(g, w))[g]
            out.append(v)
        return float((w*out[0]*out[1]).sum()/(w*out[0]**2).sum())
    R["proj"][nm] = {"slope_window": round(slope(ad), 3), "slope_without_A": round(slope(ad[ad.a != "A"]), 3)}
    for sv in (1.10, 4.58, round(slope(ad), 2), 6.38, 7.4):
        y = x.D + sv*(25 - x.N)
        R["proj"][nm][str(sv)] = {a: sh(y[x.a == a]) for a in ACC} | {"pooled": sh(y), "gt297_A": sh(y[x.a == "A"], 297)}
    R["proj"][nm]["slope_at_which_account_crosses_1pct"] = {a: next((round(q, 2) for q in np.arange(0, 15, .02) if ((x.D + q*(25 - x.N))[x.a == a] > 200).mean() > .01), ">15") for a in sorted(ACC)}
R["B_late_by_day"] = K[(K.a == "B") & (K.D > 200)].d.value_counts().to_dict()
R["B_without_1217_pct"] = sh(K[(K.a == "B") & (K.d != "2026-12-17")].D)
R["over297_since_1215"] = K[(K.D > 297) & (K.d >= "2026-12-15")][["a", "d", "D"]].values.tolist()
z = K[(K.a == "A") & (K.d >= "2026-12-15")]; R["A_since_1215"] = dict(n=len(z), late=int((z.D > 200).sum()), pct=sh(z.D), late_D=sorted(z.D[z.D > 200].tolist()))
R["over200_minus_unshown_handover"] = int((inw & P.dec & P.hand & P.D.between(200.5, 600)).sum())
# sleep rule: is the next poll aligned to :03 after a long poll?
R["decision_poll_start_second"] = dict(share_start_by_05s=round(float((K.sec0 <= 5).mean()), 3), median=float(K.sec0.median()), p90=float(K.sec0.quantile(.9)))
R["finish_after_decision_close_gt200_pct(D+start_second)"] = {a: sh((g.D + g.sec0)) for a, g in [("pooled", K), *K.groupby("a")]}
# coverage of decision minutes
LM = P.groupby(["a", "d"]).lm.agg(set); exp = miss = 0; nxt = collections.Counter(); tot = collections.Counter(); late0 = 0
for (a, d), s in LM.items():
    f = P[(P.a == a) & (P.d == d)].t.min(); last = sec("12:49:00" if d == "2026-12-24" else "15:49:00")
    for m in range(sec("09:34:00"), last+1, 300):
        exp += 1; bad = hm(m) not in s; miss += bad; late0 += bad and m + 60 < f - 59 + 60 and m//60*60 + 119 < f
R["decision_minutes"] = dict(expected=exp, missed=miss, before_first_poll=late0)
for r in K.itertuples():
    b = "0-200" if r.D <= 200 else "200-297" if r.D <= 297 else ">297"; tot[b] += 1; nxt[b] += hm(r.t//60*60 + 240) not in LM[r.a, r.d]
R["next_missed"] = {b: [nxt[b], tot[b]] for b in tot}
# orders
ix = {k: g for k, g in P.groupby(["a", "d"])}; O = []
for L, oid, a, b, side, ref, stop in orders:
    d = f"{a:%Y-%m-%d}"; g = ix[L, d]; s = a.hour*3600 + a.minute*60 + a.second; i = int((g.t - s).abs().values.argmin()); r = g.iloc[i]
    O.append((L, d, abs(r.t - s) <= 5, bool(r.dec), b.hour*3600 + b.minute*60 + b.second + b.microsecond/1e6 - r.t//60*60, r.D))
O = pd.DataFrame(O, columns="a d ok dec delay D".split()); q = O[O.ok & O.dec]
R["orders"] = dict(all=len(O), matched_dec=len(q), nondec_poll=int((O.ok & ~O.dec).sum()), med=round(q.delay.median(), 1), p90=round(q.delay.quantile(.9), 1), max=round(q.delay.max(), 1), gt200=int((q.delay > 200).sum()), gt200_by=q[q.delay > 200].a.value_counts().to_dict())
# exploratory 1: late/thin names. Orders found on a poll in the minute right after a decision minute, by whether that minute was polled
R["exploratory_next_minute_poll"] = dict(share_of_decision_polls_followed_by_a_poll_in_the_next_minute=round(float((K.D < 57).mean()), 3),
    nondecision_orders=int((O.ok & ~O.dec).sum()))
short = K[K.D < 57]; 
nd = O[O.ok & ~O.dec].groupby(["a"]).size().to_dict(); R["exploratory_next_minute_poll"]["nondecision_orders_by_account"] = nd
# exploratory 2: long-window direct evidence, account-days at >= 25 seats (POLLCOST per-day table)
K.to_pickle(S/"tmp_verify_t5/k.pkl")
R["configs_scored"] = {"replicated": "2 planned (window slope, 6.38)", "extra": 6, "list": ["1.10", "4.58", "7.4", "slope without A", "slope at which each account crosses 1%", "B without 12-17"]}
(HERE/"results.json").write_text(json.dumps(R, indent=1, default=str)); print(json.dumps(R, default=str))
