# Educational only — not financial advice
"""KH-05 costs skeptic: put the disclaimer line on every small output (CSV: a '#' comment line; JSON: a 'note' key)."""
import glob
import json
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skeptic_costs")
H = "Educational only — not financial advice"
for f in sorted(glob.glob(f"{OUT}/*.csv")):
    s = open(f).read()
    if not s.startswith("# " + H):
        open(f, "w").write("# " + H + "\n" + s)
for f in sorted(glob.glob(f"{OUT}/*.json")):
    j = json.load(open(f))
    if isinstance(j, dict) and j.get("note") != H:
        json.dump({"note": H, **j}, open(f, "w"), indent=1, ensure_ascii=False)
print("headers ok:", len(glob.glob(f"{OUT}/*")), "files")
