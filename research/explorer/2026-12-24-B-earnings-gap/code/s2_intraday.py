"""Step 2, per event day: raw 1-minute bars 09:30-15:59 for that day's candidates + SPY, and the first-15-minute volume of the 20 earlier sessions
(split-adjusted 15-minute bars, event day included so relvol is on one basis). Half days skipped.
Common stocks only (type filter by name / listing venue). Relvol is fetched first; minute bars are kept for |gap| >= 4.5% with relvol >= 3 and for a seeded 25% sample
of the quieter ones (the C1 control). One npz per day: sym, o h l c v [n x 390]
(NaN / 0 = no print), rv15 (first-15-min volume / mean of the 20 earlier sessions; NaN unless all 20 have a daily session), nb (sessions with a first-15 print).
Usage: EG_DATA=<dir> python s2_intraday.py [dead | fix]. Educational only - not financial advice."""
import os, re, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np, pandas as pd, net
D = os.environ["EG_DATA"]; X = "_dead" if "dead" in sys.argv else "_fix" if "fix" in sys.argv else ""
RX = re.compile(r"\bETFs?\b|\bETNs?\b|\bETPs?\b|\bFunds?\b|ProShares|Direxion|iShares|SPDR|Tradr|GraniteShares|T-Rex|YieldMax|Vanguard|VanEck|Grayscale|WisdomTree|Invesco|Roundhill|Defiance|KraneShares|Leverage Shares|REX Shares|Bitwise|VelocityShares|\biPath\b|MicroSectors|Daily (Bull|Bear|Target|Long|Short)|\b[123](\.\d+)?X\b|Notes? due|\bWarrants?\b|\bRights$|\bUnits?, each|Equity Units|Corporate Units|Preferred|Depositary Shares.*(Perpetual|Series)|\bIndex\b|Bitcoin Trust|Ethereum Trust|Exchange Traded Notes|Sprott Physical", re.I)
KEEP = set("IVZ IVR WT PATH AMX BBD CIB".split())          # real companies the words above would drop
REUSED = set("""AAAP ACOR ARIA ATC BITA BLOX CAPA CIR COOL CSRA DICE EGLE EMES EV EYES FB FEAC FLXN INFO INOV INT INVN KEM LMNX MIC NFX ONTX SDC SEMG SIX SPAQ SPLS SSS
STRN TRIL ULTI UN USG WR XONE""".split())                  # companies whose ticker now belongs to a fund (FB = Meta until 2022)
OLDRX = r"iPath|Invesco|WisdomTree|Preferred|\bETFs?\b|\bETNs?\b|\bFunds?\b|ProShares|Direxion|iShares|SPDR|Tradr|GraniteShares|T-Rex|YieldMax|Vanguard|VanEck|Grayscale|Roundhill|Defiance|KraneShares|Leverage Shares|REX Shares|Bitwise|Daily (Bull|Bear|Target|Long|Short)|Depositary Shares.*(Perpetual|Series)"
def common(e):
    """False for ETFs, notes, warrants, units, preferreds; blank-named dead tickers stay unless they sat on ARCA / BATS (nearly all funds)."""
    if e.sym in KEEP or (e.sym in REUSED and e.day < "2024-06-01"): return True
    n = str(e["name"] or ""); return not RX.search(n) and not (n.strip() == "" and e.exchange in ("ARCA", "BATS"))
def utc(day, hm): return pd.Timestamp(f"{day} {hm}", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
PO = ThreadPoolExecutor(24)
def job(a):
    day, syms, prev = a; f = f"{D}/day{X}/{day}.npz"
    if os.path.exists(f): return day, 0
    al = list(syms); t0 = pd.Timestamp(utc(day, "09:30")).value // 60_000_000_000
    want = {utc(d, "09:30"): j for j, d in enumerate(list(prev) + [day])}; B = np.zeros((len(al), 21)); q = {}
    for r in PO.map(lambda i: net.pages("bars", al[i:i + 11], utc(prev[0], "09:30"), utc(day, "09:30"), timeframe="15Min", adjustment="split"), range(0, len(al), 11)): q.update(r)
    for i, s in enumerate(al):
        for b in q.get(s, []):
            if b["t"] in want: B[i, want[b["t"]]] = b["v"]
    base = B[:, :20].mean(1); rv = np.where(base > 0, B[:, 20] / np.where(base > 0, base, 1), np.nan)
    keep = (rv >= 3) | ((rv < 3) & (np.random.default_rng(int(day.replace("-", ""))).random(len(al)) < .25))
    al = [s for s, k in zip(al, keep) if k] + ["SPY"]; B = np.r_[B[keep], np.zeros((1, 21))]; rv = np.r_[rv[keep], np.nan]; q = {}
    for r in PO.map(lambda i: net.pages("bars", al[i:i + 25], utc(day, "09:30"), utc(day, "15:59"), timeframe="1Min", adjustment="raw"), range(0, len(al), 25)): q.update(r)
    n = len(al); P = {k: np.full((n, 390), np.nan) for k in "ohlc"}; V = np.zeros((n, 390))
    for i, s in enumerate(al):
        for b in q.get(s, []):
            m = pd.Timestamp(b["t"]).value // 60_000_000_000 - t0
            if 0 <= m < 390:
                for k in "ohlc": P[k][i, m] = b[k]
                V[i, m] = b["v"]
    np.savez_compressed(f + ".tmp.npz", sym=np.array(al), v=V.astype("f4"), rv15=rv, nb=(B[:, :20] > 0).sum(1), v15=B[:, 20], **{k: P[k].astype("f4") for k in "ohlc"}); os.rename(f + ".tmp.npz", f); return day, n
def batch(b):
    with ThreadPoolExecutor(8) as ex: return list(ex.map(job, b))
if __name__ == "__main__":
    if X == "_fix":                                         # rows the corrected name filter lets back in (plan critique, before scoring)
        C = pd.read_parquet(D + "/cand.parquet"); ref = C[[common(e) for _, e in C.iterrows()]]
        old = re.compile(OLDRX, re.I); ref[[bool(old.search(str(n))) for n in ref["name"]]].to_parquet(D + "/cand_fix.parquet")
    os.makedirs(D + "/day" + X, exist_ok=True); c = pd.read_parquet(D + "/cal.parquet"); full = set(c.date[c.close == "16:00"]); L = c.date.tolist(); ix = {d: i for i, d in enumerate(L)}
    E = pd.read_parquet(D + f"/cand{X}.parquet"); E = E[(E.gap.abs() >= .045) & np.array([common(e) for _, e in E.iterrows()])]; J = [(d, g.sym.tolist(), L[ix[d] - 20:ix[d]]) for d, g in E.groupby("day") if d in full]
    for d, _, p in J: assert not any("2024-11-01" <= x <= "2025-02-28" for x in p + [d])
    print("days", len(J), "events", sum(len(j[1]) for j in J), flush=True)
    with ProcessPoolExecutor(5) as ex:
        for n, _ in enumerate(ex.map(batch, [J[i:i + 8] for i in range(0, len(J), 8)])):
            if n % 20 == 0: print(n, flush=True)
    print("done", flush=True)
