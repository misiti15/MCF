"""ARENA-1130 DRAFT applier - NOT APPLIED. Applies one option of research/arena_1130/PLAN.md to a checkout given as
argv[1] (a throwaway worktree for the dry run; the real apply happens only after the owner confirms in the chat).

    python research/arena_1130/draft/apply_draft.py <checkout> --option A1 [--no-map] [--effective YYYY-MM-DD]

Rule edits are line-level (comments kept). Map moves (research/arena_1130/out/account_map.csv): the source block gets
`enabled: false`; the destination gets the source account's MERGED block (load_config, rotation keys dropped) with
`enabled: true`. Destination "primary" = config/default.yaml, so Testing G / Testing A (testing / testing2, the only
non-exclusive overlays) are made strategies_exclusive first, which keeps their own enabled sets unchanged (checked
by the script). Educational only - not financial advice."""
from __future__ import annotations

import argparse, csv, os, re, sys
from pathlib import Path

import yaml

ap = argparse.ArgumentParser()
ap.add_argument("root")
ap.add_argument("--option", default="A1", choices=["A1", "A2", "A3"])
ap.add_argument("--no-map", action="store_true")
ap.add_argument("--effective", default="<EFFECTIVE>")
a = ap.parse_args()
ROOT = Path(a.root).resolve()
CFG = ROOT / "config"
TAG = f"ARENA-1130 {a.option} (owner <DATE>; from session {a.effective})"
FILE = {"primary": "default.yaml", **{k: f"account_{k}.yaml" for k in
        ("testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard")}}
ARENA = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen"]

# ------------------------------------------------------------------ the uniform rule sets (account / live keys)
UNIFORM = {   # A1 = arena standard everywhere (recommended)
    "account": {"risk_per_trade_pct": 0.125, "min_shares": 3, "min_shares_notional_pct": 1.0, "slots": 400,
                "buying_power_multiple": 2.0, "max_concurrent_positions": 400, "max_positions_per_strategy": 100,
                "max_daily_loss_r": 300, "max_setup_daily_loss_r": None, "max_trades_per_day": 1500},
    "live": {"max_stop_cost_r": 0.15, "block_twin_same_symbol": False, "scale_out_max_per_day": 0,
             "retry_after_release": True, "longs_first_on_ties": True},
}
if a.option == "A2":    # Primary rules everywhere: -2R closed latch, per-setup cap 30, halt 5R x setups (90R at 18)
    UNIFORM["account"].update({"max_setup_daily_loss_r": 2.0, "max_positions_per_strategy": 30, "max_daily_loss_r": 90})
if a.option == "A3":    # catastrophe latch: -4R closed per setup, otherwise A1
    UNIFORM["account"].update({"max_setup_daily_loss_r": 4.0})
GRAVEYARD_PIN = {"account": {"risk_per_trade_pct": 0.25, "min_shares": None, "min_shares_notional_pct": None},
                 "live": {"max_stop_cost_r": None}}   # Graveyard unchanged: pin what it inherited from default.yaml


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
    lines.insert(i + 1, f"  {key}: {fmt(val)}   # {why} (new key)\n")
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
    if "{" in lines[k]:                       # flow-style stub: rewrite as block style
        lines[k:k + 1] = [f"  {sid}:\n", f"    enabled: {fmt(val)}   # {why}\n"]
        return True
    for m in range(k + 1, e):
        if re.match(r"^    enabled:", lines[m]):
            lines[m] = f"    enabled: {fmt(val)}   # {why}\n"
            return True
    lines.insert(k + 1, f"    enabled: {fmt(val)}   # {why}\n")
    return True


def merged_block(acct, sid):
    sys.path.insert(0, str(ROOT))
    from mcf.config import load_config
    os.environ["MCF_ACCOUNT"] = acct
    b = dict(load_config(asof="2026-11-30")["strategies"][sid])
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
    out = [f"  # {why}\n"] + ["  " + l + "\n" for l in txt.rstrip("\n").split("\n")]
    lines[j:j] = out


def enabled_sets():
    sys.path.insert(0, str(ROOT))
    import importlib
    import mcf.config as mc
    importlib.reload(mc)
    out = {}
    for acct in ARENA + ["graveyard"]:
        os.environ["MCF_ACCOUNT"] = acct
        st = mc.load_config(asof="2026-11-30")["strategies"]
        out[acct] = {k for k, v in st.items() if isinstance(v, dict) and v.get("enabled")}
    return out


files = {k: (CFG / f).read_text().splitlines(keepends=True) for k, f in FILE.items()}
before = enabled_sets()
changes = []
# 1. uniform rules in every non-Graveyard account
for acct in ARENA:
    for sec, kv in UNIFORM.items():
        for key, val in kv.items():
            if set_key(files[acct], sec, key, val, TAG):
                changes.append(f"{FILE[acct]}: {sec}.{key} -> {fmt(val)}")
for sec, kv in GRAVEYARD_PIN.items():
    for key, val in kv.items():
        if set_key(files["graveyard"], sec, key, val, "ARENA-1130: pinned, Graveyard unchanged (default.yaml now carries the arena standard)"):
            changes.append(f"{FILE['graveyard']}: {sec}.{key} pinned {fmt(val)}")
# 2. Primary-only governance switched off (PSHADOW lane, BASE1 shadow), arena rotation over every testing account
set_key(files["primary"], "baseline", "enabled", False, TAG + ": BASE1 ends with Primary (PROT-31)")
d = files["primary"]
k = next(i for i, l in enumerate(d) if l.startswith("shadow_setups:"))
e = next(i for i in range(k + 1, len(d)) if re.match(r"^[A-Za-z_]", d[i]))
d[k:e] = [f"shadow_setups: []   # {TAG}: PSHADOW lane ends with Primary (was L3-gap-slope-rsi5hi-FD, RW6-ns2-up3-short-FD)\n"]
i, j = section(d, "arena_rotation")
for m in range(i + 1, j):
    if re.match(r"^  accounts:", d[m]):
        d[m] = f"  accounts: [primary, testing, testing2, explore1, livelab, testingd, testinge, testingf, gen]   # {TAG}\n"
changes += ["default.yaml: baseline.enabled false, shadow_setups [], arena_rotation.accounts += primary, testing"]
# 3. testing / testing2 become strategies_exclusive (so blocks added to default.yaml never leak into them)
for acct in ("testing", "testing2"):
    if not any(l.startswith("strategies_exclusive:") for l in files[acct]):
        i, _ = section(files[acct], "account")
        files[acct].insert(i, f"strategies_exclusive: true   # {TAG}: default.yaml (Testing H) setups never leak in\n")
        changes.append(f"{FILE[acct]}: strategies_exclusive true")
# 4. the account map
moves = []
if not a.no_map:
    with open(ROOT / "research/arena_1130/out/account_map.csv") as f:
        moves = [r for r in csv.DictReader(f) if r["moved"] == "True"]
    for r in moves:
        s, src, dst = r["setup"], r["from_key"], r["to_key"]
        body = merged_block(src, s)
        set_enabled(files[src], s, False, f"moved to {r['to']} {TAG} (map)")
        insert_block(files[dst], s, body, f"moved from {r['from']} {TAG} (map); block = merged {src} block")
        changes.append(f"move {s}: {src} -> {dst}")
for k, f in FILE.items():
    (CFG / f).write_text("".join(files[k]))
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
