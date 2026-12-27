"""A13 T5 / B6: one crossover replay arm (Session replay; A12's rig, cached mode). RESEARCH ONLY, no orders.
usage: PYTHONHASHSEED=0 python -W ignore run_arm.py S HOME_ACCOUNT DAY ARM     ARM = own | other | kill
other = settings of the other account (gen <-> testinge) for account, risk, gates, exits, rotation, live (NOT setup_order) and
account_name as the runner / risk code sees it. Kept from home: polls, data branch, universe, earnings, setups, own setup_order.
kill = own settings plus the kill-file switch "entries" from 11:00 (positive control).
Educational only — not financial advice"""
import copy, json, os, sys
from pathlib import Path
S, home, day, arm = sys.argv[1:5]
other = {"gen": "testinge", "testinge": "gen"}[home]
halt = Path(S) / "rig" / f"halt_{home}_{day}_{arm}.json"
halt.unlink(missing_ok=True)
os.environ["MCF_HALT_FILE"] = str(halt)          # no file = no flag; never asks GitHub
for k in list(os.environ):                       # nothing in a replay may reach an account or send a message
    if k.startswith(("ALPACA", "GITHUB_REPOSITORY", "MCF_ALERT")): os.environ.pop(k)
sys.path.insert(0, S + "/rig")
import rig
rig.use(S + "/run")
from mcf.replay import harness
out = Path(S) / "rig" / "out" / f"{home}_{day}_{arm}"
out.mkdir(parents=True, exist_ok=True)
info = {"home": home, "day": day, "arm": arm, "settings_from": other if arm == "other" else home}
SW = ("account", "risk", "gates", "exits", "rotation", "arena_rotation", "arena_priority", "strategies_exclusive")

def edit(cfg):
    if arm != "other":
        return cfg
    o = json.loads(json.dumps(harness.account_config(other, day, as_live=True), default=str))
    order = copy.deepcopy(cfg["live"].get("setup_order"))
    diff = [k for k in (*SW, "live") if cfg.get(k) != o.get(k)]
    for k in SW:
        if k in o: cfg[k] = o[k]
        else: cfg.pop(k, None)
    cfg["live"] = {**o["live"], "setup_order": order}
    cfg["account_name"] = other
    info["blocks_that_differed"] = diff
    return cfg

def hook(r, client, quotes, feed, clock, day, cached):
    a, rk = r.cfg["account"], r.risk
    info["active"] = {"account_name": r.cfg["account_name"], "latch_closed_r": rk.setup_loss_limit, "latch_overrides": rk.setup_loss_limits,
        "latch_counts_open": rk.latch_counts_open, "fixed_halt_r": a.get("max_daily_loss_r"), "halt_counts_open": rk.include_open,
        "scaled_halt": rk.scaled.status(), "shock_v": r.shock.enabled, "shock_thresholds_r": r.shock.thresholds(rk.scaled.level()[0] if rk.scaled.enabled else None),
        "cost_r_stops": r.cost_r_stops, "refused": rk.safety_refused, "live": {k: v for k, v in r.cfg["live"].items() if k != "setup_order"},
        "setup_order_n": len(r.cfg["live"].get("setup_order") or []), "account": a, "setups": [s.name for s in r.strategies], "watchlist": len(r.watchlist)}
    (out / "arm.json").write_text(json.dumps(info, indent=1, default=str))
    print(json.dumps({k: v for k, v in info["active"].items() if k not in ("live", "account", "setups")}, default=str), flush=True)
    halted = []; check = r._kill_check; step = r.step
    def chk(now):
        if arm == "kill" and str(now)[11:16] >= "11:00" and not halt.exists():
            halt.write_text(json.dumps({"accounts": {home: {"mode": "entries", "at": str(now), "by": "A13 control"}}}))
        return check(now)
    r._kill_check = chk
    def stepped(now):
        x = step(now)
        if rk.state.halted and not halted:
            halted.append({"poll": str(now), "reason": rk.state.halt_reason, "closed_r": rk.state.realized_r, "open_r": rk.state.open_r})
            info["halted"] = halted
        return x
    r.step = stepped
    hook.r = r

res = rig.run_day(home, day, mode="cached", hook=hook, out=str(out), cfg_edit=edit, siglog=True)
r = res["runner"]
info["end"] = {"halted": r.risk.state.halted, "halt_reason": r.risk.state.halt_reason, "setup_stopped": sorted(r.risk.state.setup_stopped),
               "latch_open_hits": r.risk.latch_open_hits, "shock": r.shock.status(), "kill": r.kill}
(out / "arm.json").write_text(json.dumps(info, indent=1, default=str))
print("DONE", json.dumps({**res["rig"], "signals": len(res["signals"]), "trades": len(res["trades"])}, default=str), flush=True)
os._exit(0)
