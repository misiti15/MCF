"""VERIFIER 1: independent opportunity table, exit walk, costs and spread fallback for the A9 study.
Built from raw journals, quote logs, frozen setup blocks and 1-minute bars; imports nothing from the tracks or the mcf engine.
Every six-gate + TAKEN opportunity of the 15 full-bar sessions is priced (not only a sample). Educational only - not financial advice."""
import glob, gzip, json, math, os, re, sqlite3, sys
import numpy as np, pandas as pd
T = "/tmp/claude-0/-home-user-MCF/b03ec55f-b97e-5313-87fe-06ca5bec3d9b/scratchpad/"
D = os.path.dirname(os.path.abspath(__file__)) + "/"
ACC = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]
BAD = {"2026-12-02", "2026-12-15"}
SIX = ["SPREAD", "SPREAD-STOP", "COST", "DAILY-STOP", "BURST", "HELD"]


def gate(st, why):
    if st == "submitted": return "TAKEN"
    w = why or ""
    for pat, g in ((r"spread [\d.]+bps", "SPREAD"), (r"spread is", "SPREAD-STOP"), (r"cost filter", "COST"),
                   (r"setup daily loss", "DAILY-STOP"), (r"burst", "BURST"),
                   (r"opposite side|lot cap|twin|max positions|max lots|already in symbol|max concurrent", "HELD"),
                   (r"not shortable", "BORROW"), (r"halted|daily loss limit", "HALTED")):
        if re.match(pat, w): return g
    return "OTHER"


def load():
    S, TR = [], []
    for a in ACC:
        c = sqlite3.connect(f"file:{T}tree/{a}/journal.db?mode=ro", uri=True)
        w = "run_id=1 and {} between '2026-12-02' and '2026-12-24'"
        s = pd.read_sql("select id,day,ts,symbol,strategy,side,ref_price,stop,target,status,reason,broker_order_id,info from signals where " + w.format("day"), c)
        s["acc"] = a; S.append(s)
        TR.append(pd.read_sql("select broker_order_id,entry,shares,pnl_adj,exit_reason lx,entry_time,exit lexit,exit_time ltime from trades where " + w.format("date"), c))
    s, t = pd.concat(S, ignore_index=True), pd.concat(TR, ignore_index=True)
    s["gate"] = [gate(a, b) for a, b in zip(s.status, s.reason)]
    s["arena"] = s.acc != "graveyard"
    s["t"] = pd.to_datetime(s.ts, utc=True, format="ISO8601").dt.tz_convert("America/New_York")
    s["oid"] = s.day + "|" + np.where(s.arena, "arena", "gy") + "|" + s.strategy + "|" + s.symbol + "|" + np.where(s.side == 1, "L", "S")
    s = s.sort_values(["oid", "t", "id"])
    s["is_t"] = s.gate == "TAKEN"
    anyt = s.groupby("oid").is_t.transform("any")
    o = pd.concat([s[s.is_t], s[~anyt]]).groupby("oid", sort=True).head(1)
    # delayed rows, priced at their first block, kept apart
    f = s[anyt].groupby("oid").head(1); f = f[~f.is_t]
    o = pd.concat([o.assign(kind="main"), f.assign(kind="first")])
    o = o.merge(t.dropna(subset="broker_order_id"), on="broker_order_id", how="left")
    return s, o


def quotes():
    R = []
    for a in ACC:
        for f in glob.glob(f"{T}tree/{a}/quotes/2026-12-*/*.gz"):
            with gzip.open(f, "rt") as h:
                for l in h:
                    q = json.loads(l)
                    if q.get("bid") is None or q.get("ask") is None: continue
                    b, k = q["bid"], q["ask"]
                    if b <= 0 or k < b: continue
                    R.append((q["t"][:10], q["sym"], q.get("qts") or q["t"], (k - b) / ((k + b) / 2) * 1e4, (k + b) / 2, a, q["strat"], q["side"], q["t"]))
    q = pd.DataFrame(R, columns=["day", "symbol", "qts", "bps", "mid", "acc", "strategy", "side", "ts"])
    q["qt"] = pd.to_datetime(q.qts, utc=True, format="ISO8601").dt.tz_convert("America/New_York")
    return q


def mgmt(blk, name):
    n = lambda k: None if blk.get(k) is None else float(blk[k])
    m = dict(be=n("be_at_r"), tr=n("trail_r"), ta=n("trail_after_r") or 1.0, tsm=n("time_stop_min"), tsr=n("time_stop_min_r") or 0.0, spy=n("spy_exit_pct"))
    if "holdtr" in name and m["tr"] is None: m["tr"] = 1.0
    return m


def cost_ps(side, entry, ex, why):
    c = entry * 1e-4 + 2 * 5e-5 + 0.000195 + (entry if side == -1 else ex) * 20.60 / 1e6
    if why == "stop": c += max(0.02, 4e-4 * ex)
    elif why != "target": c += max(0.01, 1e-4 * ex)
    return c


def walk(side, O, H, L, C, j, stop, tgt, m, flat, spy):
    """Arrays indexed by minute 0 = 09:30, gap-filled. Returns (fill, exit px, reason, k) or a refusal string."""
    fill = O[j]
    if side * (fill - stop) <= 0: return "stop_passed"
    if tgt is not None and side * (tgt - fill) <= 0: return "target_passed"
    risk0, st, best = side * (fill - stop), stop, 0.0
    s0 = spy[j - 1] if m["spy"] else None
    for k in range(j, len(O)):
        if k >= flat: return fill, O[k], "flatten", k
        if s0 is not None and k > j and side * (spy[k - 1] / s0 - 1) * 100 <= -m["spy"] + 1e-9: return fill, O[k], "spy_exit", k
        if (L[k] <= st) if side == 1 else (H[k] >= st):
            thru = k > j and side * (O[k] - st) < 0
            return fill, (O[k] if thru else st), "stop", k
        best = max(best, side * ((H[k] if side == 1 else L[k]) - fill) / risk0)
        if tgt is not None and ((H[k] >= tgt) if side == 1 else (L[k] <= tgt)): return fill, tgt, "target", k
        if m["tsm"] and k - j + 1 >= m["tsm"] and best < m["tsr"] and k + 1 < len(O): return fill, O[k + 1], "timestop", k + 1
        if m["be"] is not None and best >= m["be"]: st = max(st, fill) if side == 1 else min(st, fill)
        if m["tr"] is not None and best >= m["ta"]:
            x = fill + side * (best - m["tr"]) * risk0
            st = max(st, x) if side == 1 else min(st, x)
    return fill, C[-1], "flatten", len(O) - 1


def main():
    s, o = load()
    print("raw", len(s), "opps", (o.kind == "main").sum())
    print(o[o.kind == "main"].groupby(["arena", "gate"]).size().unstack(0))
    q = quotes(); print("quotes", len(q))
    own = q.drop_duplicates(["ts", "acc", "strategy", "symbol", "side"]).set_index(["ts", "acc", "strategy", "symbol", "side"]).bps
    o["own"] = [own.get(k, np.nan) for k in zip(o.ts, o.acc, o.strategy, o.symbol, o.side)]
    o = o[~o.day.isin(BAD) & o.gate.isin(SIX + ["TAKEN", "BORROW"])].reset_index(drop=True)
    out, blk = [], {}
    for day, g in o.groupby("day"):
        flat = (12 * 60 + 55 if day == "2026-12-24" else 15 * 60 + 55) - 570
        need = set(g.symbol) | {"SPY"}
        b = pd.read_parquet(f"{T}bars/1min-{day}.parquet", filters=[("symbol", "in", sorted(need))])
        b["m"] = (lambda z: z.dt.hour * 60 + z.dt.minute - 570)(b.ts.dt.tz_convert("America/New_York"))
        b = b[(b.m >= 0) & (b.m < flat + 5)]
        A = {}
        for sy, x in b.groupby("symbol", observed=True):
            x = x.sort_values("m"); N = flat + 5
            a = np.full((5, N), np.nan); a[:, x.m.to_numpy()] = x[["open", "high", "low", "close", "volume"]].to_numpy().T
            real = ~np.isnan(a[3]); c = pd.Series(a[3]).ffill().to_numpy()
            for i in range(4): a[i] = np.where(real, a[i], c)
            A[str(sy)] = (a, real, x.close.median(), float((x.close * x.volume).sum()))
        qd = q[q.day == day]; Q = {k: (v.qt.astype("int64").to_numpy(), v.bps.to_numpy()) for k, v in qd.sort_values("qt").groupby("symbol")}
        unit = 1e9 if str(qd.qt.dtype).startswith("datetime64[ns") else 1e6
        qs = qd.groupby("symbol").bps.median()
        info = pd.DataFrame({"bps": qs, "px": [A[i][2] if i in A else np.nan for i in qs.index], "dv": [A[i][3] if i in A else np.nan for i in qs.index]}).dropna()
        def bucket(sy):
            if sy not in A: return info.bps.median()
            d = np.abs(np.log(info.px / A[sy][2])) + np.abs(np.log((info.dv + 1) / (A[sy][3] + 1)))
            return info.bps[d.nsmallest(25).index].median()     # own version: 25 nearest names in price and dollar volume
        for r in g.itertuples():
            k = (r.acc, day)
            if k not in blk: blk[k] = json.load(open(f"{T}tree/{r.acc}/setups/{day}.json"))["strategies"]
            m = mgmt(blk[k].get(r.strategy, {}), r.strategy)
            # fixed after comparing with the track: this setup's module sets a 12:00 clock exit per signal (I had missed it)
            noon = r.strategy == "BEG-GNG-gap-and-go-long"
            res = dict(oid=r.oid, kind=r.kind, day=day, arena=r.arena, gate=r.gate, setup=r.strategy, symbol=r.symbol, side=r.side,
                       ref=r.ref_price, stop=r.stop, tgt=r.target, ts=r.ts, own=r.own)
            now = r.t.timestamp(); src, bps = "own", r.own
            near = np.nan
            if r.symbol in Q:
                tq, bq = Q[r.symbol]; dt = tq / unit - now
                for lab, ok in (("b30", (dt <= 0) & (dt >= -1800)), ("a30", (dt > 0) & (dt <= 1800)), ("bday", dt < -1800), ("aday", dt > 1800)):
                    if ok.any():
                        w = np.flatnonzero(ok); i = w[np.argmin(np.abs(dt[w]))]
                        if lab in ("b30", "a30"): near = bq[i]
                        if np.isnan(bps): src, bps = lab, bq[i]
                        break
            if np.isnan(bps): src, bps = "bucket", bucket(r.symbol)
            res.update(src=src, bps=bps, near=near)
            risk = abs(r.ref_price - r.stop)
            if r.gate == "TAKEN" and risk > 0 and r.shares: res["live"] = r.pnl_adj / (risk * r.shares); res["lx"] = r.lx; res["lentry"] = r.entry
            sec = r.t.hour * 3600 + r.t.minute * 60 + r.t.second + r.t.microsecond / 1e6 - 34200
            j0 = math.ceil(sec / 60)
            st = "no_bar"
            if r.symbol in A:
                a, real, *_ = A[r.symbol]
                js = np.flatnonzero(real[j0:]) if j0 < len(real) else []
                if len(js) and (j0 + js[0]) * 60 - sec <= 120 and j0 + js[0] < flat:
                    j = j0 + int(js[0])
                    if noon: m["tsm"], m["tsr"] = max(1, 150 - j), 99.0
                    tg = None if r.target is None or pd.isna(r.target) else float(r.target)
                    w = "bad_stop" if r.side * (r.ref_price - r.stop) <= 0 else walk(r.side, *a[:4], j, float(r.stop), tg, m, flat, A["SPY"][0][3])
                    if isinstance(w, str): st = w
                    else:
                        st = "ok"; f, x, why, kx = w
                        hs = bps / 2e4
                        gross = r.side * (x - f) / risk
                        c = cost_ps(r.side, f, x, why) + f * hs + (0 if why == "target" else x * hs)
                        res.update(j=j, kx=kx, fill=f, ex=x, why=why, gross=gross, r=gross - c / risk)
                        # alternative clock: same walk entered at the first bar 60 s later
                        w2 = walk(r.side, *a[:4], min(j + 1, len(a[0]) - 1), float(r.stop), tg, m, flat, A["SPY"][0][3])
                        if not isinstance(w2, str):
                            f2, x2, y2, _ = w2
                            res["r_late"] = (r.side * (x2 - f2) - cost_ps(r.side, f2, x2, y2) - f2 * hs - (0 if y2 == "target" else x2 * hs)) / risk
            res["status"] = st; out.append(res)
    r = pd.DataFrame(out); r.to_pickle(T + "ver1/my.pkl")
    print(r.groupby(["gate", "status"]).size().unstack())


if __name__ == "__main__":
    os.makedirs(T + "ver1", exist_ok=True); main()
