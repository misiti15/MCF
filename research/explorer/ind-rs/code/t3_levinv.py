"""I5 / T3 (BLIND): the leveraged / inverse symbols among the Live-traded symbols, saved BEFORE any R is loaded (PREREG.md T3: "without leveraged / inverse symbols").
A symbol is on the list if (1) results/name_class.csv calls it leveraged_or_inverse, or (2) it is a key of mcf.analytics.madj.ETF_BETA, or (3) its asset name holds one of the words
2X, 3X, 1.5X, -1X, Ultra (also UltraPro / UltraShort), Leveraged, Inverse, Bull, Bear, Daily as a whole word (case ignored). Rule (3) is applied as written in the plan: it also catches a few
ordinary companies (for example a name with "Daily" or "Ultra" in it); the column looks_like_fund is information only and does not change the list.
Reads symbols only (never R). Asset names: data/universe.csv of the code checkout, plus ONE read-only GET /v2/assets when ASSETS=1 (names of symbols not in that file).
usage: t3_levinv.py JOURNALS RESULTS      Educational only - not financial advice."""
import glob, json, os, re, sqlite3, sys, urllib.request
from pathlib import Path
import pandas as pd
ROOT = os.environ.get("MCF_ROOT", "/home/user/MCF"); sys.path.insert(0, ROOT)
from mcf.analytics.madj import ETF_BETA  # noqa: E402
J, RES = Path(sys.argv[1]), Path(sys.argv[2])
WORD = re.compile(r"(?<![A-Za-z0-9.])(-1x|1\.5x|2x|3x|ultra(?:pro|short)?|leveraged|inverse|bull|bear|daily)(?![A-Za-z0-9])", re.I); FUND = re.compile(r"\b(etf|etn|shares|trust|fund)\b", re.I)
S = set()
for f in glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard" / "*.db")):
    c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); S |= {r[0] for r in c.execute("select distinct symbol from trades where run_id in (select id from runs where kind='paper')")}; c.close()
nm = pd.read_csv(f"{ROOT}/data/universe.csv", usecols=["symbol", "name"]).drop_duplicates("symbol").set_index("symbol").name.to_dict(); src = {s: "data/universe.csv" for s in nm}
if os.environ.get("ASSETS") == "1":
    rq = urllib.request.Request("https://paper-api.alpaca.markets/v2/assets?asset_class=us_equity", headers={"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    for a in json.load(urllib.request.urlopen(rq, timeout=120)):
        if a.get("symbol") in S and a.get("symbol") not in nm and a.get("name"): nm[a["symbol"]] = a["name"]; src[a["symbol"]] = "Alpaca /v2/assets"
nc = pd.read_csv(RES / "name_class.csv"); nc = set(nc[nc.name_class == "leveraged_or_inverse"].symbol); rows = []
for s in sorted(S):
    n = nm.get(s, ""); m = WORD.search(n or ""); why = [w for w, k in (("name_class.csv", s in nc), ("ETF_BETA", s in ETF_BETA), (f"name word '{m.group(1)}'" if m else "", bool(m))) if k]
    if why: rows.append(dict(symbol=s, why="; ".join(why), asset_name=n, name_source=src.get(s, ""), looks_like_fund=bool(FUND.search(n or ""))))
o = pd.DataFrame(rows, columns=["symbol", "why", "asset_name", "name_source", "looks_like_fund"]); o.to_csv(RES / "t3_levinv_symbols.csv", index=False)
print(f"Live-traded symbols {len(S)} | with an asset name {sum(s in nm for s in S)} | leveraged / inverse list {len(o)} (by a name word only: {int((~o.why.str.contains('name_class|ETF_BETA')).sum())}, of which not fund-like: {int((~o.looks_like_fund & ~o.why.str.contains('name_class|ETF_BETA')).sum())})")
print(o.to_string(max_colwidth=60))
