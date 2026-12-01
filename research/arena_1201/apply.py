"""ARENA-1201 applier (owner decisions 2026-12-01, MCF Board "Decisions made": ARENA tonight with PRIMARY rules,
RULE-STOP closed, RULE-HALT -20R, HS-SCALE shock-only, TOP30, T1X2 yes). Adapted from research/arena_1130/draft/
apply_draft.py (option A1 + map) to the owner's choice. Run ONCE on a checkout of the trading branch:

    python research/arena_1201/apply.py <checkout>

What it does (line-level edits, comments kept):
  1. one rulebook (U2) in every non-Graveyard account: 1R = 0.125% of equity (TSZ1 testing size), 400 slots x BP 2.0,
     min 3 shares, 100 open lots per setup, -2R per-setup daily stop on CLOSED R after costs, -20R account halt
     (closed + open marks, LR3 = Primary's halt), cost filter 0.15R, twin block off, retry + longs-first on, scale-out 0.
     Testing H (account key primary) gets these in a NEW overlay config/account_primary.yaml; default.yaml stays the
     neutral base (it still carries Primary's old values for tests / tools that run with MCF_ACCOUNT unset).
  2. the 27-move map (26 applied, see SKIP) of research/arena_1130/out/account_map.csv (moves = enabled false at source, merged block copied
     enabled true at destination; destination primary = default.yaml). Testing G / A (testing / testing2) become
     strategies_exclusive first so default.yaml blocks never leak in.
  3. checks that every account's enabled set = before +/- the map moves (exit 1 otherwise).
Educational only - not financial advice."""
from __future__ import annotations

import argparse, csv, os, re, sys
from pathlib import Path

import yaml

ap = argparse.ArgumentParser()
ap.add_argument("root")
ap.add_argument("--asof", default="2026-12-02")
ap.add_argument("--order-only", action="store_true", help="only step 2c (setup_order follows the moves); used once after "
                "the first run, which lacked it")
a = ap.parse_args()
ROOT = Path(a.root).resolve()
CFG = ROOT / "config"
TAG = "ARENA-1201 U2 (owner 2026-12-01; from session 2026-12-02)"
RULES = {"primary": "account_primary.yaml", **{k: f"account_{k}.yaml" for k in
         ("testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard")}}
STRAT = {**RULES, "primary": "default.yaml"}
# Kept out of the 27-move map: CWT04-backside-vwaptest-a15-short (Testing A -> Testing G, a "balance" move) would have put
# it beside its twin CWT04-backside-vwaptest-a25-short (Testing D -> Testing G); the owner's 11-04 rule keeps twins in
# different accounts (tests/test_lowrep_1104.py), so it stays in Testing A. 26 moves applied.
SKIP = {"CWT04-backside-vwaptest-a15-short"}
ARENA = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen"]
UNIFORM = {
    "account": {"risk_per_trade_pct": 0.125, "min_shares": 3, "min_shares_notional_pct": 1.0, "slots": 400,
                "buying_power_multiple": 2.0, "max_concurrent_positions": 400, "max_positions_per_strategy": 100,
                "max_daily_loss_r": 20, "max_setup_daily_loss_r": 2.0, "max_trades_per_day": 1500},
    "live": {"max_stop_cost_r": 0.15, "block_twin_same_symbol": True, "scale_out_max_per_day": 0,
             "retry_after_release": True, "longs_first_on_ties": True},
}
PRIMARY_OVERLAY = f"""# Testing H (account key `primary`, Alpaca account / keys / mcf- prefix / mcf-data branch unchanged; was "Primary").
# ARENA-1201 (owner 2026-12-01, MCF Board "Decisions made"; from session 2026-12-02): every non-Graveyard account is a
# testing account under ONE rulebook (U2) based on Primary's live-money rules. This overlay carries the U2 account / live
# keys for Testing H; the same values sit in every other non-Graveyard overlay. Loaded only when MCF_ACCOUNT=primary is
# set explicitly (the trade / eod / kill / watchdog workflows always set it); with MCF_ACCOUNT unset, config/default.yaml
# alone is the neutral base (tests, research tools). Setups stay in default.yaml `strategies:`.
# Educational only - not financial advice.
account:
live:
"""


def fmt(v):
    return "null" if v is None else ("true" if v is True else "false" if v is False else str(v))


def section(lines, name):
    i = next(k for k, l in enumerate(lines) if re.match(rf"^{re.escape(name)}:", l))
    j = next((k for k in range(i + 1, len(lines)) if re.match(r"^[A-Za-z_]", lines[k])), len(lines))
    return i, j


def set_key(lines, sec, key, val, why):
    i, j = section(lines, sec)
    for k in range(i + 1, j):
        if re.match(rf"^  {re.escape(key)}:", lines[k]):
            old = lines[k].split(":", 1)[1].split("#", 1)[0].strip()
            if old == fmt(val):
                return False
            lines[k] = f"  {key}: {fmt(val)}   # {why} (was {old})\n"
            return True
    lines.insert(i + 1, f"  {key}: {fmt(val)}   # {why}\n")
    return True


def block(lines, sid):
    i, j = section(lines, "strategies")
    for k in range(i + 1, j):
        if re.match(rf"^  {re.escape(sid)}:", lines[k]):
            e = next((m for m in range(k + 1, j) if re.match(r"^  \S", lines[m]) and not lines[m].lstrip().startswith("#")), j)
            return k, e
    return None


def set_enabled(lines, sid, val, why):
    b = block(lines, sid)
    if b is None:
        return False
    k, e = b
    if "{" in lines[k]:
        lines[k:k + 1] = [f"  {sid}:\n", f"    enabled: {fmt(val)}   # {why}\n"]
        return True
    for m in range(k + 1, e):
        if re.match(r"^    enabled:", lines[m]):
            lines[m] = f"    enabled: {fmt(val)}   # {why}\n"
            return True
    lines.insert(k + 1, f"    enabled: {fmt(val)}   # {why}\n")
    return True


def order_items(lines):
    """(first, last) line index of the live.setup_order block list (items and comments), or None."""
    i, j = section(lines, "live")
    k = next((m for m in range(i + 1, j) if re.match(r"^  setup_order:\s*$", lines[m])), None)
    if k is None:
        return None
    e = k + 1
    while e < j and re.match(r"^\s+(- |#)", lines[e]):
        e += 1
    return k, e


def move_order(src_lines, dst_lines, sid, why):
    """2c. setup_order follows the move: the item leaves the source list and goes LAST in the destination list."""
    b = order_items(src_lines)
    if b:
        for m in range(b[0] + 1, b[1]):
            if re.match(rf"^\s+- {re.escape(sid)}(\s|$)", src_lines[m]):
                del src_lines[m]
                break
    b = order_items(dst_lines)
    if b and not any(re.match(rf"^\s+- {re.escape(sid)}(\s|$)", l) for l in dst_lines[b[0] + 1:b[1]]):
        items = [l for l in dst_lines[b[0] + 1:b[1]] if re.match(r"^\s+- ", l)]
        ind = re.match(r"^(\s+)- ", items[-1]).group(1) if items else "    "
        last = max((m for m in range(b[0] + 1, b[1]) if re.match(r"^\s+- ", dst_lines[m])), default=b[0])
        dst_lines.insert(last + 1, f"{ind}- {sid}   # {why}\n")


def merged_block(acct, sid):
    sys.path.insert(0, str(ROOT))
    from mcf.config import load_config
    os.environ["MCF_ACCOUNT"] = acct
    b = dict(load_config(asof=a.asof)["strategies"][sid])
    for k in ("benched", "guest"):
        b.pop(k, None)
    return b


def insert_block(lines, sid, body, why):
    b = block(lines, sid)
    if b:
        del lines[b[0]:b[1]]
    i, j = section(lines, "strategies")
    while j > i + 1 and not lines[j - 1].strip():
        j -= 1
    body = {"enabled": True, **{k: v for k, v in body.items() if k != "enabled"}}
    txt = yaml.safe_dump({sid: body}, sort_keys=False, default_flow_style=None, width=200)
    lines[j:j] = [f"  # {why}\n"] + ["  " + l + "\n" for l in txt.rstrip("\n").split("\n")]


def enabled_sets():
    sys.path.insert(0, str(ROOT))
    import importlib
    import mcf.config as mc
    importlib.reload(mc)
    out = {}
    for acct in ARENA + ["graveyard"]:
        os.environ["MCF_ACCOUNT"] = acct
        st = mc.load_config(asof=a.asof)["strategies"]
        out[acct] = {k for k, v in st.items() if isinstance(v, dict) and v.get("enabled")}
    return out


if a.order_only:
    files = {f: (CFG / f).read_text().splitlines(keepends=True) for f in set(STRAT.values())}
    with open(ROOT / "research/arena_1130/out/account_map.csv") as fh:
        for r in csv.DictReader(fh):
            if r["moved"] == "True" and r["setup"] not in SKIP:
                move_order(files[STRAT[r["from_key"]]], files[STRAT[r["to_key"]]], r["setup"], f"ARENA-MAP from {r['from_key']} ({TAG})")
    for f, lines in files.items():
        (CFG / f).write_text("".join(lines))
    print("setup_order follows the 27 moves")
    sys.exit(0)
before = enabled_sets()
pfile = CFG / "account_primary.yaml"
if not pfile.exists():
    pfile.write_text(PRIMARY_OVERLAY)
files = {f: (CFG / f).read_text().splitlines(keepends=True) for f in set(RULES.values()) | set(STRAT.values())}
changes = []
for acct in ARENA:                                   # 1. the U2 rulebook
    for sec, kv in UNIFORM.items():
        for key, val in kv.items():
            if set_key(files[RULES[acct]], sec, key, val, TAG):
                changes.append(f"{RULES[acct]}: {sec}.{key} -> {fmt(val)}")
for acct in ("testing", "testing2"):                 # 2a. exclusive overlays (default.yaml = Testing H's setups)
    f = files[RULES[acct]]
    if not any(l.startswith("strategies_exclusive:") for l in f):
        i, _ = section(f, "account")
        f.insert(i, f"strategies_exclusive: true   # {TAG}: default.yaml (Testing H) setups never leak in\n")
        changes.append(f"{RULES[acct]}: strategies_exclusive true")
with open(ROOT / "research/arena_1130/out/account_map.csv") as fh:   # 2b. the 27-move map
    moves = [r for r in csv.DictReader(fh) if r["moved"] == "True" and r["setup"] not in SKIP]
NAME = {"Testing H (was Primary)": "Testing H", "Testing G (was On Deck)": "Testing G"}
for r in moves:
    s, src, dst = r["setup"], r["from_key"], r["to_key"]
    body = merged_block(src, s)
    to, fr = NAME.get(r["to"], r["to"]), NAME.get(r["from"], r["from"])
    if not set_enabled(files[STRAT[src]], s, False, f"moved to {to} ({dst}) {TAG} ARENA-MAP"):
        sys.exit(f"{s}: no block in {STRAT[src]}")
    insert_block(files[STRAT[dst]], s, body, f"moved from {fr} ({src}) {TAG} ARENA-MAP; block = merged {src} block")
    move_order(files[STRAT[src]], files[STRAT[dst]], s, f"ARENA-MAP from {src} ({TAG})")
    changes.append(f"move {s}: {src} -> {dst}")
for f, lines in files.items():
    (CFG / f).write_text("".join(lines))
after = enabled_sets()
exp = {k: set(v) for k, v in before.items()}
for r in moves:
    exp[r["from_key"]].discard(r["setup"]); exp[r["to_key"]].add(r["setup"])
bad = {k: {"missing": sorted(exp[k] - after[k]), "extra": sorted(after[k] - exp[k])} for k in exp if exp[k] != after[k]}
print(f"{len(changes)} changes; enabled-set check: {'OK' if not bad else bad}")
print({k: len(v) for k, v in after.items()})
for c in changes:
    print(" -", c)
sys.exit(1 if bad else 0)
