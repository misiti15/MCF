# Draft: tests and code that would need updating (ARENA-1130 option A1, NOT applied)

*Educational only — not financial advice.*

## Dry run (11-30, throwaway detached worktree from origin/claude/intraday-trading-system-witis4 @ c0b7b8c085; deleted, never committed or pushed)
1. `python research/arena_1130/draft/apply_draft.py <throwaway> --option A1 --effective 2026-12-01`
   → 77 changes. The enabled-set check is **OK**: every account's enabled set = today's set ± the 27 map moves.
   Setups per account: primary 16, testing 18, testing2 18, explore1 18, livelab 18, testingd 18, testinge 18,
   testingf 18, gen 24, graveyard 34.
2. `python -m mcf.report.assignments --at "2026-11-30 16:05"` → ran clean. `asof_session` is 2026-12-01 and
   `last_change` holds 27 changes.
3. `pytest -q`: **76 failed, 1000 passed, 1 skipped** (7m25s).
   - The baseline (same commit, no change) gave **1 failed, 1075 passed** (10m46s).
   - That one failure is `test_poll_log.py::test_overhead_and_size_on_a_live_sized_universe`, a timing test, pre-existing
     or load-related. It failed in both runs.
   - So **75 failures come from the change**.

## Why so many: default.yaml is both "Primary" and the base of every test fixture
Many runner tests build a `PaperRunner` from `load_config()` with `MCF_ACCOUNT` unset. That is Primary, i.e. default.yaml.
They then assert Primary-era behaviour:
- twin block on;
- retry-after-release off;
- no scale-out cap;
- no cost filter;
- the 0.25% risk;
- the −2R latch / −20R halt.

Rewriting default.yaml's `account` / `live` blocks therefore changes the fixture of about 35 unrelated execution tests:
- `test_live_scale_out` 15;
- `test_twin_and_setup_loss` 6;
- `test_friday_switches` 6;
- `test_retry_release` 4;
- `test_u9_execleaks` 2;
- `test_live_ready_lr` 2.

**Recommended implementation change:**
- Keep default.yaml as the neutral base.
- Add `config/account_primary.yaml` as a normal overlay carrying the arena standard.
- This needs a one-line change in `mcf/config.py`. Today `acct_file` is `None` for `primary`, so it would load
  `account_primary.yaml` when present.
- Execution tests keep their fixture. Only the account tests below change.
- The Primary-only keys in `default.yaml` still need care:
  - `risk.*_accounts: [primary]`, `loss_stops_cost_r_accounts`;
  - `baseline`;
  - `shadow_setups`;
  - `mcf/execution/safety.py` `ACCOUNTS_DEFAULT = ("primary",)`.
  They keep naming "primary" as the account with the Friday switches. Under A1 those switches are off, so behaviour
  is unchanged, but the names should be reviewed.

## Failing tests by file (75), and what each needs
| File | Fails | Needs |
|---|---|---|
| test_live_scale_out.py | 15 | Fixture: pin `scale_out_max_per_day: null` and Primary-era live keys in the test config, or use the overlay route above |
| test_twin_and_setup_loss.py | 6 | Fixture (twin block on, −2R latch); `test_accounts_config` asserts Primary's latch → update to A1 (no latch outside GY) |
| test_friday_switches.py | 6 | LATCH-OPEN / scaled-halt tests need a latch / −20R halt in the fixture: set them in the test config |
| test_ult1119_deploy.py | 6 | Map moved ULT-05 / 13 / 14 / HV1: update the expected homes and the ledger / assignment checks |
| test_retry_release.py | 4 | `test_default_config_has_flags_off_and_testing_on` → flags on everywhere; fixture for the off case |
| test_remedyq_1120.py | 4 | L3-fromopen-RQa-1230 moved Testing F → D: expected home |
| test_new_accounts_1111.py | 4 | D / E / F setup lists and labels (Testing G / H) |
| test_gen_account.py | 3 | Gen sizing (300 slots / 1.8 BP → 400 / 2.0, 0.125%); "other accounts unchanged by the loader" (testing / testing2 now exclusive) |
| test_lowrep_1104.py | 3 | ROLL1 move checks (B / C lists changed by the map; low-rep rule kept) |
| test_c3_epoch_rot_score.py | 2 | BASE1 primary-only and NS5 "runs in On Deck only" → BASE1 off; label |
| test_primary_sizing.py | 2 | Primary slot ~$4,000 → $500; "testing accounts unchanged" |
| test_testing_sizing_1116.py | 2 | "On Deck / Primary / Graveyard unchanged" → On Deck and Primary now TSZ1-sized; Graveyard unchanged (pinned) |
| test_new_accounts_1103.py | 2 | B / C own-setup lists |
| test_live_ready_lr.py | 2 | LR3 Primary halt / latch on cost R → fixture with a halt and latch |
| test_graveyard_account.py | 2 | "caps lower than testing" (testing2 now 400 slots); "moves switched off at source" (the default.yaml block in exclusive accounts) |
| test_wb_deploy_1116.py | 2 | WB copies moved (CWT14-pdl-WB3, MF2-FD-WB3, NM-RWN5-WB3): expected homes; "not beside parent" still holds |
| test_u9_execleaks.py | 2 | Fixture (the CF now on in default.yaml skips the test's short before the stop-passed check) |
| test_allocate.py | 1 | `apply` edits on testing / testing2 with strategies_exclusive |
| test_cost_filter.py | 1 | "testing accounts only" → CF on in every non-GY account (PROT-22 decision) |
| test_gen_keep.py | 1 | Every generated setup in Gen: 7 GEN setups now live in G / H (they already lived in A-F) |
| test_lab_context.py | 1 | ST7Q / NS3V1 configured: source / destination of moved blocks |
| test_od1118.py | 1 | `arena_rotation.accounts` now includes primary / testing |
| test_rotation.py | 1 | Guest pairs consistent: moved blocks lose their stale `benched` / `guest` keys (the draft drops them; the test expects pairs) |
| test_team.py | 1 | "team config is Primary rules": Team reads default.yaml as Primary rules; pin the Team config to the old Primary keys |
| test_testing2.py | 1 | Testing A overlay checks (exclusive flag, slots) |

## Code (reporting / wiring) that changes with A1, outside config
- **Display names "Primary" / "On Deck"** become "Testing H" / "Testing G" in:
  - `mcf/report/assignments.py` (ACCOUNTS), `blueprint.py`, `daily_post.py`, `playing_time.py`, `team.py`;
  - `docs/live/index.html`.
- **Arena lists:**
  - `mcf/report/footrace.py` ARENA and `mcf/rotation.py` ARENA_ACCOUNTS gain `primary`, `testing`.
  - `mcf/report/assignments.py` SPLIT_ACCOUNTS: review.
- **Primary-as-scoreboard:**
  - `daily_post.py` and `brief.py` (Primary P/L headline, OUT-SCORE);
  - the intraday Primary monitor and glitch checks (owner inbox routines);
  - `c3score.py` (BASE1 diff).
  - All of them are replaced by the Virtual Primary scorecard (VPRIMARY-1130 Part 4, a reviewed change to c3score or
    the shadow book; rule 31).
- **Leaderboard "true metrics"** (PLAN section 4):
  - `mcf/report/scorecard.py` `leaderboard()` gains C10, pile-up days / lot share / flaw score / R w/o pile-up,
    R per setup-day, the −2R-latch R, the regime tag and lots/week;
  - `docs/live/index.html` gains the columns and the regime-clean toggle.
- **Workflows:** `.github/workflows/trade.yml` needs no matrix, keys, prefix or branch change. Its comments name
  "primary" / "testing".
