"""Write the round's PREREG.md from screen.json + prereg.json + split.json (before any CHECK / 2-year scoring), and
PREREG.sha256 (PREREG.md, prereg.json). Same layout as WB-TOP30-1204. Usage: python write_prereg.py WBT OUTDIR.
Educational only - not financial advice."""
import hashlib, json, sys
from pathlib import Path
SP = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2])
S = json.load(open(SP / "screen.json")); PR = json.load(open(SP / "prereg.json")); split = json.load(open(SP / "split.json"))
PAR = {r["setup"]: r for r in json.load(open(SP / "parents.json"))["fresh"]}
BL = json.load(open(SP / "blocks_live.json"))
order = [r["setup"] for r in json.load(open(SP / "parents.json"))["fresh"]]
NAMES = {"primary": "Testing H", "testing": "Testing G", "testing2": "Testing A", "explore1": "Testing B", "livelab": "Testing C",
         "testingd": "Testing D", "testinge": "Testing E", "testingf": "Testing F", "gen": "Setup Generator", "graveyard": "Graveyard"}
NOTE = json.load(open(SP / "data_note.json"))
_v = (SP / "verify.log").read_text().splitlines()
VER = f"{sum(l.startswith('OK') for l in _v)} / {sum(l.startswith(('OK', 'BAD')) for l in _v)} OK on months 2026-09 and 2026-12 ({_v[-1]})"
tot = sum(v["n_configs"] for v in S.values()); nc = sum(len(v["copies"]) for v in PR.values())
L = ["Educational only — not financial advice", "",
     "# WB-TOP25-1216 — pre-registration (written 2026-12-16 before any CHECK or 2-year scoring)", "",
     "Owner 2026-12-16: the top 25 setups of the last two weeks go to the Workbench for potential improvement copies, added to",
     "the testing arenas beside their parents (not replacing them; completely independent setups). 11 of the 25 are new to the",
     "Workbench and run here; the other 14 already had their ONE Workbench tune (ODPREP) in WB-TOP30-1204 or earlier copies and",
     "are not touched. This round repeats WB-TOP30-1204's method unchanged (same engine, menu, pick rule, pass rule).",
     "Rules: research/workbench/RULES.md (C3-WB reform), MECHANIC.md.", "",
     "## Method (fixed before scoring)",
     "- **Split (C3-WB rule 3).** Per parent: live traded sessions through 2026-12-16 in every non-Graveyard account it ran in",
     "  (journals run_id 1, closed lots, identical signals once = one row per strategy / symbol / side / date / signal time;",
     "  R = pnl_adj / (|entry - stop| x shares)); FIT = first ceil(D/2) traded sessions, CHECK = every session after the last",
     "  fit session through 2026-12-16. Parent record for the C3-WB menu (proven / refire / losing 100+) = every live account",
     "  incl. the Graveyard, as 1204's live_all.",
     "- **Engine.** Lab frames (research/history2y build through 2026-12-03, extended 2026-12-04..12-16 from GET-only Alpaca SIP",
     f"  1-minute bars with the same build: {NOTE['parity']}), each parent's LIVE module + live YAML block",
     "  (live trunk origin/claude/intraday-trading-system-witis4 @ c15c6d19dd, block of the account it is enabled in), raw",
     "  qualifying bars -> first-hit / refire chain -> 1-minute exit walk (stop first, target traded through by 1c, holdtr trail,",
     "  time stop, SPY exit, flat 15:55; the 1204 vectorised walk) -> LR8-basis costs + short borrow (bench10 add_r) -> testing",
     "  book as live since 12-02 (100 lots per setup, <= 3 per symbol, stop-cost filter 0.15R, -2R per-setup daily latch, shorts",
     "  ETB >= 90% (mcf-data-borrow mornings 11-04..12-14), price >= $5). Raw hits on symbol-days where the frame close and the",
     f"  1-minute cache disagree (split re-adjusted after the frames were built: {NOTE['adj_bad']}) are dropped for parent and copy alike.",
     "- **Fit screen.** Every single part of the fixed 1204 menu (code/parts.py) on the replay of the FIT sessions only",
     "  (\"Session replay (lab frames)\", every session from the parent's first live day to its last fit day).",
     "  Proven parents (live avg R > 0 and avg R w/o best day > 0): exit / frequency parts only (geom switch among the live",
     "  geometries, r_atr_frac x1.25 / x0.8, trail_r 0.75, time stops, SPY exit, refire only with parent avg R > 0). Others: those",
     "  plus gate parts (window -30/-90 min, SPY/QQQ state, gap side, stretch from the open, VWAP side, weekday, price, liquidity,",
     "  ATR band, range so far, each module condition tightened 10% / 20%). Losing parent with 100+ live trades: no copy.",
     "- **Pick rule.** A part qualifies when FIT n >= max(8, 40% of the parent's FIT n), FIT avg R >= parent + 0.02 and FIT avg R",
     "  w/o best day >= parent's. Ranked by (avg gain + w/o-best gain); top 2 from different part groups = copies 1-2; their",
     "  2-part combination = copy 3 when it beats both singles on FIT. At most 2 changed parts per copy. No automatic -FD copies;",
     "  no CWT12 / CWT14 variants (none among these parents).",
     "- **Scoring legs (after this file is pushed).** CHECK = \"Session replay (lab frames)\" of the sessions after the fit half",
     "  through 2026-12-16; 2Y = \"2-year backtest\" 2024-10-01..2026-10-08 (before the live era), locked block",
     "  2024-11-01..2025-02-28 never read. PASS = copy avg R meets or exceeds the parent's (within 0.01R or >= 95%) on BOTH legs,",
     "  and not worse on avg R w/o best day or worst day by more than 0.02R / 10%; fewer than 10 check trades = no evidence = FAIL.",
     "  Costs in on every number (LR8 basis + short borrow).", "",
     f"**Configurations tried in the fit screen: {tot}** (single parts + tested combinations, parents included) over {len(S)} parents. "
     f"**Copies pre-registered: {nc}** on {sum(1 for v in PR.values() if v['copies'])} parents.", "",
     f"Module / stub parity (code/verify.py: each copy's written module + stub gives the same qualifying bars as the scored spec): "
     f"{VER}.", "",
     "## Copies", "",
     "FIT numbers: Session replay (lab frames), costs in, n / avg R / avg R w/o best day. Live record = journals (all live accounts).", "",
     "| Parent (account) | live n / avg / w/o best | proven | fit sessions (traded D) | parent FIT n / avg / w/o best | copy | parts | FIT n / avg / w/o best |",
     "|---|---|---|---|---|---|---|---|"]
for p in order:
    v = PR[p]; s = S[p]; pf = s["parent_fit"]; la = split[p]["live_all"]
    acct = BL[p]["account"]
    head = (f"`{p}` ({NAMES.get(acct, acct)}) | {la['n']} / {la['avg']} / {la['wo']} | {'yes' if s['proven'] else 'no'} | "
            f"{s['fit_sessions']} ({len(split[p]['fit_days'])} of {split[p]['D']}) | {pf['n']} / {pf['avg']} / {pf['wo']}")
    if not v["copies"]:
        why = v.get("skipped") or "no part met the pick rule on FIT"
        L.append(f"| {head} | none | {why} | - |")
    for c in v["copies"]:
        f = c["fit"]
        L.append(f"| {head} | `{c['id'].rsplit('-', 1)[1]}` | {c['text'].replace('|', chr(92) + '|')} | {f['n']} / {f['avg']} / {f['wo']} |")
        head = "〃 | | | | "
L += ["", "Files: each copy's module + config stub under research/workbench/wb_top25_1216/copies/<parent>/ (modules/<id>.py,",
      "<id>.yaml; research only, no account loads them), lineage in variants.jsonl there (both parts recorded). Split: split.json;",
      "screen detail: screen.json; copies: prereg.json; module parity: verify.log; code: code/.", "",
      "Educational only — not financial advice"]
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "PREREG.md").write_text("\n".join(L) + "\n")
h = [f"{hashlib.sha256((OUT / n).read_bytes()).hexdigest()}  {n}" for n in ("PREREG.md", "prereg.json")]
(OUT / "PREREG.sha256").write_text("\n".join(h) + "\n")
print(len(L), "lines;", tot, "configs;", nc, "copies")
