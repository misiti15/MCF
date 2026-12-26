"""Second result: score.py with both rig repairs (12-24 closes at 13:00; the daily market column is there when the masks are built, testing 12-08 and 12-10). Same rules, other folders. Educational only - not financial advice."""
from pathlib import Path; import sys
t = (Path(__file__).parent / "score.py").read_text()
for a, b in (('def suf(d): return "_half" if HALF and d == "2026-12-24" else ""', 'def suf(d, a=""): return "_half" if d == "2026-12-24" else "_daily" if a == "testing" else ""'),
             ('f"{a}_{d}{suf(d)}"', 'f"{a}_{d}{suf(d, a)}"'), ('f"{a}_{d}_half_base" if suf(d)', 'f"{a}_{d}{suf(d, a)}_base" if suf(d, a)'), ('HALF = "half" in sys.argv[1:]', 'HALF = True'),
             ("results_half_day_repaired.json", "results_rig_repaired.json"), ('"_half_day_repaired"', '"_rig_repaired"')):
    assert t.count(a) == 1, a; t = t.replace(a, b)
exec(compile(t, str(Path(__file__).parent / "score.py"), "exec"))
