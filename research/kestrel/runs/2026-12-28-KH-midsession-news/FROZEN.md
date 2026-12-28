Educational only — not financial advice

# KH-02 FROZEN — what is scored on the HOLDOUT (written by analyst A from DEVELOPMENT data only)

**In plain words.**
1. No development cell passed the freeze bar (0 of 24; best day t +1.41 against 2.52), so by the PREREG rule there is NO finalist.
2. The holdout (2026-10-06..12-24, Live session bars, 53 scored sessions) is scored ONCE, on the primary test P0 only.
3. Holdout tests k = 1, so the bar is day-clustered t >= 1.50, one-sided, follow direction.
4. The descriptive rows D1-D17, trade form T1 and the two capture counts are run in that same single pass for P0 only; none of them can pass or fail anything.
5. Nothing else is scored on the holdout. No fade direction, no class or batch-hour cell, no exploratory row.

Basis: `ANALYST_A.md`, `code/analyst_a.py` (sha256 40af44c0a99b209b695c0b74db5480862f4e768d5fc44974b4658c2644989d7e), `analyst_a/results.json`. DEV = bar study on 2-year history bars; HOLDOUT = bar study on Live session bars; neither is Live trades.

## 1. The one frozen configuration: P0

| item | frozen value |
|---|---|
| files | `events_holdout.parquet`, `controls_holdout.parquet` (and `catalogue_holdout.parquet`, `pool_holdout.parquet` for capture) |
| event rows | `delay == 0` AND `is_earn == False` AND `absX >= 0.10` AND at least one control row with `variant == "P"`, `delay == 0` (inner join on `event_id`; same as `n_ctrl_P > 0`) |
| class set | ALL (no `hclass` filter) |
| sessions | every holdout session present in the file (53 scored; no further exclusion) |
| control | per event: mean of `adj_atr_60` over its control rows with `variant == "P"` and `delay == 0` |
| horizon | 60 minutes |
| per-event statistic | `e_60 = adj_atr_60(event) − mean adj_atr_60(its P controls)` (market-adjusted, ATR units, signed by the event's `side` = follow direction, as built) |
| test statistic | per-session mean of `e_60`, then the mean over sessions and `mcf.analytics.robust.day_t` of the per-session means |
| direction rule | follow only: PASS needs excess > 0, one-sided. A negative result is a "fade lead" at most, never a pass |
| bar | day-clustered t >= 1.50 (k = 1) |
| no trimming | no clipping, no winsorising, no symbol or session removed after the fact |

## 2. PREREG section 10 conditions computed for P0 in the same pass (all must hold for PASS)

1. Excess `e_60` > 0 with day t >= 1.50.
2. Per-event average of `e_60` > 0 without the best session AND without the top 2 sessions (sessions ranked by their summed `e_60`, `mcf/analytics/robust.py` convention); best-session share of the summed excess < 50%.
3. Event's own raw carry after cost > 0: per-session mean of `raw_60 × 1e4 − cost_strict_bp` > 0 (LR8-strict, per row), and T1 `t1_R_60` average > 0; both also > 0 without the best session. Engine label "KH-02 bar-return event study with costs".
4. Same sign on DEV and HOLDOUT (DEV P0 excess = −0.0003 ATR, day t −0.08: a positive holdout excess is NOT the same sign, so condition 4 cannot be met by a positive holdout result; stated here before the holdout is opened), and >= 100 holdout events on >= 30 sessions.
5. D16: the same statistic on `delay == 5` rows (events and `variant == "P"`, `delay == 5` controls, `absX >= 0.10` on the delayed build) is still > 0.

PROMISING / FAIL / INFRA exactly as PREREG section 10.

## 3. Reported in the same single pass, for P0 only, no gate

- D1-D8: `hclass` each of EARN, MNA, OFFER, FDA, LEGAL, ANALYST, DEAL, OTHER, at 60 minutes.
- D9: `e_5`. D10: `side > 0`. D11: `side < 0`. D12: `side < 0` AND `etb`.
- D13: `absX < 0.10` (non-earnings, with a P control). D14: controls `variant == "D14"`, `delay == 0`.
- D15: `is_earn == True`, `absX >= 0.10`, with a P control. D16: as section 2 item 5.
- D17: `fresh_share >= 0.5` vs `< 0.5`.
- T1: `t1_R_60` and `t1_gross_R_60` on P0 events, and the mean over each event's P controls as reference.
- Capture C1 and C2 as coded in `code/analyst_a.py` section 4 (C1: flag = non-earnings delay-0 event with `m_d < m_ext` and `sgn × (ext_px − p_dec) / atr14 >= 0.5 × move_atr`; base = the same flag over all ranked symbol-sides. C2: label = `fwd90_up_atr >= thr25(long)` OR `fwd90_dn_atr >= thr25(short)`; events with `in_cat`; base = pool rows with `in_cat`, `n_tag_day == 0`, `feed_cov`, not earnings, same session and `m_d`).
- Every row with n, sessions, avg, avg w/o best day, w/o top 2 days, best-day share, day-clustered t.

## 4. Not frozen (must not be scored on the holdout as a test)

- The other 23 gated cells (none passed on DEV).
- The post-hoc leads in `ANALYST_A.md` section 8 (ANALYST 15/30-minute fade, LEGAL class): they need their own pre-registration.
- The exploratory rows X1-X7.

## 5. DEV reference values for P0 (for the same-sign check and the report)

n 1,842 events, 93 sessions, 727 symbols; excess −0.0003 ATR (+0.44 bp); avg per event +0.0003; w/o best day −0.0011; w/o top 2 days −0.0023; best-day share 425% (total near zero); day t −0.08. Event raw carry +1.6 bp before costs, −4.9 bp after LR8-strict (6.5 bp = 0.084R mean). T1 −0.079R after costs (day t −4.60), +0.014R before costs. MDE on the holdout (53 sessions, placebo sd 0.040): about 0.0137 ATR = 4.3 bp = 0.055R.

Configurations scored on DEV by analyst A: 44 pre-registered + 10 exploratory = 54. Holdout configurations to be scored as tests: 1.
