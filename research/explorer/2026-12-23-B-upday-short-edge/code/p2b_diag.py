"""POST HOC diagnostics on the part 2b passes (no verdict changes). 2-year screen. Educational only - not financial advice."""
import sys, io, contextlib
from pathlib import Path
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(Path(__file__).parent / "p2b_factors.py").read(), str(Path(__file__).parent / "p2b_factors.py"), "exec"))
ETF = set("""AAPD AMZD ERY LABD METU MSTU MSTX PSQ QID RWM SCO SDOW SDS SOXS SPDN SPXS SPXU SQQQ TSLQ TZA UVXY VXX ZSL BITX BITO ETHA ETHU UNG BOIL BWET
FAZ SOXL TQQQ TNA UPRO SSO QLD SPXL UDOW FAS LABU TSLL NVDL NVDX NVDU AMDL SNDQ SNDU SNXX TSLG INTW MULL MUU KOLD DUST JDST NUGT JNUG DRIP GUSH ERX YANG YINN TMV TBT TMF UCO AGQ
SARK TECS TECL SRTY DRV DXD SH TWM CONL NVD NVDQ NVDD PLTD PLTU SMCX SMCL AMZU GGLL GGLS MSFU MSFD AAPU""".split())
INV = set("""AAPD AMZD ERY LABD PSQ QID RWM SCO SDOW SDS SOXS SPDN SPXS SPXU SQQQ TSLQ TZA UVXY VXX ZSL FAZ SNDQ KOLD DUST JDST DRIP YANG TMV TBT
SARK TECS SRTY DRV DXD SH TWM NVD NVDQ NVDD PLTD GGLS MSFD""".split())
S = P.sym_names[P.sym_codes[idx]].astype(str)
lvetf, inv = np.isin(S, list(ETF | INV)), np.isin(S, list(INV))
print("in panel lev/inv:", sorted(set(S[lvetf])), "\ninverse:", sorted(set(S[inv])))
v = F["atr_d_pct"]; q1, q2 = np.nanquantile(v[fit], [1/3, 2/3]); lo, hi = v <= q1, v > q2
out = []
def add(name, geom, x, a, b, base):
    for nm, sel in (("up_FIT", up & fit), ("up_VALID", up & ~fit), ("flat_FIT", fit & (P.daytype[day] == "flat")), ("flat_VALID", ~fit & (P.daytype[day] == "flat")),
                    ("down_FIT", fit & (P.daytype[day] == "down")), ("down_VALID", ~fit & (P.daytype[day] == "down"))):
        r = paired(x, a, b, sel & base); out.append(dict(test=name, exit=geom, window=nm, **r))
for geom in ("t1s1", "hold"):
    R = P.r(geom, idx); ex = R - P.control(geom, idx); allr = np.ones(len(idx), bool)
    add("atr top-bottom, all names", geom, ex, hi, lo, allr)
    add("atr top-bottom, no lev/inverse ETFs", geom, ex, hi, lo, ~lvetf)
    un = sec == "unmapped"
    add("unmapped vs rest, all", geom, ex, un, ~un, allr)
    add("unmapped vs rest, no inverse/lev ETFs", geom, ex, un, ~un, ~lvetf)
    add("inverse ETFs vs rest", geom, ex, inv, ~inv, allr)
    add("late vs early, raw R", geom, R, tb == "14:00-15:00", tb == "10:00-11:00", allr)
    for n, k in (("atr bottom", lo), ("atr middle", ~lo & ~hi), ("atr top", hi), ("atr top no lev/inv ETF", hi & ~lvetf), ("inverse ETFs", inv), ("unmapped no lev/inv ETF", un & ~lvetf)):
        s = k & up & np.isfinite(R); st = R[s] <= -1
        a = k & np.isfinite(R)
        if geom == "t1s1":
            print(f"{geom} {n:26s} up-day: stop rate {st.mean():.3f}, cost on a stopped trade {(-1 - R[s][st]).mean():.3f}R", end=" | ")
        u, w = stats(R[s], day[s]), stats(R[a], day[a])
        f = lambda z: " ".join(f"{q}={z[q]:.3f}" if z[q] is not None else f"{q}=n/a" for q in ("n", "avg", "t", "wo_best", "best_share"))
        print(geom, n, "UP", f(u), "| ALL", f(w))
# widest look for a positive cell: atr tercile x time bucket x sector, up days
o = pd.DataFrame(out).round(4); o.to_csv(OUT / "p2b_diag_posthoc.csv", index=False)
print(o[["test", "exit", "window", "days", "diff", "t"]].to_string())
