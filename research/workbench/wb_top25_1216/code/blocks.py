"""Parent blocks from the live trunk config (origin/claude/intraday-trading-system-witis4, merged per account by
mcf.config.load_config as of MCF_ASOF): the block of the account where the setup is enabled now (blueprint.find_setup,
first enabled account in account order; Graveyard used only if enabled nowhere else). Writes WBT/blocks_live.json.
Usage: cwd = engine root; MCF_ASOF=2026-12-17 python blocks.py WBT. Educational only - not financial advice."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from mcf.report import blueprint as BP
SP = Path(sys.argv[1])
P = [r["setup"] for r in json.load(open(SP / "parents.json"))["fresh"]]
out = {}
for p in P:
    acc, blk = [], None
    for a in BP.account_names():
        cfg = BP._load(a)
        b = (cfg.get("strategies") or {}).get(p)
        if isinstance(b, dict) and b.get("enabled"):
            acc.append(a)
            if blk is None and a != "graveyard":
                blk = (a, dict(b))
    if blk is None:
        f = BP.find_setup(p); blk = (f["account"], f["block"])
    out[p] = dict(account=blk[0], enabled_in=acc, block=blk[1])
    print(p[:60], blk[0], acc, {k: blk[1].get(k) for k in ("module", "window", "geom", "refire", "refire_cooldown", "min_adv", "prefilter", "spy_exit_pct", "time_stop_min")})
json.dump(out, open(SP / "blocks_live.json", "w"), indent=1, default=str)
