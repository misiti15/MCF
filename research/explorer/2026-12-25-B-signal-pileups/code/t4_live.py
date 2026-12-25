"""B12 Live section: piles of >= 20 names in a rolling 5 minutes from one setup, SPY's next 60 minutes, and the pile lots' R. Description only. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib
SRC = "/home/user/MCF/research/explorer/2026-12-24-A-seat-use/data/"; OUT = "../results/t4_"; NAMES, WIN, OFF = 20, 300, {"2026-11-27", "2026-12-24"}
PER = {"all": ("2026-10-06", "2026-12-23"), "10-06..11-11": ("2026-10-06", "2026-11-11"), "11-12..11-20 LR8 booked": ("2026-11-12", "2026-11-22"), "11-23..12-01 burst brake": ("2026-11-23", "2026-12-01"), "12-02..12-23 ARENA": ("2026-12-02", "2026-12-23")}
K = ["setup", "side", "date"]

def sec(c): t = pd.to_datetime(c); return (t.dt.hour * 3600 + t.dt.minute * 60 + t.dt.second).to_numpy()
def once(t):
    """same setup, symbol, side, day in DIFFERENT accounts within 5 minutes = one signal (R averaged); a later re-entry stays its own lot"""
    t = t.sort_values(K + ["symbol", "sec"]).reset_index(drop=True); g = np.zeros(len(t), int); n = -1; prev = None; acc = set(); t0 = 0
    for i, (k, s, a) in enumerate(zip(zip(t.setup, t.side, t.date, t.symbol), t.sec, t.account)):
        if k != prev or s - t0 > WIN or a in acc: n += 1; prev, t0, acc = k, s, set()
        acc.add(a); g[i] = n
    r = t.groupby(g).r.mean(); u = t.groupby(g).first(); u["r"] = r; return u.reset_index(drop=True), len(t) - len(u)
def scan(sym, s):
    """(second the 20th distinct name inside 5 minutes arrives or None, mask of rows inside any such window, most names in a window); s sorted"""
    m = np.zeros(len(s), bool); first, top, a = None, 0, 0
    for b in range(len(s)):
        while s[b] - s[a] >= WIN: a += 1
        n = len(set(sym[a:b + 1])); top = max(top, n)
        if n >= NAMES: m[a:b + 1] = True; first = s[b] if first is None else first
    return first, m, top
def piles(x):
    """one row per setup-side-day with a pile + a `pile` flag on every row"""
    x = x.sort_values(K + ["sec"], kind="stable").reset_index(drop=True); f = np.zeros(len(x), bool); out = []
    for k, i in x.groupby(K).indices.items():
        if len(i) < NAMES: continue
        a, m, top = scan(x.symbol.to_numpy()[i], x.sec.to_numpy()[i]); f[i] = m
        if a is not None: out.append((*k, a, top, int(m.sum())))
    P = pd.DataFrame(out, columns=K + ["at", "names", "rows"]); P["minute"] = np.ceil(P["at"] / 60).astype(int); P["late"] = P.minute > lib.LASTPILE
    P["spy60"] = P.side * lib.fwd(P.date, P.minute, 60); return x.assign(pile=f), P       # first full minute after the 20th name + 2 minutes -> 60 minutes on (15:55 at the latest)
def ols(y, X, d):
    """least squares with day-clustered errors: coefficients, t, R2"""
    X = np.column_stack([np.ones(len(y)), X]); B = np.linalg.pinv(X.T @ X); b = B @ X.T @ y; e = y - X @ b; u = pd.DataFrame(X * e[:, None]).groupby(np.asarray(d)).sum().to_numpy(); D = len(u)
    V = B @ u.T @ u @ B * D / (D - 1) if D > 1 else np.full_like(B, np.nan); return b, b / np.sqrt(np.diag(V)), 1 - (e ** 2).sum() / ((y - y.mean()) ** 2).sum(), D
def cut(x, p): a, b = PER[p]; return x[x.date.between(a, b)].reset_index(drop=True)

def spytab(P, tag, side=True):
    F = P.sort_values(["at", "names"], ascending=[True, False]).drop_duplicates(["date", "side"]); rows = []
    for p in PER:
        for nm, q in (("both", [1, -1]), ("long", [1]), ("short", [-1])) if side and p == "all" else (("both", [1, -1]),):
            c, f = cut(P, p), cut(F, p); c, f = c[c.side.isin(q)], f[f.side.isin(q)]; g = f[~f.late]; r = dict(source=tag, period=p, side=nm, setup_piles=len(c), setups=c.setup.nunique(), days_with_pile=c.date.nunique(), first_per_day_side=len(f), too_late=int(f.late.sum()), scored=len(g))
            rows.append(r | (lib.day_mean(g.spy60, g.date) if g.date.nunique() > 2 else {})| dict(went_their_way=(g.spy60 > 0).mean()))
    return pd.DataFrame(rows), F
def lots(x, P, tag):
    rows = []
    for p in PER:
        a = cut(x, p); q = cut(P, p); keys = set(zip(q.setup, q.side)); a = a[np.array([k in keys for k in zip(a.setup, a.side)], bool)]
        if not a.pile.any(): continue
        y, z = a.r.to_numpy(), a.pile.to_numpy(float); b, t, _, _ = ols(y, z[:, None], a.date); w = a.groupby(["setup", "side"]); d = a.assign(y=y - w.r.transform("mean"), z=z - w.pile.transform("mean"))
        fb, ft, _, _ = ols(d.y.to_numpy(), d.z.to_numpy()[:, None], d.date); n = lib.day_mean(a.r[a.pile], a.date[a.pile]); o = lib.day_mean(a.r[~a.pile], a.date[~a.pile])
        s = a.groupby(["setup", "side", "pile"]).r.mean().unstack().dropna()
        rows.append(dict(source=tag, period=p, setups=len(keys), pile_lots=n["n"], pile_days=n["days"], pile_avgR=n["mean"], pile_t=n["t"], pile_wo_best=n["wo_best"], pile_best_day=n["best_day"], pile_best_share=n["best_share"], pile_totR=a.r[a.pile].sum(), other_lots=o["n"], other_days=o["days"], other_avgR=o["mean"], other_t=o["t"], other_wo_best=o["wo_best"], diff=b[1], diff_t=t[1], diff_within_setup=fb[1], diff_within_t=ft[1], setups_both=len(s), setups_pile_better=int((s[True] > s[False]).sum())))
    return pd.DataFrame(rows)
def slope(L, tag):
    """R on SPY's signed move, per 10 bp. pile = one row per pile (its lots' average R); lot = every pile lot"""
    rows = []; J = L.groupby(K).agg(r=("r", "mean"), spy60=("spy60", "first"), own60=("own60", "mean")).reset_index()
    for p in PER:
        for unit, x in (("lot", cut(L, p)), ("pile", cut(J, p))):
            for v in ("spy60", "own60") if p == "all" else ("spy60",):
                if x.date.nunique() < 4: continue
                b, t, r2, D = ols(x.r.to_numpy(), x[v].to_numpy()[:, None] / 10, x.date); c = [ols(k.r.to_numpy(), k[v].to_numpy()[:, None] / 10, k.date)[0][1] for k in (x[x.date != d] for d in x.date.unique())]
                rows.append(dict(source=tag, period=p, unit=unit, spy_move="60 min from pile + 2 min" if v == "spy60" else "60 min from each lot's own entry (extra)", n=len(x), days=D, avgR=x.r.mean(), avg_spy_bp=x[v].mean(), R_per_10bp=b[1], slope_t=t[1], R2=r2, avgR_if_spy_flat=b[0], flat_t=t[0], slope_drop1day_min=min(c), slope_drop1day_max=max(c)))
    return pd.DataFrame(rows)

def main():
    T = pd.read_csv(SRC + "trades.csv.gz"); S = pd.read_csv(SRC + "signals_arena.csv.gz", low_memory=False); T, S = T[~T.date.isin(OFF)], S[~S.date.isin(OFF)]; T["sec"], S["sec"] = sec(T.entry_time), sec(S.ts); A, B, C, D = [], [], [], []
    for grave in (False, True):
        lab = "Graveyard: " if grave else ""; t, dup = once(T[(T.account == "graveyard") == grave]); s = S[(S.account == "graveyard") == grave]; print(lab, "lots", len(t), "cross-account copies merged", dup, "avg R", round(t.r.mean(), 4), "days", t.date.nunique())
        x, P = piles(t); a, F = spytab(P, lab + "opened lots", not grave); A.append(a); B.append(lots(x, P, lab + "opened lots")); P["graveyard"] = grave; P["def"] = "opened"; P["first_of_day_side"] = P.index.isin(F.index); D.append(P)
        if grave: continue
        L = x[x.pile].merge(P[K + ["spy60", "late"]], on=K); L = L[~L.late].reset_index(drop=True); m = np.ceil(L.sec / 60).astype(int); L["own60"] = L.side * lib.fwd(L.date, m, 60, delay=0); C.append(slope(L, "opened lots"))
        tw = x.sort_values("sec").assign(b=lambda q: q.sec // 60).drop_duplicates(["symbol", "side", "date", "b"]).drop(columns="b").reset_index(drop=True); B.append(lots(tw, P, "opened lots, same stock + side + minute once across setups").head(1))
        u = pd.concat([s[K + ["symbol", "sec"]], t[t.date >= "2026-12-02"][K + ["symbol", "sec"]]]); _, PS = piles(u); a, F = spytab(PS, "opened or signalled (12-02 on)", False); A.append(a[a.period.str.contains("ARENA")])
        PS["graveyard"] = False; PS["def"] = "opened or signalled"; PS["first_of_day_side"] = PS.index.isin(F.index); D.append(PS)
        w = x[x.date >= "2026-12-02"].drop(columns="pile"); pin = PS.set_index(K); f = np.zeros(len(w), bool); us = u.sort_values("sec")       # lots opened inside a signalled pile
        ug = {k: g for k, g in us.groupby(K)}; w = w.reset_index(drop=True)
        for k, i in w.groupby(K).indices.items():
            if k in pin.index: g = ug[k]; q = scan(g.symbol.to_numpy(), g.sec.to_numpy())[1]; f[i] = np.isin(w.sec.to_numpy()[i], g.sec.to_numpy()[q])
        w["pile"] = f; b = lots(w, PS, "opened or signalled (12-02 on)"); B.append(b[b.period.str.contains("ARENA")])
        L = w[w.pile].merge(PS[K + ["spy60", "late"]], on=K); L = L[~L.late].reset_index(drop=True); L["own60"] = np.nan; q = slope(L.assign(own60=0.), "opened or signalled (12-02 on)"); C.append(q[q.period.str.contains("ARENA")])
    for n, l in (("spy", A), ("lots", B), ("slope", C), ("piles", D)):
        d = pd.concat(l, ignore_index=True); d.round(4).to_csv(f"{OUT}{n}.csv", index=False)
        if n != "piles": print(f"\n{n}\n", d.round(3).T.to_string())
    Q = pd.concat(D); Q = Q[(Q["def"] == "opened") & ~Q.graveyard]; print(Q.groupby(["setup", "side"]).agg(n=("at", "size"), spy=("spy60", "mean")).sort_values("n", ascending=False).head(12)); print(Q[Q.first_of_day_side & ~Q.late].sort_values("spy60")[["date", "side", "setup", "minute", "names", "spy60"]].to_string())
if __name__ == "__main__": main()
