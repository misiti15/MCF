"""ARENA-1130 part 1: effective governing rules per account, straight from the merged configs (default.yaml + overlay),
resolved for one session date. Research only; reads config, writes research/arena_1130/out/state.json.
Educational only - not financial advice."""
import json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from mcf.config import load_config  # noqa: E402

ASOF = sys.argv[1] if len(sys.argv) > 1 else "2026-11-30"
ACCTS = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]
out = {}
for a in ACCTS:
    os.environ["MCF_ACCOUNT"] = a
    c = load_config(asof=ASOF)
    ac, lv, rk = c.get("account", {}), c.get("live", {}), c.get("risk", {})
    st = c.get("strategies", {}) or {}
    en = sorted(k for k, v in st.items() if isinstance(v, dict) and v.get("enabled"))
    sides = {"long": 0, "short": 0, "other": 0}
    for k in en:
        kl = k.lower()
        sides["long" if "long" in kl else "short" if "short" in kl else "other"] += 1
    ar = c.get("arena_rotation", {}) or {}
    out[a] = {
        "setups_enabled": len(en), "sides_by_name": sides, "enabled": en,
        "risk_per_trade_pct": ac.get("risk_per_trade_pct"), "slots": ac.get("slots"),
        "buying_power_multiple": ac.get("buying_power_multiple"),
        "max_positions_per_strategy": ac.get("max_positions_per_strategy"),
        "max_setup_daily_loss_r": ac.get("max_setup_daily_loss_r"), "max_daily_loss_r": ac.get("max_daily_loss_r"),
        "max_trades_per_day": ac.get("max_trades_per_day"), "min_shares": ac.get("min_shares"),
        "loss_stops_cost_r": a in (ac.get("loss_stops_cost_r_accounts") or []),
        "latch_counts_open": a in (rk.get("latch_counts_open_accounts") or []),
        "max_stop_cost_r": lv.get("max_stop_cost_r"), "scale_out_max_per_day": lv.get("scale_out_max_per_day"),
        "block_twin_same_symbol": lv.get("block_twin_same_symbol"), "retry_after_release": lv.get("retry_after_release"),
        "longs_first_on_ties": lv.get("longs_first_on_ties"), "max_lots_per_symbol": lv.get("max_lots_per_symbol"),
        "burst": [lv.get("burst_max_entries"), lv.get("burst_window_min")], "no_entry_before": lv.get("no_entry_before"),
        "split_tape_short_gate": (lv.get("split_tape_short_gate") or {}).get("enabled"),
        "universe_top_n": (c.get("universe") or {}).get("top_n"),
        "arena_rotation": a in (ar.get("accounts") or []), "gy_footrace": bool((c.get("gy_footrace") or {}).get("enabled")),
        "shadow_setups": c.get("shadow_setups") or [], "strategies_exclusive": c.get("strategies_exclusive"),
        "baseline_shadow": (c.get("baseline") or {}).get("account") == a,
    }
d = ROOT / "research" / "arena_1130" / "out"
d.mkdir(parents=True, exist_ok=True)
(d / "state.json").write_text(json.dumps({"asof": ASOF, "accounts": out}, indent=1))
for a, v in out.items():
    print(a, {k: v[k] for k in v if k not in ("enabled", "shadow_setups")})
