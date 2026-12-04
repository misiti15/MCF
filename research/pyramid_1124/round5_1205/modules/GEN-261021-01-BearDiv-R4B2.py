"""Round 4 re-check variant B2 of GEN-261021-01 (research only, already counted in round 4): the parent module's code
unchanged, only WINDOW = (1000, 1100) and rvol_day <= 0.47. Educational only - not financial advice."""
from pathlib import Path as _P
exec(compile((_P(__file__).resolve().parents[4] / "research/generator/modules/GEN-261021-01-beardiv-lam-short.py").read_text(), "parent", "exec"))
WINDOW = (1000, 1100)
CONDS = [(n, o, (0.47 if n == "rvol_day" else v)) for (n, o, v) in CONDS]
