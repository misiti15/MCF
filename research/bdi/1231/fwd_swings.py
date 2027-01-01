# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
# 1217: copy of research/bdi/1216 (date + inputs only).
# 1217: copy of research/bdi/1215 (date + inputs only).
# 1209: copy of research/bdi/1207/fwd_swings.py (unchanged; day via argv).
# 1204: copy of research/bdi/1202/fwd_swings.py (unchanged; day via argv).
# 1202: copy of research/bdi/1201/ (date via argv; unchanged).
"""BDI 1201 (copy of research/bdi/1130/fwd_swings.py): runs research/bdi/swings/forward.py (L1 / L2 / L3 / L6 forward rows) unchanged in logic, with three wrapper
edits made at load time: all 10 accounts (p od ta tb tc td te tf gen gy, as in the 11-25 tally), other hypotheses' rows for
the same date (L19) are kept, and the hypotheses.jsonl refresh is skipped (its running dicts are kept as they are).
Usage: python fwd_swings.py <scratch> <day>. Educational only - not financial advice."""
import sys
from pathlib import Path
src = Path(__file__).resolve().parents[1] / "swings" / "forward.py"
s = src.read_text()
s = s.replace('for a in ("p", "t1", "t2", "gy", "gen"):', 'for a in ("p", "od", "ta", "tb", "tc", "td", "te", "tf", "gen", "gy"):')
s = s.replace("old = old[old.date != D]", 'old = old[~((old.date == D) & old.hyp.isin(["L1", "L2", "L3", "L6"]))]')
s = s.split("# refresh running forward numbers")[0] + 'print(F[F.date == D].to_string(index=False)); print("Educational only - not financial advice.")\n'
assert '"od"' in s and "isin([" in s
exec(compile(s, str(src), "exec"), {"__file__": str(src), "__name__": "__main__"})
