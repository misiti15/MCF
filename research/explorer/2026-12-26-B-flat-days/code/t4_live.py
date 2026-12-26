"""B14 Part 4: Live lots by SPY tape at entry (quiet / mixed / loud). DESCRIPTION ONLY: no gate, no verdict, never a live filter.
Source = Live journals (run_id 1), Testing A-H + Setup Generator, no Graveyard. R = LR8 for every row. Lot = one per setup, side, symbol, day and 5 minutes across accounts (B13 t4_live.once, with side added to the key).
Tape = the label of the latest slot c <= the entry minute (bars closed by c, so known before entry); entries before 10:30 have no label ('before 10:30'); after 14:30 the 14:30 label stays.
Env B14_DATA (sig_new.npz), B14_LIVE = folder with <account>/journal.db. Educational only - not financial advice."""
import os, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd, lib
sys.path.insert(0, str(lib.HERE.parents[2]))
from mcf.config import load_config
from mcf.costs import cost_r_lr8
J = Path(os.environ["B14_LIVE"]); AC = "primary testing testing2 explore1 livelab testingd testinge testingf gen".split(); A, Z = "2026-10-06", "2026-12-23"
PER = {"all": (A, Z), "before ARENA (to 12-01)": (A, "2026-12-01"), "ARENA (from 12-04)": ("2026-12-02", Z), "10-06..11-11 pre LR8 booking": (A, "2026-11-11"), "11-12..11-20 LR8 booked": ("2026-11-12", "2026-11-22"), "11-23..12-01 burst brake": ("2026-11-23", "2026-12-01"), "all without 11-25 (post hoc)": (A, Z)}
BIG = list(PER)[:3] + ["all without 11-25 (post hoc)"]          # 11-25 = 2,278 lots, -1,202R, nearly all on the loud label
FAM = [("GEN-", "GEN"), ("heat_fade", "heat_fade"), ("L3", "L3"), ("CWT", "CWT"), ("RW", "RW")]; LAB = ["before 10:30", "quiet", "mixed", "loud"]
def fam(s): return next((f for p, f in FAM if s.startswith(p)), "others")
def once(t):
    """copies of one signal in DIFFERENT accounts within 5 minutes = one lot, R averaged (B13 method + side)"""
    t = t.sort_values(["setup", "side", "date", "symbol", "sec"]).reset_index(drop=True); g = np.zeros(len(t), int); n = -1; prev = None; acc = set(); t0 = 0
    for i, (k, s, a) in enumerate(zip(zip(t.setup, t.side, t.date, t.symbol), t.sec, t.account)):
        if k != prev or s - t0 > 300 or a in acc: n += 1; prev, t0, acc = k, s, set()
        acc.add(a); g[i] = n
    u = t.groupby(g).first(); m = t.groupby(g)[["r", "gross"]].mean(); u["r"], u["gross"] = m.r, m.gross; return u.reset_index(drop=True)
def stats(x):
    """avg = per trade; t_avg = its day-clustered t; eq_day = mean of day averages, day_t = its t; best day = largest day total"""
    g = x.groupby("date").r.agg(["sum", "size", "mean"]); T, N = g["sum"], g["size"]; k = len(g); a = T.sum() / N.sum(); o = T.sort_values(ascending=False).index; w = lambda j: (T.sum() - T[o[:j]].sum()) / (N.sum() - N[o[:j]].sum()) if k > j else np.nan
    e = T - a * N; se = np.sqrt((e ** 2).sum() * k / (k - 1)) / N.sum() if k > 2 else np.nan; m, t, _ = lib.tstat(g["mean"]) if k > 2 else (g["mean"].mean(), np.nan, k)
    return dict(n=len(x), days=k, setups=x.setup.nunique(), avg=a, t_avg=a / se, eq_day=m, day_t=t, wo_best=w(1), wo_top2=w(2), best_share=round(T.max() / T.sum(), 3) if T.sum() > 0 else "n/a", best_day=o[0], total=T.sum(), gross=x.gross.mean(), cost=(x.gross - x.r).mean())
def within(x, cell, floor=None, B=4000):
    """quiet minus loud inside each cell (setup, or setup x slot). floor None: weight nq*nl/(nq+nl) (cell fixed effects); floor (n, days): equal weight per setup reaching it on both sides. Range = sessions redrawn together"""
    a = x[x.tape.isin(["quiet", "loud"])]; c = a.groupby(cell).ngroup().to_numpy(); q = (a.tape == "quiet").to_numpy().astype(int); u, d = np.unique(a.date, return_inverse=True); K = c.max() + 1 if len(a) else 0
    ds = [a[(q == s)].groupby(c[q == s]).date.nunique().reindex(range(K), fill_value=0).to_numpy() for s in (0, 1)]; n = np.array([np.bincount(c[q == s], minlength=K) for s in (0, 1)])
    ok = (n > 0).all(0) if floor is None else ((n >= floor[0]).all(0) & (np.array(ds) >= floor[1]).all(0)); o = dict(cells=int(ok.sum()))
    if ok.sum() < 2: return o
    m = ok[c]; f = (q[m], d[m], (np.cumsum(ok) - 1)[c[m]]); S = np.zeros((3, 2, len(u), ok.sum())); [np.add.at(S[j], f, v) for j, v in enumerate((a.r.to_numpy()[m], a.gross.to_numpy()[m], np.ones(m.sum())))]
    W = np.vstack([np.ones(len(u)), np.random.default_rng(1).multinomial(len(u), np.ones(len(u)) / len(u), size=B)]); N = [W @ S[2, s] for s in (0, 1)]; o |= dict(n_quiet=int(n[1, ok].sum()), n_loud=int(n[0, ok].sum()), days_quiet=len(np.unique(d[m][q[m] == 1])), days_loud=len(np.unique(d[m][q[m] == 0])))
    with np.errstate(all="ignore"):
        w = N[0] * N[1] / (N[0] + N[1]) if floor is None else ((N[0] > 0) & (N[1] > 0)).astype(float); w = np.nan_to_num(w)
        for j, nm in enumerate(("net", "gross")):
            D = np.nan_to_num((W @ S[j, 1]) / N[1] - (W @ S[j, 0]) / N[0]); v = (w * D).sum(1) / w.sum(1); lo, hi = np.nanpercentile(v[1:], [2.5, 97.5]); o |= {f"diff_{nm}": v[0], f"lo_{nm}": lo, f"hi_{nm}": hi}
            if j == 0:
                o["cells_quiet_better"] = int((D[0] > 0).sum()); L = []
                for i in range(len(u)):                                   # one session left out
                    M = S[:, :, np.arange(len(u)) != i].sum(2); y = M[2, 0] * M[2, 1] / M[2].sum(0) if floor is None else ((M[2] > 0).all(0)).astype(float); y = np.nan_to_num(y); L.append((y * np.nan_to_num(M[0, 1] / M[2, 1] - M[0, 0] / M[2, 0])).sum() / y.sum())
                o["drop1day_min"], o["drop1day_max"] = min(L), max(L)
    return o
def load():
    P = []; cfg = load_config()
    for a in AC:
        con = sqlite3.connect(f"file:{J}/{a}/journal.db?mode=ro", uri=True); q = pd.read_sql("select * from trades where run_id=1 and exit_time is not null", con); con.close()
        q["date"] = q.date.str[:10]; q = q[q.date.between(A, Z)].reset_index(drop=True); q["r"] = cost_r_lr8(q, cfg).astype(float); q["account"] = a; P.append(q)
    t = pd.concat(P, ignore_index=True).rename(columns={"strategy": "setup"}); risk = (t.entry - t.stop).abs() * t.shares.abs(); t["gross"] = pd.to_numeric(t.pnl) / risk
    e = pd.to_datetime(t.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York"); assert (e.dt.strftime("%Y-%m-%d") == t.date).all(); t["sec"] = e.dt.hour * 3600 + e.dt.minute * 60 + e.dt.second; ok = t.r.notna() & np.isfinite(t.gross)
    print("rows", len(t), "| without R or risk, dropped", int((~ok).sum()), "| journal rows with no pnl_adj", int(t.pnl_adj.isna().sum()), "| R min / max", t.r.min(), t.r.max(), "| R < -3:", int((t.r < -3).sum())); return t[ok]
def main():
    t = load(); x = once(t); x["family"] = x.setup.map(fam); x["sd"] = np.where(x.side == 1, "long", "short"); z = np.load(lib.D / "sig_new.npz", allow_pickle=True); days, tp = z["days"], z["tape"]; pos = {d: i for i, d in enumerate(days)}
    print("account rows", len(t), "-> lots", len(x), "sessions", x.date.nunique(), "avg R", round(x.r.mean(), 4)); miss = ~x.date.isin(pos); dr = x[miss].groupby("date").agg(lots=("r", "size"), avg=("r", "mean"), total=("r", "sum")); dr["why"] = ["half day" if d not in ("2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16") else "excluded day (12-02/03/15/16)" for d in dr.index]; print("DROPPED", int(miss.sum()), "lots, avg R", round(x[miss].r.mean(), 4), "\n", dr.round(3).to_string()); dr.round(4).to_csv(lib.RES / "t4_dropped.csv")
    x = x[~miss].reset_index(drop=True); c0 = np.array([int(s[:2]) * 60 + int(s[3:]) for s in lib.SLOT]); k = np.searchsorted(c0, x.sec // 60, side="right") - 1; x["slot"] = np.where(k < 0, "none", np.array(lib.SLOT)[np.maximum(k, 0)]); v = tp[x.date.map(pos).to_numpy(), np.maximum(k, 0)]; assert (v[k >= 0] >= 0).all(); x["tape"] = np.where(k < 0, "before 10:30", np.array(["quiet", "mixed", "loud"])[v])
    w = (days >= A) & (days <= Z); q = tp[w]; print("sessions kept", x.date.nunique(), "of", int(w.sum()), "| slot shares quiet/mixed/loud", [round(float((q == j).mean()), 3) for j in (0, 1, 2)], "| before 12-01", [round(float((tp[w & (days <= '2026-12-01')] == j).mean()), 3) for j in (0, 1, 2)], "| from 12-04", [round(float((tp[w & (days > '2026-12-01')] == j).mean()), 3) for j in (0, 1, 2)], "| days with any quiet / any loud slot", int((q == 0).any(1).sum()), int((q == 2).any(1).sum()), "| after 15:00 on the 14:30 label:", int((x.sec >= 54000).sum()))
    R = []; M = []
    for p, (a, b) in PER.items():
        y = x[x.date.between(a, b)]; y = y[y.date != "2026-11-25"] if "without" in p else y
        for s in ("both", "long", "short"):
            for f in ["ALL", "heat_fade", "L3", "GEN", "CWT", "RW", "others"]:
                g = y if s == "both" else y[y.sd == s]; g = g if f == "ALL" else g[g.family == f]
                if f != "ALL" and p not in BIG: continue
                for l in LAB + ["any labelled"]:
                    h = g[g.tape != "before 10:30"] if l == "any labelled" else g[g.tape == l]
                    if len(h): R.append(dict(period=p, side=s, family=f, tape=l, **stats(h)))
                if p in BIG:
                    for lab, cell, fl in (("inside setup, all pairs", ["setup", "side"], None), ("setups with 20+ lots on 10+ days each side, equal weight", ["setup", "side"], (20, 10)), ("inside setup x slot (same clock)", ["setup", "side", "slot"], None)): M.append(dict(period=p, side=s, family=f, rule=lab, **within(g, cell, fl)))
    R, M = pd.DataFrame(R), pd.DataFrame(M); R.round(4).to_csv(lib.RES / "t4_groups.csv", index=False); M.round(4).to_csv(lib.RES / "t4_within.csv", index=False)
    S = [dict(setup=a, side=b, family=fam(a), tape=c, **stats(g)) for (a, b, c), g in x[x.tape.isin(["quiet", "loud"])].groupby(["setup", "sd", "tape"]) if len(g) >= 20 and g.date.nunique() >= 10]; S = pd.DataFrame(S); S.round(4).to_csv(lib.RES / "t4_setups.csv", index=False)
    C = [c for c in R.columns if c not in ("best_day",)]; print(R[C].round(3).to_string(index=False)); print("\nWITHIN\n", M.round(3).to_string(index=False)); x.to_pickle(Path(os.environ["B14_DATA"]).parent / "t4_x.pkl")
if __name__ == "__main__": main()
