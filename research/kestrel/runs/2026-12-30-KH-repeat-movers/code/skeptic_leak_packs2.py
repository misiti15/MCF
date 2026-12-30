# Educational only — not financial advice
"""Educational only — not financial advice

KH-04 skeptic LEAK, part 1b: is pack membership of on/off names (IVV, VOO ...) tied to TODAY's move or to trailing facts?
Uses SPY (always present) as the stand-in for the day's index move. Reduced pack data only; no outcome statistic of the study.
"""
import numpy as np, pandas as pd
S = "/home/user/kh04-scratch"
D = pd.read_parquet(f"{S}/skeptic_leak_daily_all.parquet")
st = pd.read_csv(f"{S}/sessions.csv")
D = D.merge(st[["session", "good", "tier"]], on="session")
spy = D[D.symbol == "SPY"].set_index("session")
spy_rng = ((spy.high - spy.low) / spy.close)
spy_tr14 = spy_rng.rolling(14).mean().shift()
ses = st.session.tolist()
pd.set_option("display.width", 250)
for sym in ["IVV", "VOO", "RSP", "SCHD", "DFAC", "QYLD", "SH", "VTI", "SPLG"]:
    x = D[D.symbol == sym].set_index("session")
    pres = pd.Series([s in x.index for s in ses], index=ses)
    if pres.sum() == 0:
        print(sym, "never"); continue
    a = pd.DataFrame({"pres": pres, "spy_rng": spy_rng.reindex(ses), "spy_atrpct": spy_tr14.reindex(ses)})
    # runs
    runs = (a.pres != a.pres.shift()).cumsum()
    rl = a.groupby(runs).agg(pres=("pres", "first"), n=("pres", "size"), start=("pres", lambda v: v.index[0]))
    print(sym, "present", int(pres.sum()), "of", len(ses), "| runs:", len(rl), "| median run len present", rl[rl.pres].n.median(), "absent", rl[~rl.pres].n.median())
    print("   SPY same-day range pct: present %.4f absent %.4f | SPY trailing14 range%%: present %.4f absent %.4f" % (
        a[a.pres].spy_rng.mean(), a[~a.pres].spy_rng.mean(), a[a.pres].spy_atrpct.mean(), a[~a.pres].spy_atrpct.mean()))
    print("   n_bars on present days: median", x.n_bars.median(), "min", x.n_bars.min(), " dv median %.0fM" % (x.dv.median() / 1e6))
    print(rl.head(12).to_string())
