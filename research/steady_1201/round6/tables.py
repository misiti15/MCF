"""ROUND 6 tables from out/results.json -> out/tables.md. Educational only - not financial advice."""
import json
from pathlib import Path
import pandas as pd
HERE = Path(__file__).parent
r = json.load(open(HERE / "out/results.json"))
L = ["# ROUND 6 tables (generated)", "", "Educational only — not financial advice.", ""]
f = lambda x, d=3: "—" if x is None else (f"{x:.{d}f}" if isinstance(x, float) else str(x))
pc = lambda x: "—" if x is None else f"{100 * x:.0f} %"
L += ["| Config | Split | n | trades/day | R/trade | t | gross bps | spread bps | non-spread bps | net bps | net bps (spread+LR8) | green days | green weeks | pos months | up / down / flat R | best-day share | ctrl p95 | DSR | strict | SOLID |",
      "|" + "---|" * 20]
for k in r["configs"]:
    for sp in r["splits"]:
        s = r["splits"][sp][k]
        L.append(f"| {k} | {sp} | {s['n']} | {f(s.get('tpd'),1)} | {f(s.get('r'))} | {f(s.get('t'),2)} | {f(s.get('gross_bps'),2)} | {f(s.get('spread_bps'),2)} | {f(s.get('cost_bps'),2)} | {f(s.get('net_bps'),2)} | {f(s.get('net_lr8_bps'),2)} | {pc(s.get('green_days'))} | {pc(s.get('green_weeks'))} | {pc(s.get('pos_months'))} | {f(s.get('up'))} / {f(s.get('down'))} / {f(s.get('flat'))} | {f(s.get('best_share'),2)} | {f(s.get('ctrl95'))} | {f(s.get('dsr'),3)} | {'PASS' if s.get('strict_pass') else 'fail'} | {'PASS' if s.get('solid_pass') else 'fail'} |")
L += ["", "## Misses per config", ""]
for k in r["configs"]:
    for sp in ("CHECK", "T2"):
        s = r["splits"].get(sp, {}).get(k, {})
        if "strict" in s:
            L.append(f"- {k} {sp}: strict misses {[a for a, b in s['strict'].items() if not b]}; SOLID misses {[a for a, b in s['solid'].items() if not b]}")
L += ["", "## Diagnostic: gross edge vs cost by hold (bps, sign-aligned)", ""]
for sp, rows in r["diag"].items():
    L += [f"### {sp}", "", pd.DataFrame(rows).round(3).to_markdown(index=False), ""]
L += [f"Configurations: this round {r['round_configs']}; cumulative {r['cum_trials']:,}."]
open(HERE / "out/tables.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
