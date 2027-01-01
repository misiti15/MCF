"""I12 / T3: the rule / config changes in effect inside the Live window (owner rule 2026-11-02), rebuilt mechanically from research/ledger.jsonl of the code checkout: every entry whose
`effective` (else `date`) lies in 2026-10-06..2026-12-31. No outcome is read. `shape_related` marks entries whose title names a wick, candle, bar pattern, streak, close location or the CWT09 / CWT12 / UpWick / LowWick setups
(a word flag for the reader, nothing is scored with it); `arena_1202` marks the 2026-12-02 ARENA entries.
usage: MCF_ROOT=/home/user/mcf-code python t3_rule_changes.py OUT_CSV      Educational only - not financial advice."""
import json, os, re, sys
import pandas as pd
A, Z = "2026-10-06", "2026-12-31"; rows = []
for l in open(os.environ.get("MCF_ROOT", "/home/user/mcf-code") + "/research/ledger.jsonl"):
    l = l.strip()
    if not l: continue
    e = json.loads(l); eff = str(e.get("effective") or e.get("date") or "")[:10]
    if not A <= eff <= Z: continue
    title = str(e.get("title") or e.get("what") or e.get("summary") or "")
    rows.append(dict(effective=eff, ledger_id=e.get("id", ""), kind=e.get("kind", ""), code=e.get("code", ""), epoch=e.get("epoch", ""), what=" ".join(title.split())[:300],
                     shape_related=bool(re.search(r"wick|candle|engulf|inside bar|outside bar|streak|close location|lowerhalf|coil|CWT09|CWT12", title + " " + str(e.get("id", "")), re.I)), arena_1202=eff == "2026-12-02" and "arena" in str(e.get("id", "")).lower()))
d = pd.DataFrame(rows).sort_values(["effective", "ledger_id"]); d.to_csv(sys.argv[1], index=False)
print(len(d), "ledger entries effective", A, "..", Z); print(d.kind.value_counts().to_string()); print("by month:", d.effective.str[:7].value_counts().sort_index().to_dict()); print("bar-shape-related:", int(d.shape_related.sum()), "| ARENA 12-02:", int(d.arena_1202.sum()))
print(d[d.shape_related | d.arena_1202][["effective", "ledger_id", "kind", "what"]].to_string(max_colwidth=150))
