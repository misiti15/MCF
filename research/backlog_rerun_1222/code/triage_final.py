"""BLR-1222 triage, hand pass: overrides on top of triage.py's automatic buckets (every override has a reason).
Writes inventory_final.csv and prints the bucket counts. Educational only - not financial advice."""
import csv
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
T = "TESTED"
OV = {
    # 'idea' / parked rows whose notes already carry a 2-year (or lab) score -> already failed a pre-registered test
    **{k: (T, "notes carry a prior score (refuted / no edge after costs)") for k in [
        "heat-original", "obos-vwap-ma", "rw-tp1_atr20", "rw-tp_slope_rip", "rw-wg1_pdl_fade", "rw-t4_long_vwapmf",
        "rw-t4_both_sectormf", "sw-w3-connors-rsi3-daily-locked", "sw-w3-rev5-k20-daily-locked",
        "tf1019-primary-no-bar-minutes", "swarm1017-rework-ns-RWN3", "swarm1017-mfr1-fri-long", "swarm1017-rw-RWR1",
        "swarm1017-rw-RWR2", "swarm1017-rw-RWR3", "swarm1017-rw-RWR4", "swarm1017-rst1-l3-spyup-pm-short",
        "AMS-N2-N3-quiet-morning-short", "swarm1017-arena-pm-belowvwap-orh-long", "swarm1017-etf-late-dip-di",
        "swarm1017-etf-late-dip-adx", "ex30-MC3-vwap-glued-stretch-long", "ex30-G2-2-lwick-brlo-heatlo-W2-t1s05-long",
        "ex30-G2-3-uwick-brhi-d20hi-W2-t1s1-long", "ex30-TM3-gapup-drift-powerhour-short", "bdi1015-idxdip-gapdn-earlylow",
        "bdi1015-idxdip-pc-spy100", "nightly-1109-mf-short-broad-etf-skip", "qqqopen-1127-idx6-qqq150-trail",
        "beg-1120-quietgap-early-entry", "mh-1209-ld5", "bdi-fade-opening-swing", "beg-1120-orb15-trigger-edge"]},
    # rule-26 guardrail list
    **{k: ("GUARD", why) for k, why in [
        ("bdi-tod-ns2-lineage-skip-1305-1400", "gate on a proven setup lineage (RW6 / NS2)"),
        ("tod-midday-weakness-per-setup", "STOP2 (2): per-setup live filter from short samples"),
        ("regime1102-fade-1000-forward", "day-type on/off switch"),
        ("bdi1014-st2-wrong-side", "STOP2 (2): per-setup live filter from a short live sample"),
        ("top20-1110-CWT09-vwaploss-g5-skip-price-lt20", "gate on a proven setup (CWT09 is a top-10 bench setup)"),
        ("sat1107-index-first-open-two-sided", "day-type switch (side picked from the index at the open)"),
        ("scout-1124-mr-long-family-momentum-gate", "day-type / family on-off gate"),
    ]},
    # decisions about existing setups, policies, infrastructure: not entry ideas
    **{k: ("NOT-SETUP", why) for k, why in [
        ("loop-1008-heat-fade-long-review", "retire review of a live setup (decision, not an idea)"),
        ("loop-1009-heat-fade-short-open-drain", "review of a live setup (decision, not an idea)"),
        ("swarm1017-mf-retire-review", "rule-20 retire review (decision)"),
        ("swarm1017-cwt-retire-review", "rule-20 retire review (decision)"),
        ("swarm1017-rw-st-retire-review", "rule-20 retire review (decision)"),
        ("bdi-tod-policy-fullday-default", "research policy, not an entry"),
        ("sw-w1-live-sma100-column", "live-frame infrastructure"),
        ("tf1019-primary-te-thresholds", "timeframe infrastructure"),
        ("guild-1110-d3gen-worst-quarter-screen", "Generator screening rule (forward test pre-registered)"),
        ("bdi-art-daily-sma50", "filter with no entry of its own (would be a gate on existing setups)"),
        ("bdi-art-ad-divergence", "filter with no entry of its own"),
        ("bdi-vid-daily-ema200", "filter with no entry of its own; 200 daily bars exist only from mid-2025"),
    ]},
    **{k: ("DESIGN", why) for k, why in [
        ("papers-1119-rsi-session-boundary", "fix to existing setups = new copies (Workbench domain)"),
        ("papers-1119-fade-intraday-component", "family remedy for existing fade setups (Workbench domain)"),
        ("bdi1015-idxdip-late-low-trigger", "rework of the live IDX dip-bounce lineage (1,214 configs)"),
    ]},
    **{k: ("ENGINE", why) for k, why in [
        ("guild-1117-lasthalfhour-continuation", "15:30-15:55 entries are outside the E2 frames (end 15:00); pre-registered as forward-only Shadow"),
        ("scout-1201-uncmom1-open-volume-share-late-momentum-long", "15:25 entry is outside the E2 frames (end 15:00)"),
        ("mh-1029-open-drive-window", "09:35-09:45 entries: before the 09:50 frames and against the owner's 'never enter at 9:30' anchor (2026-11-14)"),
        ("nightly-1125-squeeze-stopcluster-flip-long", "trigger depends on the live family's stop cluster (needs a book replay, not a frame mask)"),
    ]},
    "mh-1121-defensive-rs-weak-open": ("SCORE", "scored with a 60-day beta proxy for 'defensive' (no sector map)"),
}


def main():
    rows = list(csv.DictReader(open(HERE / "inventory.csv")))
    for r in rows:
        if r["id"] in OV:
            b, why = OV[r["id"]]
            r["bucket_auto"], r["bucket"], r["why"] = r["bucket"], b, why + " [hand]"
        else:
            r["bucket_auto"] = r["bucket"]
    with open(HERE / "inventory_final.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    c = Counter(r["bucket"] for r in rows)
    print(json.dumps(c, indent=1))
    for r in rows:
        if r["bucket"] == "SCORE":
            print(r["line"], r["id"])
    return rows


if __name__ == "__main__":
    main()
