"""I16 / T3: the rule / config changes in effect inside the Live window (owner rule 2026-11-02), rebuilt mechanically from research/ledger.jsonl of the code checkout: every entry whose
`effective` (else `date`) lies in 2026-10-06..2026-12-31. No outcome is read. Copied from ../../ind-bb/code/t3_rule_changes.py (I14). `pd_related` marks entries whose title or id names a prior-day level setup (CWT14 failbrk-pdl / pdh, PDL-1a / R2A, PDLdist / PDHdist, LIQ-pdl, ST1 / ST5, pdbrk) or a round number
(a word flag for the reader, nothing is scored with it); `arena_1202` marks the 2026-12-02 ARENA entries.
usage: MCF_ROOT=/home/user/mcf-code python t3_rule_changes.py OUT_CSV      Educational only - not financial advice."""
import json, os, re, sys
import pandas as pd
A, Z = "2026-10-06", "2026-12-31"; rows = []
for l in open(os.environ.get("MCF_ROOT", "/home/user/MCF") + "/research/ledger.jsonl"):
    l = l.strip()
    if not l: continue
    e = json.loads(l); eff = str(e.get("effective") or e.get("date") or "")[:10]
    if not A <= eff <= Z: continue
    title = str(e.get("title") or e.get("what") or e.get("summary") or "")
    rows.append(dict(effective=eff, ledger_id=e.get("id", ""), kind=e.get("kind", ""), code=e.get("code", ""), epoch=e.get("epoch", ""), what=" ".join(title.split())[:300],
                     pd_related=bool(re.search(r"pdl|pdh|prior-day|prior day|PDLdist|PDHdist|failbrk|R2A|pdbrk|ST1-|ST5-|round num|dist_round", title + " " + str(e.get("id", "")), re.I)), arena_1202=eff == "2026-12-02" and "arena" in str(e.get("id", "")).lower()))
d = pd.DataFrame(rows).sort_values(["effective", "ledger_id"]); d.to_csv(sys.argv[1], index=False)
print(len(d), "ledger entries effective", A, "..", Z); print(d.kind.value_counts().to_string()); print("by month:", d.effective.str[:7].value_counts().sort_index().to_dict()); print("prior-day-level / round-number related:", int(d.pd_related.sum()), "| ARENA 12-02:", int(d.arena_1202.sum()))
print(d[d.pd_related | d.arena_1202][["effective", "ledger_id", "kind", "what"]].to_string(max_colwidth=150))
