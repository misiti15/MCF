"""Write results/panel_manifest.json from the built panels (counts and flags only; no returns by group). B20_DATA=<dir> python make_manifest.py"""
import glob, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_panel as B
OUT = os.environ["B20_DATA"]; RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
J = json.load(open(f"{OUT}/catalog.json")); bad = json.load(open(f"{OUT}/bad.json"))
days = sorted(os.path.basename(f)[:10] for f in glob.glob(f"{OUT}/panel/*.npz")); S = {}; miss_always = {}
NYSE_HALF = ["2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"]     # scheduled 13:00 ET closes inside the window
for d in days:
    z = np.load(f"{OUT}/panel/{d}.npz"); sy = set(z["sym"]); i = list(z["sym"]).index("SPY")
    S[d] = dict(n=len(z["sym"]), prev=str(z["prev"]), n_prior=int(z["n_prior"]), n_dret=int((z["d_dates"] != "").sum()), mar25=int(z["mar25"]), last_min=int(z["last_min"]),
                late_share=round(float(z["late_share"]), 4), half_day=int(z["half_day"]), truncated=int(z["truncated"]), spy_bars=int((~np.isnan(z["c"][i])).sum()))
    m = [s for s in B.ALWAYS if s not in sy]
    if m: miss_always[d] = m
import pandas as pd
bd = [x.strftime("%Y-%m-%d") for x in pd.bdate_range("2024-09-16", days[-1])]
gaps = [x for x in bd if x not in J["listed"] and not B.locked(x)]
n = np.array([v["n"] for v in S.values()]); half = [d for d in days if S[d]["half_day"]]; trunc = [d for d in days if S[d]["truncated"]]
man = dict(source="2-year history bars (stored SIP 1-minute packs, GitHub releases; no Alpaca / MarcoFlow calls)",
    panel_dir="$B20_DATA/panel/<day>.npz (outside git)", sessions_built=len(days), first=days[0], last=days[-1],
    sessions_listed_in_releases=len(J["listed"]), failed=bad,
    not_built=dict(**{"2025-03-03": "first session after the locked block: no earlier session allowed for previous close / ADV"},
                   **{d: "listed but no panel" for d in J["listed"] if d not in days and d != "2025-03-03"}),
    weekdays_without_a_pack=dict(note="US market holidays unless stated", days=gaps),
    locked_block="2024-11-01..2025-02-28 never listed, downloaded or read (footer ts check before load + row assert)",
    universe="mean $ volume of last 20 earlier sessions >= $3M and last close >= $3, >= 14 earlier daily bars, traded on last earlier session; plus ALWAYS list",
    always=B.ALWAYS, always_missing_by_session=miss_always,
    always_missing_sessions_count={s: sum(s in v for v in miss_always.values()) for s in B.ALWAYS if any(s in v for v in miss_always.values())},
    always_missing_note="pack limitation, not a builder filter: each stored pack holds only that session's point-in-time universe (~3,900-5,200 symbols); "
        "a symbol listed here is absent from the raw 1-minute AND daily pack on those sessions (verified on 2025-06-17 and 2026-12-23). "
        "UUP and FXB are in no pack; FXE in 12 sessions; INDA in 220. SPY QQQ IWM, the 11 sector SPDRs, XBI SMH KRE XOP GDX XME VGK EWJ FXI EWT EWY are in every session.",
    symbols_per_session=dict(min=int(n.min()), median=float(np.median(n)), max=int(n.max()), min_day=days[int(n.argmin())]),
    half_days=dict(rule="last print >= 12:55 ET and < 15% of 1-minute rows at/after 13:05 ET", detected=half, nyse_scheduled=NYSE_HALF, match=half == NYSE_HALF,
                   note="live-tier packs show thin late prints after the 13:00 close, so 'no prints after 13:00' was implemented as 'almost none'"),
    truncated_packs=dict(rule="minute pack stops before 12:55 ET (incomplete capture, not a half day)", days={d: f"last print {9 + (S[d]['last_min'] + 30) // 60}:{(S[d]['last_min'] + 30) % 60:02d} ET" for d in trunc},
                         note="unusable for an 11:30/12:30 -> 15:55 study; exclude"),
    march_2025=dict(sessions=[d for d in days if S[d]["mar25"]], handling="no 1day pack opened; previous close / ADV / ATR / daily returns from earlier March 2025 1-minute packs only "
        "(daily proxy = 09:30-15:59 bars, close = 15:59 bar close, volume = sum of minute volume: no closing-auction print, so ADV is slightly low)", flag="mar25=1, n_prior = earlier sessions available",
        n_prior={d: S[d]["n_prior"] for d in days if S[d]["mar25"]}, caution="ADV uses n_prior (<20) sessions and ATR fewer than 14 until 2025-03-21; d_ret has n_prior-1 returns; "
        "April 2025 daily packs start 2025-03-03, so d_ret reaches 60 only from late May 2025"),
    clock_mismatch_sessions_built=[d for d in days if "2024-10-28" <= d <= "2024-10-31" or "2025-03-10" <= d <= "2025-03-28" or "2025-10-27" <= d <= "2025-10-31" or "2026-03-09" <= d <= "2026-03-27" or "2026-10-26" <= d <= "2026-10-30"],
    fields="sym adv atr pc prev n_prior mar25 d_ret[n x 60] d_dates[60] o h l c v [n x 78 float32; bar k starts 09:30 + 5k min ET; NaN = no print] last_min late_share half_day truncated",
    per_session=S, disclaimer="Educational only - not financial advice")
json.dump(man, open(f"{RES}/panel_manifest.json", "w"), indent=1)
print({k: v for k, v in man.items() if k not in ("per_session", "always", "march_2025")}); print(man["march_2025"]["n_prior"])
