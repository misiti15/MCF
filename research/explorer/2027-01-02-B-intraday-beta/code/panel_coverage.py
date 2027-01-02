"""B27 panel coverage: one row per built session -> results/panel_coverage.csv, and results/panel_notes.md (sessions cut short, odd things).
Coverage only: no beta, no outcome. Usage: B27_DATA=<dir> python panel_coverage.py     Educational only - not financial advice."""
import json, os
import numpy as np, pandas as pd
import panel_lib as L
RES = os.path.dirname(os.path.abspath(__file__)) + "/../results"; os.makedirs(RES, exist_ok=True)
rows, big = [], []
for d in L.sessions(full_only=False):
    z = L.load(d); i = L.spy_index(z); c = z["c"]; has = np.isfinite(c); n = len(z["sym"]); dd = z["d_dates"]; real = dd[dd != ""]
    share = has.mean(0); live = np.flatnonzero(share >= .25); last_bar = int(live.max()) if len(live) else -1
    rows.append(dict(session=d, n_symbols=n, n_daily20=int((z["d_n"] >= 20).sum()), n_daily40=int((z["d_n"] >= 40).sum()), daily_dates=len(real),
        first_daily_date=real[0], share_bars_0950_1555=round(float(has[:, 4:78].mean()), 4), spy_bars=int(has[i].sum()), spy_bars_0950_1555=int(has[i, 4:78].sum()),
        last_minute=int(z["m_last"]), last_bar_with_prints=last_bar, n_flag_big_daily=int((z["d_big"] > 0).sum()), adjustment=str(z["adj"]),
        kind="half day" if d in L.HALF else "full"))
    for j in np.flatnonzero(z["d_big"] > 0):
        for q in np.flatnonzero(np.abs(z["d_ret"][j]) > .5): big.append((str(z["sym"][j]), str(dd[q]), round(float(z["d_ret"][j, q]), 3)))
t = pd.DataFrame(rows); short = t[(t.last_minute < 389) | (t.spy_bars < 78) | (t.share_bars_0950_1555 < .9)]; cut = short[short.kind == "full"]
t.loc[cut.index, "kind"] = "cut short"; t.to_csv(RES + "/panel_coverage.csv", index=False)
assert set(cut.session) == L.CUT and set(short.session) == L.HALF | L.CUT, (sorted(cut.session), sorted(set(short.session) ^ (L.HALF | L.CUT)))
B = pd.DataFrame(sorted(set(big)), columns=["symbol", "date", "daily_return"]); B.to_csv(RES + "/panel_big_daily_returns.csv", index=False)
log = json.load(open(L.DATA + "/build_log.json")) if os.path.exists(L.DATA + "/build_log.json") else {}
full = t[t.kind == "full"]; clock = lambda m: f"{9 + (30 + m) // 60:02d}:{(30 + m) % 60:02d}"
f = lambda s: "\n".join(f"| {r.session} | {clock(r.last_minute)} | {r.spy_bars} | {r.last_bar_with_prints} | {r.share_bars_0950_1555:.1%} |" for r in s.itertuples())
head = "| session | last 1-minute bar (ET) | SPY 5-min bars (of 78) | last 5-min bar with prints | share of bars present 09:50-15:55 |\n|---|---|---|---|---|\n"
low = full.nsmallest(5, "share_bars_0950_1555")
open(RES + "/panel_notes.md", "w").write(f"""Educational only — not financial advice

# B27 panel notes (data only, nothing scored)

Source: **2-year history bars** (stored SIP 1-minute packs in the GitHub releases, made into 5-minute bars). No Alpaca calls. Locked block 2024-11-01..2025-02-28 never read.

- **Sessions built:** {len(t)} ({t.session.min()}..{t.session.max()}; none in 2024-11-01..2025-03-31). Packs listed: {len(log.get('sessions', []))}; failed to build: {log.get('bad', [])}.
- **Full sessions usable:** {len(full)}. Half days: {len(short) - len(cut)}. Cut short: {len(cut)}.
- **Symbols per session:** median {int(t.n_symbols.median())} (min {t.n_symbols.min()}, max {t.n_symbols.max()}).
- **Daily history:** the packs hold about 80 calendar days, so at most {t.daily_dates.max()} prior daily returns, not 60 (median {int(t.daily_dates.median())}, min {t.daily_dates.min()}).
  Sessions with fewer than 40 daily dates: {int((t.daily_dates < 40).sum())} ({t[t.daily_dates < 40].session.min()}..{t[t.daily_dates < 40].session.max()}: the pack starts 2025-03-01, right after the locked block).
  Sessions with fewer than 20 daily dates: {int((t.daily_dates < 20).sum())}.
  Median share of symbols with >= 20 daily returns: {(t.n_daily20 / t.n_symbols).median():.1%}; with >= 40: {(t.n_daily40 / t.n_symbols).median():.1%}.
- **Adjustment:** {', '.join(sorted(t.adjustment.unique()))}-adjusted only (as of each pack's fetch date). Not dividend-adjusted: ex-dividend days read slightly too low.
- **5-minute bars present 09:50-15:55 on full sessions:** median {full.share_bars_0950_1555.median():.1%}, lowest {full.share_bars_0950_1555.min():.1%}. SPY has all 78 bars on every full session.

## Sessions cut short (stored 1-minute file stops early) — drop these
{head}{f(cut)}

## Half days (13:00 close) — no real 15:55 bar
The stored files keep the thin late prints after 13:00 (SPY shows all 78 bars, about 15-19% of symbols print), so a half day is NOT visible from the file's last minute: use the list (`panel_lib.HALF`) or the share of bars present.
{head}{f(short[short.kind == 'half day'])}

## Full sessions with the thinnest bars (kept)
{head}{f(low)}

## Daily returns above 50% in size (flagged, kept)
{len(B)} symbol-dates on {B.symbol.nunique() if len(B) else 0} symbols (list: panel_big_daily_returns.csv; per session: `d_big` in the npz and `n_flag_big_daily` in panel_coverage.csv).
The pack cannot tell a real move from a missed split. `panel_lib.daily_beta(..., drop_big=True)` leaves them out.
""")
print(t.describe().T.to_string()); print(short.to_string()); print(len(B), B.symbol.value_counts().head(15).to_dict())
