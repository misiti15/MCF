"""SKEPTIC 2: meaning and power checks. POST HOC sensitivities on T2 only (counted, never a finding) + concentration / market-bet checks on
already reported day values. b for every T2 variant is refitted on the same control pairs where they exist; threshold variants reuse the primary b.
Educational only - not financial advice"""
import numpy as np, pandas as pd, lib, t23_run as T
R = []
def ci(n, v, **k):
    v = pd.Series(v).dropna(); r = lib.stats(v); d = v.index.str[:10] >= "2026"; a, b = lib.stats(v[~d]), lib.stats(v[d])
    R.append(dict(test=n, n=r["n"], mean=r["mean"], t=r["t"], lo=round(r["mean"] - 1.98 * r["se"], 1), hi=round(r["mean"] + 1.98 * r["se"], 1), med=round(v.median(), 1), pos=round((v > 0).mean(), 2),
        wo1=r["wo1"], wo2=r["wo2"], share=r["best_share"], FIT=a["mean"], FIT_t=a["t"], TEST=b["mean"], TEST_t=b["t"], wo0409=round(v[v.index.str[:10] != "2025-04-09"].mean(), 2), **k))
def sp(t, w="eq", within="beta", nq=5, beta=1.):
    q = lib.fifth(t, "F1", within) if nq == 5 else np.ceil(t.groupby(["day", t.groupby("day").beta.transform(lambda g: np.ceil(g.rank(method="first") / len(g) * 5))]).F1.rank(pct=True, method="first") * nq)
    y = t.s * t.hc; W = pd.Series(1., t.index) if w == "eq" else np.sqrt(t.adv) if w == "sqrt" else t.adv
    m = ((y * W).groupby([t.day, q]).sum() / W.groupby([t.day, q]).sum()).unstack(); g = t.groupby("day")
    return pd.DataFrame(dict(raw=m[float(nq)] - m[1.], x=g.s.first() * g.spyc.first()))
def noskip(t):
    """Entry at the open of bar k+1 instead of k+2 (SPY and stocks)."""
    L = []
    for (c, k), g in t.groupby(["cal", "k"]):
        z = lib.day(c); o = z["o"]; e0 = pd.Series(o[:, k + 1], z["sym"]); g = g.copy(); a = e0.reindex(g.sym).to_numpy(); sx = e0["SPY"]
        g["rc"] = (((1 + g.rc / 1e4) * g.px / a - 1) * 1e4).clip(-2000, 2000); g["spyc"] = ((1 + g.spyc / 1e4) * g.spy_px / sx - 1) * 1e4; g["hc"] = g.rc - g.beta * g.spyc; L.append(g)
    t = pd.concat(L); return t[t.hc.notna()]
def thresholds(cfg, grp):
    H = lib.Hist(); out = {c: [] for c in cfg}
    for d in lib.days():
        z = lib.day(d); _, m = lib.spy_m(z)
        for A, B in cfg:
            for k in range(lib.K0, lib.K1 + 1):
                j, x = lib.extreme(m, k); D = np.sign(x)
                if abs(x) >= A and m[k] * D <= -B and m[k - 1] * D > -B:
                    t = lib.table(d, z, H, k, j, x); out[A, B].append(t[t.sym.map(grp) == "common"]); break
        H.add(d, z)
    return {c: pd.concat(v, ignore_index=True) for c, v in out.items()}
def main():
    E, C = T.load("ev"), T.load("ct"); E, C = E[E.grp == "common"], C[C.grp == "common"]
    e0, c0 = sp(E), sp(C); b0 = T.slope(c0); base = T.adj(e0, c0)[0]; ci("T2 primary adj (reproduction)", base.adj)
    def go(n, e, c): a, b = T.adj(e, c); ci("PH " + n, a.adj, b=round(b, 3)); R[-1]["raw"] = round(a.raw.mean(), 2)
    go("sqrt-$volume weight", sp(E, "sqrt"), sp(C, "sqrt")); go("$volume weight", sp(E, "adv"), sp(C, "adv"))
    go("adv >= $100M", sp(E[E.adv >= 1e8]), sp(C[C.adv >= 1e8])); go("no skipped bar", sp(noskip(E)), sp(noskip(C)))
    go("plain fifths", sp(E, within=None), sp(C, within=None)); go("top/bottom 5%", sp(E, nq=20), sp(C, nq=20))
    G, _ = lib.groups()
    for (A, B), t in thresholds([(.15, .03), (.30, .05), (.20, .15)], G).items(): e = sp(t); ci(f"PH thresholds {A}/{B}", e.raw - b0 * e.x, b=round(b0, 3)); R[-1]["raw"] = round(e.raw.mean(), 2)
    S = E.groupby("day").s.first() * E.groupby("day").spyc.first(); ci("SPY s x ret to 15:55", S); ci("SPY without April 2025", S[S.index.str[:7] != "2025-04"])
    o = pd.read_csv(lib.RES + "/t5_oos_days.csv").set_index("d"); V = pd.read_csv(lib.RES + "/t4_event_days.csv").set_index("day"); P = pd.read_csv(lib.RES + "/t4_control_pairs.csv")
    for r in ("F1|1|out|c|with", "F2|5|out|c|with"):
        ci(r + " net", o[r]); ci(r + " minus all stocks", o[r] - o.ALL); num = P.select_dtypes("number").groupby(P.event).mean()
        ci(r + " event-ctrl", (V[r] - num[r]).dropna()); ci(r + " event-ctrl, after all-stock mean", ((V[r] - V["univ|" + r]) - (num[r] - num["univ|" + r])).dropna())
        x = o.SPY; f = np.polyfit(x, o[r], 1); R[-1]["b"] = round(np.corrcoef(x, o[r])[0, 1], 3); print(r, "on SPY: slope", f.round(2))
    ci("all-stock net event-ctrl", (V["univ|F1|1|out|c|with"] - num["univ|F1|1|out|c|with"]).dropna())
    a, b = base.adj[base.index < "2026"], base.adj[base.index >= "2026"]; print("T2 FIT-TEST gap", round(a.mean() - b.mean(), 1), "t", round((a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b)), 2))
    t = E.copy(); t["q"] = lib.fifth(t, "F1"); t = t[t.q.isin([1, 5])]
    for h in (True, False): t["c"] = lib.cost_bp(t, np.where(t.q == 5, t.s, -t.s), h); m = t.groupby(["day", "q"]).c.mean().unstack(); print("both-leg cost bp, SPY hedge" if h else "both-leg cost bp, stocks only", round(m.sum(axis=1).mean(), 1))
    L = pd.read_csv(lib.RES + "/live_t6_days.csv").set_index("day"); L["spy_up"] = (S * E.groupby("day").s.first()).reindex(L.index); print(L[["s", "with_mean", "with_size", "against_mean", "spy_up"]].round(3).to_string())
    pd.DataFrame(R).to_csv(lib.RES + "/sk2_meaning.csv", index=False); print(pd.DataFrame(R).to_string())
if __name__ == "__main__": pd.set_option("display.width", 300); main()
