"""A16 T2: stop replica R0 and shift simulator (PREREG + AMENDMENTS 1-17, 26-27). Educational only - not financial advice.
usage: PYTHONPATH=/home/user/MCF python sim.py      Live = recorded trades (LR8 costs in); offline = A9 Yardstick R of refused signals.
Measurement error only: no version is a candidate stop setting and no R is summed over days."""
import gzip, glob, json, sqlite3, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
F = Path(__file__).resolve().parents[1]; O = F / "t2_sim"; A = F.parent / "2026-12-25-A-signal-funnel"; D = F.parents[3] / "data"
if not D.exists(): D = Path(sys.argv[1])
AC = {"primary": "mcf-data", **{a: f"mcf-data-{a}" for a in "testing testing2 explore1 livelab testingd testinge testingf gen".split()}}
NO = r"^(?:burst brake|not shortable|split-tape|position mismatch|missed|same setup|shorts disabled|halted|price below minimum|daily loss limit|scaled loss limit|shock-v|before )"
MKT, NOYARD, CORE = "America/New_York", ("2026-12-02", "2026-12-15"), ["R0", "S1-", "S1+", "S2-", "S2+", "S3-", "S3+"]
SH = {"R0": 0.0, "S2-": -.10, "S2+": .10, "S3-": -.25, "S3+": .25, "S4-": -.5, "S4+": .5}
VERS = CORE + ["S4-", "S4+", "S5"]
us = lambda s: s.dt.tz_convert("UTC").dt.tz_localize(None).values.astype("datetime64[us]").astype("int64")

def lots(x):
    """S5: every open lot's own mark at each poll, same formula as build_paths.py."""
    a, d = x; ST, out = {}, []
    c = sqlite3.connect(f"file:{D/AC[a]/'journal.db'}?mode=ro", uri=True)
    for ts, k, sy, st in c.execute("select ts,strategy,symbol,stop from signals where run_id=1 and day=? and status in ('submitted','dry_run') order by ts", (d,)):
        ST.setdefault((k, sy), []).append((pd.Timestamp(ts).tz_convert(MKT).strftime("%H:%M:%S"), float(st)))
    for f in sorted(glob.glob(str(D / AC[a] / "polls" / d / "*.jsonl.gz"))):
        with gzip.open(f, "rt") as h:
            for l in h:
                try: p = json.loads(l)
                except Exception: continue
                for sy, k, side, en, last, r, left in (p.get("mtm") or {}).get("pos") or []:
                    if r is None or last is None: continue
                    z = [st for ts, st in ST.get((k, sy), []) if ts <= p["t"]]
                    rps = abs(en - z[-1]) if z else (abs((last - en) * side / r) if r else None)
                    out.append((a, d, p["t"], k, sy, en, r - (max(.01, 1e-4 * last) / rps * left if rps else 0.0)))
    return out

def main():
    p, q, s, x = (pd.read_parquet(D / f"{n}.parquet") for n in ("paths", "polls", "signals", "trades"))
    for f in (p, q): f["u"] = us(f.t)
    q = q.sort_values(["account", "u"]).drop_duplicates(["account", "u"]); PU = {k: g.u.values for k, g in q.groupby(["account", "date"])}
    s["u"] = us(pd.to_datetime(s.ts, utc=True, format="ISO8601").dt.floor("s")); s["reason"] = s.reason.fillna("")
    s["reach"] = ~s.reason.str.contains(NO); s["stop_row"] = s.reason.str.startswith("setup daily loss limit")
    s["i"] = [int(np.searchsorted(PU[(a, d)], u)) for a, d, u in zip(s.account, s.day, s.u)]
    ok = [i < len(PU[(a, d)]) and PU[(a, d)][i] == u for a, d, u, i in zip(s.account, s.day, s.u, s.i)]; print("signals on a poll", np.mean(ok)); assert all(ok)
    REACH = {}
    for (a, d), g in s[s.reach].groupby(["account", "day"]): z = np.zeros(len(PU[(a, d)]), bool); z[g.i.values] = True; REACH[(a, d)] = z
    # Live lots -> signal
    j = x.merge(s[["account", "broker_order_id", "id", "i", "symbol", "side"]].dropna(subset=["broker_order_id"]).query("broker_order_id!='nan'"), on=["account", "broker_order_id"], how="left", suffixes=("", "_s"))
    assert len(j) == len(x) and j.i.notna().all(), (len(j), len(x), j.i.isna().sum())
    j["xu"] = us(pd.to_datetime(j.exit_time, utc=True, format="ISO8601")); j["i"] = j.i.astype(int)
    # refused signals: first refusal per key, mask, Yardstick
    f = s[s.stop_row].sort_values(["account", "u", "id"]).copy(); f["opp_id"] = f.day + "|arena|" + f.strategy + "|" + f.symbol + "|" + np.where(f.side == 1, "L", "S")
    f["rep"] = f.duplicated(["account", "opp_id"])
    o = pd.read_csv(A / "build/opps.csv.gz", usecols=["opp_id", "gate", "signal_id", "account"]).rename(columns={"account": "oa"}); y = pd.read_csv(A / "t2_yardstick/yard.csv.gz", usecols=["opp_id", "status", "r_yard", "exit_time_y"]).rename(columns={"status": "ys"})
    m = pd.read_csv(A / "t4_mask/mask.csv.gz"); m = m[m.kind == "blocked"][["opp_id", "masked_plus_state", "unknown"]]
    for t in (o, y, m): assert t.opp_id.is_unique
    f = f.merge(o, on="opp_id", how="left").merge(y, on="opp_id", how="left").merge(m, on="opp_id", how="left")
    use = (f.gate == "DAILY-STOP") & (f.signal_id == f.id) & (f.oa == f.account); nr = ~f.day.isin(NOYARD)
    print("keys in two accounts", f[~f.rep].opp_id.duplicated().sum(), "usable first refusals", (use & ~f.rep).sum(), "of", (~f.rep).sum())
    f["cls"] = np.select([f.rep, ~use, f.masked_plus_state != 0, nr & f.ys.isin(["target_passed", "stop_passed", "bad_stop"]), nr & (f.ys == "ok") & f.r_yard.notna()],
                         ["repeat", "uncovered", "masked", "notrade", "ok"], "uncovered")
    assert not (use & ~f.rep & f.masked_plus_state.isna()).any()
    f["why"] = np.select([~nr, f.gate == "TAKEN", ~use], ["no Yardstick on this date", "key already taken", "first blocked by another rule"], "no usable row")
    f["unk"] = (f.unknown.fillna(0).astype(int) == 1) & use      # the mask row describes this very signal
    xt = pd.to_datetime(f.exit_time_y).dt.tz_localize(MKT) + pd.Timedelta(seconds=60); f["cu"] = np.where(xt.notna(), us(xt.fillna(pd.Timestamp("2027-01-01", tz=MKT))), 0)
    f["ci"] = [int(np.searchsorted(PU[(a, d)], c)) if k == "ok" else 10**6 for a, d, c, k in zip(f.account, f.day, f.cu, f.cls)]
    fc = f[~f.rep].cls.value_counts().to_dict(); print("first refusals by class", fc)
    # S5 marks
    days = [k for k in PU if k[0] != "gen" and k[1] > "2026-12-02"]
    with Pool(4) as P: L = pd.DataFrame([r for z in P.map(lots, days, chunksize=4) for r in z], columns="account date t setup symbol en mark".split())
    L["u"] = us(pd.to_datetime(L.date + " " + L.t).dt.tz_localize(MKT)); TR = {k: g[["entry", "xu"]].values for k, g in j.groupby(["account", "date", "strategy", "symbol"])}
    ks = list(zip(L.account, L.date, L.setup, L.symbol)); xu = np.full(len(L), np.inf); miss = 0
    for n, (k, e) in enumerate(zip(ks, L.en.values)):
        z = TR.get(k)
        if z is None: miss += 1; continue
        xu[n] = z[np.argmin(np.abs(z[:, 0] - e)), 1]
    L["still"] = xu > L.u; print("S5 marks", len(L), "no trade match", miss, "dropped (trade already closed)", int((~L.still).sum()))
    M5 = {k: g for k, g in L[L.still].groupby(["account", "date", "setup"])}
    PG = {k: g for k, g in p.groupby(["account", "date", "setup"])}; CG = {k: g.sort_values(["i", "id"]) for k, g in f.groupby(["account", "day", "strategy"])}
    JG = {k: g for k, g in j.groupby(["account", "date", "strategy"])}; SUB = s[(s.status == "submitted") | s.stop_row]; SG = {k: g for k, g in SUB.groupby(["account", "day", "strategy"])}
    assert not set(CG) - set(JG)

    def walk(k, V, C, R, cand, d, strict, force=None):
        """first latch poll (len = never) and the admitted refusals. force = fixed latch poll (S1)."""
        n = len(V); hit = ((V + d <= -2) & R) | (C + d <= -2)
        if force is not None: e0 = force
        else: e0 = int(np.argmax(hit)) if hit.any() else n
        adm = []
        if cand is None or cand[0][0] >= e0: return e0, adm
        add = np.zeros(n + 1); 
        for i, ci, cls, ry, unk, ix in cand:                       # ordered by poll; feed only lowers / lifts V from the closing poll on
            if force is None:
                h = ((V + d + add[:n] <= -2) & R) | (C + d + add[:n] <= -2); e0 = int(np.argmax(h)) if h.any() else n
            if i >= e0: break
            adm.append(ix)
            if cls == "ok" and not (strict and unk) and ci < n: add[max(ci, i + 1):] += ry
        if force is None:
            h = ((V + d + add[:n] <= -2) & R) | (C + d + add[:n] <= -2); e0 = int(np.argmax(h)) if h.any() else n
        return e0, adm

    rows, ch, lab = [], [], []
    for k, g in JG.items():
        a, d, st = k; U = PU[(a, d)]; n = len(U); C = np.zeros(n); W = np.zeros(n); R = REACH.get((a, d), np.zeros(n, bool)); full = a != "gen" and d > "2026-12-02"
        z = PG.get(k)
        if z is not None: ii = np.searchsorted(U, z.u.values); C[ii] = z.closed.values; W[ii] = z.open.values
        V = C + W if full else C
        if full:
            es = np.sort(g.xu.values); C5 = np.concatenate([[0], np.cumsum(g.sort_values("xu").r_lr8.values)])[np.searchsorted(es, U, side="right")]; W5 = np.zeros(n); z5 = M5.get(k)
            if z5 is not None: np.add.at(W5, np.searchsorted(U, z5.u.values), z5.mark.values)
            V5 = C5 + W5
        else: V5, C5 = V, C
        c = CG.get(k); cand = None if c is None else list(zip(c.i, c.ci, c.cls, c.r_yard, c.unk, c.index))
        for strict in (0, 1):
            e = {}
            for v in VERS:
                if v in SH: e[v] = walk(k, V, C, R, cand, SH[v], strict)
                elif v == "S5": e[v] = walk(k, V5, C5, R, cand, 0.0, strict)
                else:
                    b = e["R0"][0]; e[v] = e["R0"] if b >= n else walk(k, V, C, R, cand, 0.0, strict, max(b - 1, 0) if v == "S1-" else b + 1)
            if strict and c is None: break
            for v in VERS:
                ev, adm = e[v]; dr = g[g.i >= ev]; ad = f.loc[adm]; cl = ad.cls.where(~((ad.unk == 1) & (ad.cls != "repeat") & bool(strict)), "masked"); K = cl.isin(["ok", "uncovered"]); okk = cl == "ok"
                live = g.r_lr8.sum() - dr.r_lr8.sum(); off = ad.r_yard[okk].sum(); unc = int((cl == "uncovered").sum())
                rows.append((a, d, st, v, strict, ev if ev < n else -1, pd.Timestamp(U[ev], unit="us", tz="UTC").tz_convert(MKT).strftime("%H:%M:%S") if ev < n else "", len(g) - len(dr) + int(K.sum()), live + off, live, off, len(dr), int(K.sum()), unc, int((cl == "masked").sum()), int((cl == "notrade").sum()), int((cl == "repeat").sum()), g.r_lr8.sum(), len(g), V.min(), int(c is not None)))
                if not strict:
                    ch += [(a, d, st, v, "removed", b.symbol, b.side, int(b.id_s) if "id_s" in g else 0, round(b.r_lr8, 5), "Live", "") for b in dr.itertuples()]
                    ch += [(a, d, st, v, "added", b.symbol, b.side, b.id, round(b.r_yard, 5) if b.cls == "ok" else np.nan, "offline" if b.cls == "ok" else "none", ("unknown mask;" if b.unk else "") + (b.why if b.cls == "uncovered" else "")) for b in ad[K].itertuples()]
            if not strict:
                b = e["R0"][0]; w = SG[k]; mn = V.min(); eu = np.where((V <= -2))[0]
                lab.append(pd.DataFrame(dict(a=a, d=d, k=st, i=w.i.values, live=w.stop_row.values, r0=w.i.values >= b, vmin=mn)))
    R = pd.DataFrame(rows, columns="account date setup version strict latch_i latch_et n_trades total_r live_r offline_r n_removed n_added n_added_no_yard n_released_masked n_released_notrade n_released_repeat live_total_r live_n vmin stop_day".split())
    R["changed"] = ((R.n_removed > 0) | (R.n_added > 0)).astype(int); R["covered"] = (R.n_added_no_yard == 0).astype(int)
    R.loc[R.covered == 0, ["total_r"]] = np.nan
    X = pd.DataFrame(ch, columns="account date setup version change symbol side signal_id r source note".split())
    # fidelity
    E = pd.concat(lab); G = ["a", "d", "k"]; sd = E.groupby(G).live.transform("any"); S = E[sd | ((E.vmin <= -1.5) & (E.vmin > -2.5))]
    fr = S[S.live].groupby(G).i.min(); r0 = S[S.r0].groupby(G).i.min().reindex(fr.index); near = S.merge(fr.rename("fr").reset_index(), on=G, how="left"); near = near[(near.i - near.fr).abs() <= 5]
    fid = dict(labels=len(S), agree=int((S.live == S.r0).sum()), agree_pct=round(100 * (S.live == S.r0).mean(), 3), setup_days=S.groupby(G).ngroups, stop_days=len(fr), first_refusal_exact=int((fr == r0).sum()), labels_all_days=len(E), agree_all_days=int((E.live == E.r0).sum()),
               labels_within_5_polls=len(near), agree_within_5_polls=int((near.live == near.r0).sum()), taken_but_r0_refuses=int((~S.live & S.r0).sum()), refused_but_r0_takes=int((S.live & ~S.r0).sum()), mismatch=S[S.live != S.r0].groupby(G).size().reset_index().values.tolist(), passes_95=bool((S.live == S.r0).mean() >= .95))
    # B1, T2
    def b1(Q, extra=()):
        T = Q.pivot_table(index=["account", "date", "setup"], columns="version", values="changed"); gen = T.index.get_level_values(0) == "gen"; dt = T.index.get_level_values(1)
        vm = Q.drop_duplicates(["account", "date", "setup"]).set_index(["account", "date", "setup"]).vmin.reindex(T.index)
        ea, la = T[["S1-", "S2-", "S3-"]].max(axis=1) > 0, T[["S1+", "S2+", "S3+"]].max(axis=1) > 0; kn = T[CORE].max(axis=1) > 0; r = lambda z, b: [int(z.sum()), int(len(b)), round(100 * z.sum() / len(b), 2)]
        N = T.index
        out = dict(knife=r(kn, N), earlier_any=r(ea, N), later_any=r(la, N), earlier_only=r(ea & ~la, N), later_only=r(la & ~ea, N), both=r(ea & la, N), r0_differs=int(T.R0.sum()), S1=r(T[["S1-", "S1+"]].max(axis=1) > 0, N), S2=r(T[["S2-", "S2+"]].max(axis=1) > 0, N), S3=r(T[["S3-", "S3+"]].max(axis=1) > 0, N), S4_described=r(T[["S4-", "S4+"]].max(axis=1) > 0, N), S5_added=r(T.S5 > 0, N), S5_not_core=int(((T.S5 > 0) & ~kn).sum()),
                   per_version={v: int(T[v].sum()) for v in VERS}, testing_A_H=r(kn[~gen], N[~gen]), generator=r(kn[gen], N[gen]), of_days_at_or_under_minus2=r(kn & (vm <= -2), N[vm <= -2]), of_days_with_stop_refusal=r(kn[[i in CG for i in N]], [i for i in N if i in CG]),
                   without_1202_1215=r(kn[~dt.isin(NOYARD)], N[~dt.isin(NOYARD)]), without_1224=r(kn[dt != "2026-12-24"], N[dt != "2026-12-24"]))
        return out, kn
    def t2(Q, kn, vs):
        z = Q[Q.version.isin(vs) & (Q.covered == 1)].groupby(["account", "date", "setup"]).total_r.agg(lambda w: w.max() - w.min()).reindex(kn[kn].index)
        return z, dict(n=int(z.notna().sum()), median=round(z.median(), 3), p90=round(z.quantile(.9), 3), max=round(z.max(), 3), max_day=list(z.idxmax()), over_1R=int((z > 1).sum()))
    def cov(Q):
        T = Q[Q.version.isin(["S1+", "S2+", "S3+"]) & (Q.n_added > 0)]; g = T.groupby(["account", "date", "setup"]); i = set(g.groups); u = g.covered.min() if len(T) else pd.Series(dtype=int)
        core = Q[Q.version.isin(CORE)].groupby(["account", "date", "setup"]).covered.min(); c = sum(core[z] == 1 for z in i); n15 = [z for z in i if z[1] not in NOYARD]
        return dict(affected_days=len(i), covered=int(c), pct=round(100 * c / len(i), 1), affected_15_sessions=len(n15), covered_15_sessions=int(sum(core[z] == 1 for z in n15)), could_not_tell=bool(c / len(i) < .5))
    P_ = R[R.strict == 0]; k2 = set(map(tuple, R[R.strict == 1][["account", "date", "setup"]].values)); st1 = R[R.strict == 1]; keep = [t not in k2 for t in map(tuple, P_[["account", "date", "setup"]].values)]; Q1 = pd.concat([P_[keep], st1])
    B, kn = b1(P_); B1s, kn1 = b1(Q1); zc, tc = t2(P_, kn, CORE); ea = P_[P_.version.isin(["S1-", "S2-", "S3-"])].groupby(["account", "date", "setup"]).changed.max() > 0; z_e, te = t2(P_, ea, ["R0", "S1-", "S2-", "S3-"])
    fullc = P_[P_.version.isin(CORE)].groupby(["account", "date", "setup"]).covered.min() == 1; _, tf = t2(P_, kn & fullc.reindex(kn.index), CORE); gx = pd.Series(kn.index.get_level_values(0) == "gen", kn.index); _, tA = t2(P_, kn & ~gx, CORE); _, tG = t2(P_, kn & gx, CORE); _, ts = t2(Q1, kn1, CORE)
    sl = lambda Q: {v: dict(days_changed=int((w.changed == 1).sum()), lots_removed=int(w.n_removed.sum()), signals_released_and_admitted=int(w.n_added.sum()), of_them_no_yardstick=int(w.n_added_no_yard.sum()), released_masked=int(w.n_released_masked.sum()), released_no_trade=int(w.n_released_notrade.sum()), released_repeat=int(w.n_released_repeat.sum()), days_uncovered=int((w.covered == 0).sum())) for v, w in Q.groupby("version")}
    bp = lambda b: b["knife"][2] <= 10
    un = X[(X.change == "added") & X.version.isin(CORE) & (X.source == "none")].drop_duplicates(["account", "signal_id"]).note.str.replace("unknown mask;", "").value_counts().to_dict()
    res = dict(note="Educational only - not financial advice", source="Live paper 12-02..12-24, LR8 costs; added trades are offline Yardstick R", fidelity=fid, B1=B, B1_met=bp(B), T2=tc, T2_fully_covered_days=tf, T2_earlier_side_Live_only=te, T2_testing_A_H=tA, T2_generator=tG, coverage=cov(P_), first_refusals_by_class=fc, uncovered_core_signals_why=un, per_version=sl(P_),
               no_unknown_mask_added=dict(B1=B1s["knife"], B1_met=bp(B1s), later_any=B1s["later_any"], T2=ts, coverage=cov(Q1)), S5_marks=dict(rows=len(L), no_trade_match=miss, dropped_already_closed=int((~L.still).sum())), configs=dict(planned=9, added=["S5", "no-unknown mask"], total=11))
    (O / "results.json").write_text(json.dumps(res, indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v)))
    for Q, kk, nm in ((P_, kn, "days.csv.gz"), (st1, kn1, "days_nounknown.csv.gz")):
        Q = Q.copy(); Q["knife"] = [int(kk[t]) for t in map(tuple, Q[["account", "date", "setup"]].values)]; Q.drop(columns=["strict"]).round(4).to_csv(O / nm, index=False)
    X.to_csv(O / "changed_lots.csv", index=False); print(json.dumps(res, indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v)))
    return R, X
if __name__ == "__main__": main()
