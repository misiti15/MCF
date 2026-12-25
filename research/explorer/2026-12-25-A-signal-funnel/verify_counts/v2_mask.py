"""A9 VERIFIER 2, part 2: mask shares recomputed from raw journals, frozen setups and bars with own code, compared with t4_mask/mask.csv.gz;
plus look-ahead in the quote proxy. No R. Live run 1. Educational only - not financial advice."""
import json, os, sqlite3, bisect, collections as C
import numpy as np, pandas as pd, pyarrow.parquet as pq, yaml
from v1_counts import load, T, ACC, H
S = T[:-5]; CF = "/home/user/MCF/config/"
raw = {}; Q = C.defaultdict(list); BOR = C.defaultdict(list); eqb = C.defaultdict(list); lim = {}
from datetime import datetime
dflt = yaml.safe_load(open(CF + "default.yaml"))["account"]
AC = {a: {**dflt, **yaml.safe_load(open(f"{CF}account_{a}.yaml"))["account"]} for a in ACC}
for a in ACC:
    c = sqlite3.connect(f"file:{T}/{a}/journal.db?mode=ro", uri=True)
    for i, d, ts, sy, st, sd, ref, stop, tgt, s, w, q, inf in c.execute("select id,day,ts,symbol,strategy,side,ref_price,stop,target,status,reason,qty,info from signals where run_id=1 and day>='2026-12-02' and day<='2026-12-24'"):
        inf = json.loads(inf) if inf else {}; t = datetime.fromisoformat(ts).timestamp()
        raw[a, i] = dict(a=a, d=d, t=t, sy=sy, st=st, sd=sd, ref=ref, stop=stop, tgt=tgt, w=w or "", s=s, bid=inf.get("bid"), ask=inf.get("ask"), cap=inf.get("cap_qty"), bt=inf.get("bar_time"))
        if inf.get("bid") and inf["ask"] >= inf["bid"] and not (w or "").startswith("crosscheck"): Q[d, sy].append((t, (inf["ask"] - inf["bid"]) / (inf["ask"] + inf["bid"]) * 2e4))
        if sd < 0 and not (w or "").startswith(("missed", "burst", "position")): BOR[d, sy].append((t, "ETB" in (w or "")))
        if s == "submitted" and (inf.get("size_capped_from") or q) >= 8:
            n = inf.get("size_capped_from") or q; A = AC[a]; r = A["risk_per_trade_pct"] / 100; k = A["buying_power_multiple"] / A["slots"]
            eqb[a, d].append(((n + .5) * max(abs(ref - stop) / r, ref / k)))
    for d in {r["d"] for k, r in raw.items() if k[0] == a}:
        f = json.load(open(f"{T}/{a}/setups/{d}.json")); lim[a, d] = (f["live"].get("max_stop_cost_r"), {k: v["max_stop_cost_r"] for k, v in f["strategies"].items() if "max_stop_cost_r" in v}, f["live"]["max_spread_bps"], f["live"]["max_spread_risk_frac"])
eq = {k: float(np.median(v)) for k, v in eqb.items()}; am = {a: np.median([v for k, v in eq.items() if k[0] == a]) for a in ACC}
for v in Q.values(): v.sort()
ORD = "MISSED XCHECK0 BURST BORROW HALTED MIN-PRICE DAILY-STOP HELD PASSED0 XCHECK SPREAD SPREAD-STOP COST PASSED SIZE".split(); P = {g: i for i, g in enumerate(ORD)}
ev = load(); rows = []
for k, v in ev.items():
    if any(x[3] == "TAKEN" for x in v): continue
    x = v[0]; r = raw[x[1], x[2]]; g = x[3]
    if g == "PASSED" and "already" in r["w"]: g = "PASSED0"
    if g == "XCHECK" and "mismatch" in r["w"]: g = "XCHECK0"
    rows.append({**r, "g": g, "g0": x[3], "ar": k[0], "id": f"{k[1]}|{k[0]}|{k[2]}|{k[3]}|{'L' if k[4]>0 else 'S'}"})
W = pd.DataFrame(rows); out = []
for d, G in W.groupby("d"):
    b = pq.read_table(f"{S}/bars/1min-{d}.parquet", filters=[("symbol", "in", sorted(set(G.sy)))]).to_pandas(); b["symbol"] = b.symbol.astype(str)
    b = b.sort_values("ts"); b["m"] = b.ts.dt.tz_convert("America/New_York").dt.hour * 60 + b.ts.dt.tz_convert("America/New_York").dt.minute; b = b[b.m >= 570]
    B = {s: (z.m.values, z.open.values, z.volume.values) for s, z in b.groupby("symbol")}
    for r in G.itertuples():
        p = P.get(r.g, 99); A = AC[r.a]; risk = abs(r.ref - r.stop); later = {}; e = eq.get((r.a, d), am[r.a]); src = dt = None
        def put(n, val, pos):
            if p < pos: later[n] = val
        if r.sd < 0: bb = BOR.get((d, r.sy)); put("borrow", None if not bb else min(bb, key=lambda z: abs(z[0] - r.t))[1], 3)
        put("min_price", r.ref < 5, 5); put("passed_ref", r.sd * (r.ref - r.stop) <= 0 or (r.tgt is not None and r.tgt == r.tgt and r.sd * (r.tgt - r.ref) <= 0), 8)
        own = r.bid is not None and r.bid == r.bid and r.bid > 0 and r.ask >= r.bid
        past = None
        if own: bps, frac, src = (r.ask - r.bid) / (r.ask + r.bid) * 2e4, (r.ask - r.bid) / risk if risk else 9, "own"
        else:
            qq = Q.get((d, r.sy)); z = min(qq, key=lambda z: abs(z[0] - r.t)) if qq else None
            if z and abs(z[0] - r.t) <= 1800: bps, src, dt = z[1], "near", z[0] - r.t; frac = bps / 1e4 * r.ref / risk if risk else 9
            else: bps = frac = None
            zz = [y for y in qq or [] if y[0] <= r.t + 1e-6 and r.t - y[0] <= 1800]; past = bool(zz)
        L = lim[r.a, d]; put("spread", None if bps is None else round(bps, 1) > L[2], 10); put("spread_stop", None if bps is None else frac > L[3], 11)
        l = L[1].get(r.st, L[0]); put("cost", bool(l) and risk > 0 and (.04 + 2e-4 * r.ref) / risk > l, 12)
        if own:
            f, x = (r.ask, r.bid) if r.sd > 0 else (r.bid, r.ask); put("passed_quote", (r.tgt == r.tgt and r.tgt is not None and r.sd * (r.tgt - f) <= .01) or r.sd * (x - r.stop) <= .01, 13)
        n = min(e * A["risk_per_trade_pct"] / 100 / risk, e * A["buying_power_multiple"] / A["slots"] / r.ref) if risk else 0; n = int(n); m = A.get("min_shares") or 0
        if m and n < m: n = max(n, min(m, int(e * A["min_shares_notional_pct"] / 100 / r.ref), int(e * A["risk_per_trade_pct"] / 100 / risk) if risk else 0))
        cap = r.cap
        if cap is None or cap != cap:
            bt = B.get(r.sy); cap = 9e9
            if bt is not None and r.bt:
                i = np.searchsorted(bt[0], int(r.bt[:2]) * 60 + int(r.bt[2:]), "right"); cap = int(.1 * bt[2][max(0, i - 5):i].mean()) if i else 9e9
        put("size", n < 1 or cap < 1, 14)
        mk = any(v is True or v is np.True_ for v in later.values())
        out.append(dict(opp_id=r.id, ar=r.ar, gate=r.g0, w=r.w, date=d, sym=r.sy, masked=int(mk), unknown=int(not mk and any(v is None for v in later.values())), src=src, dt=dt, past=past,
                        **{"L_" + a: v for a, v in later.items()}))
M = pd.DataFrame(out); th = pd.read_csv(f"{H}/../t4_mask/mask.csv.gz", low_memory=False); th = th[th.kind == "blocked"]
J = M.merge(th[["opp_id", "masked", "unknown", "quote_source", "quote_gap_s"]], on="opp_id", suffixes=("", "_t4"), validate="1:1"); assert len(J) == len(M) == len(th)
M.to_pickle(S + "/v2_mask.pkl"); R = {"rows": len(J), "masked_flag_differs": int((J.masked != J.masked_t4).sum()), "unknown_flag_differs": int((J.unknown != J.unknown_t4).sum())}
print(J[J.masked != J.masked_t4][["opp_id", "gate", "masked", "masked_t4", "src"]].to_string()[:3000])
for ar in ("arena", "gy"):
    for g, z in J[J.ar == ar].groupby("gate"):
        kn = z[z.src.notna()]; h = z[~z.date.isin(["2026-12-02", "2026-12-15"])]; u = h[h.masked == 0]; k = u[u.unknown == 0]
        R[f"{ar} {g}"] = dict(n=len(z), masked=round(z.masked.mean(), 4), t4=round(z.masked_t4.mean(), 4), unknown=round(z.unknown.mean(), 4), t4_unknown=round(z.unknown_t4.mean(), 4), quoted=len(kn), masked_quoted=round(kn.masked.mean(), 4) if len(kn) else None,
            unmasked15=len(u), sd15=u.groupby("date").sym.nunique().sum().item(), days5=int((u.groupby("date").sym.nunique() >= 5).sum()), known15=len(k), yes={c[2:]: int((z[c] == True).sum()) for c in z if c.startswith("L_")})
D = J[(J.gate == "DAILY-STOP") & (J.ar == "arena") & (J.src == "near")]
R["daily_stop_quote_proxy"] = dict(n=len(D), same_poll=int((D["dt"].abs() < 1).sum()), before=int((D["dt"] <= -1).sum()), after=int((D["dt"] >= 1).sum()), known_only_through_a_later_quote=int((D.past == False).sum()),
    masked_when_quote_after=round(D[D["dt"] >= 1].masked.mean(), 3), masked_when_before_or_same=round(D[D["dt"] < 1].masked.mean(), 3))
json.dump(R, open(f"{H}/v2_mask.json", "w"), indent=1); print(json.dumps(R))
