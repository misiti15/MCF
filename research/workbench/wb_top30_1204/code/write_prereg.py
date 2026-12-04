"""Write the round's PREREG.md from screen.json + prereg.json (before any CHECK / 2-year scoring). Educational only."""
import json, sys, hashlib
from pathlib import Path
import pandas as pd
SP = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2])
S = json.load(open(SP / "screen.json")); PR = json.load(open(SP / "prereg.json")); split = json.load(open(SP / "split.json"))
U = pd.read_csv(SP.parent / "wbx/top30_union.csv").set_index("setup")
order = (SP / "order.txt").read_text().split()
L = ["Educational only — not financial advice", "",
     "# WB-TOP30-1204 — pre-registration (written 2026-12-04 before any CHECK or 2-year scoring)", "",
     "Owner 2026-12-04: every setup that entered the leaderboard top 30 in the last two weeks goes through the full",
     "Workbench process. 52 parents (46 live in Testing A-H / Gen, 6 in the Graveyard). Rules: research/workbench/RULES.md",
     "(C3-WB reform), MECHANIC.md; previously barred parents (C3-WB rule 1 EXIT100, rule 6 CWT12/CWT14) are run too, per",
     "the owner's instruction, and every copy must still pass the same rule.", "",
     "## Method (fixed before scoring)",
     "- **Split (C3-WB rule 3).** Per parent: live traded sessions to 2026-12-03 (journals run_id 1, identical signals once);",
     "  FIT = first ceil(D/2) traded sessions, CHECK = every session after the last fit session (through the last session on disk).",
     "- **Engine.** Lab frames (research/history2y build, extended 2026-11-05..12-03 from GET-only Alpaca SIP 1-minute bars with",
     "  the same build: parity on 11-03/11-04 exact except adv20 float rounding), each parent's LIVE module + live YAML block",
     "  (live trunk config), raw qualifying bars -> first-hit / refire chain -> 1-minute exit walk (stop first, target traded",
     "  through by 1c, holdtr trail, time stop, SPY exit, flat 15:55; vectorised walk = solo_1130 walk_ext on 532/532 test",
     "  trades) -> LR8-basis costs + short borrow (bench10 add_r) -> testing book as live since 12-02 (100 lots per setup,",
     "  <= 3 per symbol, stop-cost filter 0.15R, -2R per-setup daily latch, shorts ETB >= 90%, price >= $5).",
     "- **Fit screen.** Every single part of a fixed menu (code/parts.py) on the replay of the FIT sessions only.",
     "  Proven parents (live avg R > 0 and avg R w/o best day > 0): exit / frequency parts only (geom switch among the live",
     "  geometries, r_atr_frac x1.25 / x0.8, trail_r 0.75, time stops, SPY exit, refire). Others: those plus gate parts",
     "  (window -30/-90 min, SPY/QQQ state, gap side, stretch from the open, VWAP side, weekday, price, liquidity, ATR band,",
     "  range so far, each module condition tightened 10% / 20%). Only parts the live LabStrategy / runner take from YAML or",
     "  a module mask (deployable as config).",
     "- **Pick rule.** A part qualifies when FIT n >= max(8, 40% of the parent's FIT n), FIT avg R >= parent + 0.02 and FIT avg R",
     "  w/o best day >= parent's. Ranked by (avg gain + w/o-best gain); top 2 from different part groups = copies 1-2; their",
     "  2-part combination = copy 3 when it beats both singles on FIT. No automatic -FD copies.",
     "- **Scoring legs (after this file is pushed).** CHECK sessions replay and the 2-year backtest 2024-10-01..2026-10-08",
     "  (before the live era), locked block 2024-11-01..2025-02-28 never read. PASS = copy avg R meets or exceeds the parent's",
     "  (within 0.01R or >= 95%) on BOTH legs, and not worse on avg R w/o best day or worst day by more than 0.02R / 10%; fewer",
     "  than 10 check trades = no evidence = FAIL.", ""]
tot = sum(v["n_configs"] for v in S.values()); nc = sum(len(v["copies"]) for v in PR.values())
L += [f"**Configurations tried in the fit screen: {tot}** (single parts + tested combinations, parents included) over 52 parents. "
      f"**Copies pre-registered: {nc}** on {sum(1 for v in PR.values() if v['copies'])} parents.", "",
      "## Copies", "", "| Parent (account) | proven | fit sessions | parent FIT n / avg / w/o best | copy | parts | FIT n / avg / w/o best |", "|---|---|---|---|---|---|---|"]
for p in order:
    v = PR[p]; s = S[p]; pf = s["parent_fit"]
    head = f"`{p}` ({U.account[p]}) | {'yes' if s['proven'] else 'no'} | {s['fit_sessions']} | {pf['n']} / {pf['avg']} / {pf['wo']}"
    if not v["copies"]:
        L.append(f"| {head} | none | no part met the pick rule on FIT | - |")
    for c in v["copies"]:
        f = c["fit"]
        L.append(f"| {head} | `{c['id'].rsplit('-',1)[1]}` | {c['text']} | {f['n']} / {f['avg']} / {f['wo']} |")
        head = "〃 | | | "
L += ["", "Files: each copy's module + config stub under research/workbench/<parent>/ (modules/<id>.py, <id>.yaml), lineage in",
      "variants.jsonl (both parts recorded). Screen detail: screen.json; copies: prereg.json; code: code/.", "",
      "Educational only — not financial advice"]
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "PREREG.md").write_text("\n".join(L) + "\n")
print(len(L))
