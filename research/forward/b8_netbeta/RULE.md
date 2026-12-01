Educational only — not financial advice.

# B8 net-market-risk cap: FROZEN 2026-12-01 (journal-only forward shadow)

*Research only. Journal-only: computed after the close from the journals. No order, no config, no slot, latch or halt
change, nothing sent to the runner (`risk.netbeta_shadow` in config/ is not touched). No trade can change because of
this file.*

Owner, MCF Board 2026-12-01: **"B8 = shadow"** — a journal-only net-market-risk cap tag on Testing H (was Primary),
Testing G (was On Deck) and Testing A, using the **shrunk 60-day beta that passed on the bench** (research/squeeze_1125),
scored at 20 sessions against a size-matched random block and a constant cut. Exploration (branch explore/2026-11-27,
DECISIONS.md D3 and MORNING_BRIEF item 3) flagged that the drafted runtime shadow had `betas_path: null` (beta 1.0 for
every symbol, never scored); this shadow builds the betas itself. Frozen before 2026-12-02; `RULE.sha256` holds this
file's sha256. Any change is a new rule with a new freeze date and a fresh count.

## 1. Rule (frozen; squeeze_1125 PREREG R1, B = 8)

- Each open lot carries `b = side × β × 0.01 × entry / |entry − stop|` (R per +1% SPY). NB = Σ b over the account's
  open lots at an entry decision. A new **short** would be blocked while **NB ≤ −8**; a new **long** while **NB ≥ +8**.
  Open lots are never touched.
- **β = the shrunk 60-session beta**: daily-return beta to SPY over the prior 60 sessions (≥ 20 observations, else
  1.0), shrunk `0.67·β̂ + 0.33`, clipped to [−3, 3] — `mcf.execution.safety.shrunk_beta`, the formula of
  squeeze_1125 live.py / build.py. Closes: Alpaca SIP daily bars, split-adjusted, **strictly before the session**
  (point in time). The nightly run writes `betas/<date>.json` ({symbol: β}) for every symbol the three accounts traded
  that day; `--betas-latest` writes `betas/latest.json` in the runtime `betas_path` format for a later decision (no
  config points at it).
- **Sequential would-be book** (as the bench): a lot the cap would block is left out of the book for later decisions.
- Accounts: `primary` (Testing H), `testing` (Testing G), `testing2` (Testing A). Run kind paper/live lots only.
- Not modelled: partial exits (a lot counts whole until its exit), buying power, slot reuse by blocked lots.

## 2. Logged (`shadow.py`, nightly after 16:15 ET)

`forward.csv`: one row per lot — account, setup, symbol, side, entry / exit time, β, b, NB before the entry,
would_block, R after costs (journal pnl_adj ÷ $ risk). `days.csv`: lots, blocks, blocked R, NB range, betas file,
share of symbols without a beta, half day.

## 3. Pass bar (fixed now, scored once)

Forward sessions from **2026-12-02**; 11-30 / 12-01 rows are sanity only, never counted. Scored **once**, at the first
`--score` with **≥ 20 complete sessions**. PASS needs **all** of:

1. ΔR = −Σ R of the would-block lots **> 0**, day-clustered **t ≥ 2.0**.
2. ΔR **above the 95th percentile of the size-matched random block** (the same number of lots blocked at random in
   each account-day, 2,000 draws) **and above the constant cut** (every lot scaled by 1 − f, f = the blocked share).
3. ΔR without the best session > 0, best session's share < 50%.
4. Setups better ≥ setups worse (sizes listed).

A positive ΔR that fails 2 is reported as **"insurance only"** (the bench label: "insurance, not edge"; on the zero-
expectancy book B8 cost −154R/yr). Always reported: per account, red account-days and worst-5 before / after, fires per
session, the rule / config changes inside the window (from 12-02 the −2R closed per-setup stop and −20R halt in every
account; ARENA moves; any epoch change). Configurations: **1** (B8; lineage squeeze_1125 5 configs, unchanged).

## 4. Decision it feeds

PASS or "insurance only" → a DECISION card for the owner, at a Friday-after-close epoch only, with the betas file
wired into `risk.netbeta_shadow.betas_path` as a reviewed config change. FAIL → B8 parked; no re-tune on this data.

## 5. Run

    python research/forward/b8_netbeta/shadow.py --date YYYY-MM-DD    # nightly after 16:15 ET, idempotent
    python research/forward/b8_netbeta/shadow.py --score               # status; verdict only at >= 20 sessions
    python research/forward/b8_netbeta/shadow.py --betas-latest        # optional: refresh betas/latest.json

Educational only — not financial advice.
