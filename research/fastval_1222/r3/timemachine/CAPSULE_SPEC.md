# Session input capsule: schema + nightly archive job spec (TIMEMACHINE, spec only)

*Educational only — not financial advice. Spec only: nothing here is implemented in the repo. Any implementation is a
housekeeping PR for the owner / build session to decide on (it touches no setup, exit or Primary path).*

## Why
A faithful replay of session D needs the inputs live had at D. Today most are recoverable from git history and the
bar releases, but three are not, and those three set the limit on how many faithful sessions exist:
1. **priors** (the prep's `build_priors` output) live only in the Actions cache (`priors-<day>`), which GitHub evicts.
   We rebuild them from the release packs. That is the same recipe as the 23 known-good sessions, but not a recording.
2. **code as traded**: the replay always runs today's runner and strategy code. Runner behaviour changed many times
   in 10-20..11-03 (5-minute clock gate 10-26, cost filter 10-29, latch 10-23, slow-poll fix 10-22 and others).
   Frozen setups and config snapshots do not capture that.
3. **decision quotes** are recorded only from 11-18 (quotes/<d>/). Before that, spreads are modelled.

## Capsule schema (one folder per session D: ~20 MB of bar packs already published, plus ~45-60 MB of poll logs
## across 10 accounts, ~13 MB of priors and ~1 MB of everything else)
| key | content | source today | recoverable 10-22..11-17 | size |
|---|---|---|---|---|
| bars/1min | RTH 1-minute bars of the full live universe | release bars-YYYY-MM 1min-D | yes (from 10-06) | ~15 MB |
| bars/1day | ~80 days of daily bars the prep read | release 1day-D | yes (from 10-06) | ~4 MB |
| priors/D.pkl.gz | **the live prep's priors object** | Actions cache only | NO, rebuilt (5-minute profiles partial before 10-30) | ~13 MB (or ~2 MB as parquet of the used fields) |
| universe/<acct>.csv.gz | universe.csv incl. shortable / ETB / ADV / ATR as of the open | data-branch history (`git log -- universe.csv`) | yes; 3 account-sessions had none before the open | ~0.2 MB each |
| setups/<acct>.json | frozen strategies / exits / shorts / live / universe blocks | data branch setups/D.json | yes | ~5-90 KB |
| config/<acct>.yaml | merged default + account yaml at the code commit before the open | code-branch history | yes (needs full history, the local clone is shallow) | ~60 KB |
| code.sha | code commit the runner ran | workflow run metadata | yes via commit dates; NOT replayable with today's harness | - |
| earnings/<acct>.json | earnings blackout | data branch | yes | ~20 KB |
| polls/<acct>/ | poll t, fetch ms, late / miss lists, marks | data branch polls/D | yes from 10-22 (none 10-06..10-21) | 1-8 MB per account |
| quotes/<acct>/ | bid/ask used at each decision | data branch quotes/D | from 11-18 only | ~0.1-0.5 MB |
| borrow/D.csv.gz | Alpaca shortable / ETB snapshot | mcf-data-borrow | 15 dated files from 11-04 (gaps) | ~0.5 MB |
| journal slice | run 1/2/3 signals + trades of D | journal.db | yes | ~1 MB |

## Nightly archive job (spec)
- **When:** after the store-bars job publishes 1min-D / 1day-D (~17:30 ET), before the 19:17 brief. Read-only on
  live state; never touches orders.
- **Write:** release asset `capsule-D.tar.zst` on a `capsule-YYYY-MM` release (same pattern as bars-YYYY-MM), so the
  data branches do not grow.
- **Content:** every row above for every account that traded D, plus (new) (a) the priors object exactly as the
  prep built it (pickle, or parquet of the fields the strategies read: prev_close / high / low, atr, adv, avg_cum,
  avg_move, tail5, sma20), copied from the prep job's workspace before the cache is evicted; (b) the runner code sha
  and the `pip freeze` hash; (c) the Alpaca borrow snapshot taken at 09:25 ET EVERY session (today it has gaps).
- **Checks:** each capsule carries a manifest with sha256 per file, the universe built_at (must be D or D-1), the
  poll count per account, and `replay_ready: true|false` with the missing items listed.
- **Retention:** keep forever (about 6-7 GB a year).
- **Use:** `mcf/replay` reads a capsule in place of today's git-history lookups (`store.live_universe`,
  `livecal.shortable_on`, `harness.config_at`), so a replay works from a shallow clone.
- **Code era:** to replay sessions under the code that traded them, the replay harness needs a compatibility layer, or
  else a rule: the faithful window starts at the last runtime-behaviour change. Measured here: sessions before the
  10-27 lab clock gate are not faithful under today's code (56% of live lots' worth of extra trades that live never
  signalled). Recorded decision quotes (from 11-18) are the single most valuable input: turning them off on
  known-good sessions cost 11.7 pp of match and added 21 pp of extra trades (out/results_summary.json, by_era and
  ablation).
