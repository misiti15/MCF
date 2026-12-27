"""trades.meta look-ahead audit, part 2 (static). Educational only - not financial advice.
usage: python meta_static.py <repo root> [<second root> ...]

Lists every Python file that reads entry-time keys (spread_bps, bid, ask, quote_*, stop_cost_r, cap_qty, ...) out of a
journal `meta` string and classifies the parse, line by line:
  TRAP    json.loads on the meta cut at ONE named suffix (e.g. split(";costs=")[0]) or not cut at all: a row that
          carries another exit token (";touch_fill" = target fill, ";exit_parts=", ";SPYEXIT") fails to parse, so
          "feature missing" = "hit its target" (the Kestrel-M v0 leak, +0.61 fake rank correlation).
  SAFE    cut at the first ";" / at the closing "}" / raw_decode / a regex on the key itself.
  CHECK   a json.loads near `meta` this script cannot classify: read the line.
Meta read from signals.info / orders is entry-time and is not listed unless the same file also reads trades.
"""
import sys, re, pathlib
KEYS = r"spread_bps|quote_dev_pct|quote_age_s|stop_cost_r|bar_age_min|cap_qty|[\"']bid[\"']|[\"']ask[\"']"
rows = []
for root in sys.argv[1:]:
    for p in sorted(pathlib.Path(root).rglob("*.py")):
        s = str(p)
        if "/.git/" in s or "fable_review_1226/tools/meta_" in s: continue
        try: src = p.read_text(errors="ignore")
        except Exception: continue
        if not (re.search(r"\bmeta\b", src) and re.search(r"(?i)\btrades\b", src) and re.search(KEYS, src)): continue
        found = []
        for i, ln in enumerate(src.splitlines(), 1):
            if "json.loads(" not in ln and "raw_decode" not in ln and not re.search(r"re\.(search|findall|match|compile)\(.*(" + KEYS + ")", ln): continue
            if "read_text" in ln or "open(" in ln: continue
            near = "\n".join(src.splitlines()[max(0, i - 4): i + 2])
            if not re.search(r"\bmeta\b|\bm\b|\binfo\b", near): continue
            if re.search(r"split\(\s*[\"'];(costs|touch_fill|exit_parts|SPY)", ln): c = "TRAP"
            elif re.search(r"raw_decode|rfind\(\s*[\"']\}|split\(\s*[\"']\};|split\(\s*[\"'];[\"']|partition\(\s*[\"'];[\"']|re\.(search|findall|match|compile)\(", ln): c = "SAFE"
            elif re.search(r"json\.loads\(\s*(str\()?\s*(\w+\.)?(meta|m|x|s|v|info)\s*\)?\s*( or [\"']\{\}[\"'])?\s*\)", ln):
                c = "SAFE(info)" if re.search(r"info", ln) and "meta" not in ln else "TRAP"
            else: c = "CHECK"
            found.append((c, i, ln.strip()[:150]))
        for c, i, ln in found: rows.append((c, f"{p.relative_to(root)}:{i}", ln))
from collections import Counter
files = {}
for c, loc, ln in rows: files.setdefault(loc.rsplit(":", 1)[0], set()).add(c.split("(")[0])
print("lines:", dict(Counter(r[0] for r in rows)), "| files:", len(files), "with a TRAP line:", sum("TRAP" in v for v in files.values()), "with a CHECK line:", sum("CHECK" in v for v in files.values()))
for r in sorted(rows):
    if not r[0].startswith("SAFE"): print(" | ".join(r))
