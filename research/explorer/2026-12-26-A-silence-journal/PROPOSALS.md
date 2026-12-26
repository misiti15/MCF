Educational only — not financial advice

# A12 proposals (nothing applied; the coordinating session decides what goes to the owner)

**Worth a look first: faults in today's live code.** All are reliability fixes, but 1 and 2 touch the live trading path, so they need tests, the usual review and a merge outside market hours.
1. **Remember a daily stop across a restart.** Write the moment a setup's -2R stop fires, so the next job restores it. `status.json` already lists stopped setups, so the data may be there.
   It restores the existing rule and adds no new one, but it would block some entries that slip through today. Seen once, in Session replay. **Count it Live first (topic A56).**
2. **Write the journal row before asking the broker for positions** (`runner.py:1887`). Today a failed call can leave a live order with no signal row. Count first (A57).
3. **Show setups that failed to load** in the status file, and warn on an unknown class name. Report only.
4. **Morning stock-data file shared by all accounts** (`trade.yml:142`): decide whether that is intended. If not, put the account name in the key; each account would then build its own, which costs start-up time.
5. **Repair the 12-02 and 12-15 bar files** (both stop mid-session). First raised in factory_1218 and again in A2; they still spoil replays of 12-03 and 12-16.

**Silence journal**
6. Do not build the prototype in `prototype/`.
7. If wanted, test the small version (A55): one report-only counter where old signals are dropped, plus a nightly offline check. Pre-register it and score it on sessions from 12-28.

**Not proposed:** late entries, faster polls, looser conditions, or continuing to trade after a setup raises an error. No silent seat is a reason to bench or trim.
