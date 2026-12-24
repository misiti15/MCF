"""Collects the skeptic verdict into results.json. Educational only - not financial advice."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); j = lambda f: json.load(open(f"{H}/{f}"))
r = dict(
 note="Overall skeptic, A7 seat-use. Live (paper, run 1), Testing A-H + Setup Generator, 12-07..12-24. Educational only - not financial advice.",
 final_verdict="PROMISING under the pre-registered T4 bar, by the letter only; not PASS and not actionable. T1/T3 description. T2a not shown. T2b not shown safe. T5 not shown.",
 numbers=dict(case_i_pct=[10.015, 9.16], case_i_lower=[3.6, 3.1], supply_cap_pct=[3.4, 3.0], supply_cap_10_seat_days_pct=[1.4, 1.6], holdout_check="5 made vs 22.0 forecast; 14.6 after the drift of setups already in place"),
 new_checks=["T4: without H's 12 free seats (all on the half day) case (i) is +9.26% / +9.16%",
  "T4: setups already in place fell from 0.148 to 0.098 net strict per seat-day, fit to hold-out; explains part, not all, of the miss",
  "T4: at the fit rate of setups already in place, case (i) is +5.9% / +5.4%",
  "T2a: 38 of H's 42 skips since 12-07 were lot caps where only the setup's own lots held the symbol; 39 of 42 are L3-gap-slope-fromopen-FD",
  "T2a: leaving out own-lot skips, H's share is <= 0.29% in every 5-session window and 113 of its 137 failed empty seat-days would have passed (F 10 more). Exploratory",
  "T2b: the 5 direct newcomer blocks are confirmed from the logged holder; they are 4 distinct symbol-days"],
 configurations=dict(tracks_planned=22, tracks_exploratory=44, verifiers=54, skeptic_exploratory=28, total_as_run=148,
  note="Pre-registered 20; the tracks list 22 because half-day repeats and the active-day readout are counted inside tracks. At least 10 verifier items repeat planned ones, so 148 overstates distinct cuts; quote 148.",
  skeptic_list="own-lot audit 1; leave account out 5; leave fit session out 8; leave top 3 arrivals out 1; rate of setups in place 2; drift-adjusted forecast 1; drop hold-out session 6; free seats without H 1, without H and A 1; raw supply cap 1; 10-seat-day cap 1"),
 justified_proposals=["Nightly machine-readable candidate list (housekeeping, read-only)", "Split own-lot skips from other-setup skips in the nightly note (display only, no rule change)"],
 spot=j("spot.json"), heldby=j("heldby.json"), selfcap=j("selfcap.json"))
json.dump(r, open(H + "/results.json", "w"), indent=1)
