"""B13 symbol classes for the 1,226 lab names -> results/classes.csv. STOCK = company share (incl. ADRs, REITs); ETF kinds: LEVLONG, INVERSE, COMBOND (commodity, crypto, bond, volatility), PLAIN.
etb = easy_to_borrow in data/universe.csv (snapshot 2026-10-05). Educational only - not financial advice."""
import re
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[4]
ETF = re.compile(r"\bETFs?\b|ETN|iShares|SPDR|ProShares|Direxion|\b2X\b|\b3X\b|\bFund\b|Leverag|T-Rex|GraniteShares|Invesco|Vanguard|VanEck|ARK |Defiance|Roundhill|Tradr|Bitcoin|Physical (?:Gold|Silver)|Exchange-Traded|Exch-Traded", re.I)
NOT = {"IVZ", "BULL", "NTRS", "CPT", "DLR", "ESS", "FRT", "BHP", "CART", "EQNR", "GOOGM", "GSK", "HBAN", "HLN", "KMB", "SHEL", "STX", "VMRK"}
def classes():
    u = pd.read_csv(ROOT / "data/universe.csv", keep_default_na=False, dtype=str).drop_duplicates("symbol").set_index("symbol"); s = open(ROOT / "research/lab_symbols.txt").read().split()
    d = pd.DataFrame({"symbol": s}); d["name"] = u.name.reindex(s).fillna("SPDR S&P 500 ETF").to_numpy(); d["etb"] = (u.easy_to_borrow.reindex(s) == "True").to_numpy() | (d.symbol == "SPY")
    def k(r):
        n = r["name"]
        if r.symbol in NOT or not ETF.search(n): return "STOCK"
        if re.search(r"\bBear\b|\bShort (?!-Term)|UltraShort|UltraPro Short|2X Short", n, re.I) and "Short-Term" not in n: return "INVERSE"
        if re.search(r"\b[23]x\b|Ultra|Leverag", n, re.I) and "VIX" not in n: return "LEVLONG"
        if re.search(r"Gold(?! Miners)|Silver(?! Miners)|Oil Fund|Crude|Natural Gas|Bitcoin|Ether|Bond|Duration|Treasury|VIX|Commodity|Futures", n, re.I): return "COMBOND"
        return "PLAIN"
    d["kind"] = d.apply(k, axis=1); d["tradable"] = d.etb & (d.kind == "STOCK"); return d
if __name__ == "__main__":
    d = classes(); d.to_csv(Path(__file__).parents[1] / "results/classes.csv", index=False)
    print(d.groupby(["kind", "etb"]).size()); [print(k, " ".join(g.symbol)) for k, g in d[d.kind != "STOCK"].groupby("kind")]; print("not etb stocks", " ".join(d[(d.kind == "STOCK") & ~d.etb].symbol))
