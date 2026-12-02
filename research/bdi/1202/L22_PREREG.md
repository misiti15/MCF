# swing1202-L22 pre-registration: shorts after a QQQ morning-low reclaim (index-turn timing)

Written and pushed **before** the two-year run (BDI daily 2026-12-02, ~17:35 ET). Research only; no trading change.
Educational only — not financial advice.

- **Swing (0b):** the Primary-candidates group's day: trough −1.29R at 09:56 → close +11.59R; the +12.87R leg was
  91% stock-specific. The group was *aligned with the index turn*: its shorts (NM-RWR4, 09:51-09:54) were realised by
  10:19, before QQQ's 10:24 low (−0.68% from its open), and its longs entered after 11:09. The arena did the opposite:
  shorts entered 11:00-12:59 lost −80.6R on 265 lots (nightly 12-02) while QQQ reclaimed its low.
- **Mechanism:** once the index has set a morning low and reclaimed half of it, the morning sellers are covering and
  dip buyers are in; a new short at 11:00-12:59 fights that flow, so it is a worse trade than the same setup's short at
  the same time on other days. **Falsified** if those shorts are no worse (setup-mix adjusted) than the same setups'
  11:00-12:59 shorts on other days.
- **Rule (1 config):** lab lists research/history2y/data/bt_lab1104 (production-cost r), all setups, side −1, entry
  tod 11:00-12:55; context table qqq_fo (QQQ % from its open, 5-min, from 09:50). TURN day: QQQ's lowest context close
  over 09:50-10:55 = lo ≤ −0.50%. Class A = short entries 11:00-12:55 on TURN days with qqq_fo at the entry bar ≥ lo/2
  (≥ 50% reclaimed). Class B = the same setups' short entries 11:00-12:55 on non-TURN days. Excess = r − the setup's
  class-B mean in the same split. Months from lib.months(); locked block never read (asserted).
- **Lineage / bar:** index-turn short timing L2 + L7 + L12 + L14 + this = 5 → t_required(5) = 1.79.
- **PASS (all):** VALID mean excess ≤ −0.05R with day-clustered t ≤ −1.79; TRAIN mean excess < 0; the implied remedy
  (skip class A) gains on VALID without its best day (> 0); ≥ 15 VALID TURN days with class-A entries. Reported, not
  gates: LATE, per family and per setup (≥ 20 class-A lots) how many improve / get worse by skipping A and by how much,
  A's share of shorts. Distinct from L14 (SPY ≤ −0.75% dip days, four families, near-time control; failed 11-17) and
  L7 (qqq_fo level ≥ +0.75%, failed): this is the QQQ low-reclaim timing for every setup. Any use of it would be a
  day-condition on live setups, which is on the guardrail list (rule 26): a pass goes to the owner, never live.
- **Forward shadow:** research/bdi/1202/fwd_l22.py (journal-only, 9 non-Graveyard accounts, QQQ 1-min): class-A vs other
  11:00-12:59 shorts per TURN session; day 0 (12-02) is in-sample.
