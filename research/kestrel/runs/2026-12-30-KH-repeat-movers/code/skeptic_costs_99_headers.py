# Educational only — not financial advice
"""Put the required first line on every table of skeptic_costs/ (csv: a '#' comment line; json: a 'note' key)."""
import glob
import json

from skeptic_costs_common import HEAD, OUT

for f in glob.glob(f"{OUT}/*.csv"):
    s = open(f).read()
    if not s.startswith("# " + HEAD):
        open(f, "w").write("# " + HEAD + "\n" + s)
for f in glob.glob(f"{OUT}/*.json"):
    j = json.load(open(f))
    if "note" not in j:
        json.dump({"note": HEAD, **j}, open(f, "w"), indent=1)
