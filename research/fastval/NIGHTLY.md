Educational only — not financial advice

# FASTVAL nightly: session-input capsule + fast check of generator setups

The owner picked ARCHIVE+SCORE for FASTVAL-1222 (confirmed in chat 2026-12-24). The code-branch ledger entry is
`2026-12-24-fastval-1222` (PR #341). Both steps are research only and carry weight 0. They never bench, kill, retire,
gate or promote a setup (rule 26), and they never change the effective-session weights (replay weight stays 0, SRCV1).
They place no orders and never write to a data branch.

## Commands (step 8 of `research/reps2/nightly.py`, after the prediction ledger; run from the research-branch root)

```
python research/fastval/capsule_nightly.py build --day <D> --out research/fastval/archive
python research/fastval/fastcheck.py --archive research/fastval/archive --out research/fastval/fastcheck --day <D>
python research/fastval/capsule_nightly.py verify research/fastval/archive/capsule-<D>.tar.xz   # any time later
python research/fastval/capsule_nightly.py unpack research/fastval/archive/capsule-<D>.tar.xz <dest>
```

- Run it after `git fetch origin` (all ten `mcf-data*` branches and the code branch) and after EOD. The build reads only
  what the live jobs already committed (`git show`), so the session's last poll chunk and EOD journal must be on the branches.
- Write-once: if a session already has a capsule and record, `build` only verifies them and prints `"kept": true`.
  Rebuild with `--force`, for example after a `partial` session is repaired, and say so in the nightly block.
- Commit three things: `archive/capsule-<D>.tar.xz`, `archive/<D>.json` and `fastcheck/<D>.json`. If the step fails it
  writes an ALERT line in the nightly block. It never stops the routine.

## What the capsule holds (Explorer-A A2 "small version", PROPOSALS P3 option B, no priors)

| stored in the file | by reference only | not recorded |
|---|---|---|
| universe.csv live committed on the morning of D (borrow flags), setups, earnings, every poll + quote chunk of D (byte-exact, decompressed so xz removes the repeats), D's journal slice (runs, trades, signals, orders), config yaml at the code commit live ran, code.json | 1-minute + daily bar packs (GitHub Release `bars-<YYYY-MM>`, name and size from docs/live/storage.json); borrow snapshot (sha256 only; Explorer-A found it stale on every session) | the priors object live built that morning (it lives only in the Actions cache; a rebuilt one is not a record); SIP quotes at arbitrary seconds; broker state |

`archive/<D>.json` holds the manifest (a sha256 for every member), facts per account (first and last poll, largest
poll gap, universe built_at, journal counts) and the size. `verify` re-hashes every member.

## Size per night

| session | capsule (tar.xz) | raw inputs | members | build time | verify | missing / partial |
|---|---|---|---|---|---|---|
| 2026-12-23 | **3.19 MB** | 157.2 MB (polls 142.6, universe 8.9, journal 3.3, config 1.1, setups 0.9, quotes 0.3) | 74 | 289 s (191 s on a re-run; xz -9e, 1 CPU) | ok | none |
| 2026-12-24 (half day, close 13:00) | **1.85 MB** | 82.6 MB (polls 68.9, universe 8.9, journal 2.6, config 1.1, setups 0.9, quotes 0.2) | 74 | 311 s | ok | partial: Setup Generator account had no poll for 434 s from 11:05:13 ET (a fact of the session, recorded as is); the bar pack was not on the release yet when the capsule was built at 13:4x ET (store-bars runs ~16:40 ET). Bars are by reference only, so the name `bars-2026-12/1min-2026-12-24.parquet` resolves once it is published |

At ~3.2 MB a full night (1.85 MB on the half day) that comes to roughly 0.8 GB a year, which is under Explorer-A's 4.6 MB estimate (xz instead of zstd,
polls decompressed before packing). Disk note: the build streams one member at a time and needs about 160 MB of scratch
space at most.

**Where the archive lives. Proposal, needs the owner's OK:** git is the pilot home. The capsules are committed to this
research branch (`research/fastval/archive/`), which costs about 3 MB a night on a repository of about 21 GB. Proposed
move: monthly GitHub Release assets `capsules-<YYYY-MM>` (asset `capsule-<D>.tar.xz`), the same way the bar packs are
stored (`bars-<YYYY-MM>`). The small `<D>.json` record would stay in git and the capsule would leave git history. Making
releases is an outward-facing repo action, so it waits for a yes. Until then the git pilot continues. If the owner says
no to both, keep only `<D>.json` and drop the capsule; the session inputs would then be lost after branch pruning.

## The fast check

**What runs tonight: the "Live signals" stage.** `fastcheck.py` reads journal run 1 signal rows from the archived capsules.
It needs no simulator and runs in under 1 s.
- Population: every `GEN-*` setup enabled and not benched in a non-Graveyard account.
- `dead?` flag: 0 signals on at least 5 seated sessions in a row, and none anywhere in the archive window.
- `dup?` flag: at least 80% of the setup's (symbol, side, minute) signal keys also belong to ONE other enabled setup, with
  at least 10 shared keys. Copies of the same parent (-FD / -WB<n> / -RQ..) are known twins and are left out of the comparison.

| session | window | GEN setups seated | fired | signals | dead? | dup? | note |
|---|---|---|---|---|---|---|---|
| 2026-12-23 | 12-23 only (1 session) | 109 | 36 | 417 | 0 | 0 | No flag can fire before 5 archived sessions. Highest overlap: GEN-261125-10 / GEN-261221-07 (both ORBfailUp PM QQQ longs), 5 shared keys = 45% / 29%. Below the bar; watch it. |
| 2026-12-24 | 12-23..12-24 (2 sessions) | 109 | 46 | 709 (both sessions) | 0 | 0 | Still below the 5-session minimum for `dead?`. |

**FASTSIG-KA engine stage: blocked tonight, not run.** The engine is the fastval_1222 r4 lone-setup replay as ported by
Explorer-A (t4_replay/engine.py). It is the one tool that can score generator setups before or without live seats. It
needs inputs this archive does not hold yet:
1. A priors object for D. It must be rebuilt (`build_priors_t1`) from the 24 prior 1-minute packs, about 350 MB of
   Release downloads per session.
2. The frame store and keep-sets (`build_frames.py`, `drive.py --keep-only`).
3. SIP NBBO at the decision seconds (Alpaca GET).
4. A code checkout at the code commit.

The scripts also hardcode another session's scratch paths (`fs_lib.py`, `build_root.py`, `make_tasks.py`). Explorer-A's
scratch peaked at about 5.9 GB. This box had 5.8 GB free on 2026-12-24, so a run risked filling the disk and was not
started. What it takes to make it nightly:
- port the scripts to read `capsule-<D>.tar.xz` and take paths from the environment, not hardcoded scratch paths;
- cache the priors per session;
- cap the population at the generator setups seated on D plus any research-pool candidates.

That is a housekeeping build, and it would be judged on its known-answer score: setup r 0.96 and sign 95% on the same
sessions, but no forward skill (r 0.14) and trade match 89.6% < 95%. Its output would stay weight 0 and FYI-only, like
this stage.

## Engines and sources
- "Live signals" = journal run 1 (Live). Capsule members are byte copies of what live committed.
- FASTSIG-KA = Session-replay class (simulated broker). None of its numbers appear on this page.

Rule changes inside the archive window: none after 2026-12-03 (HALT-SCALE-1202). ARENA-1201 applies from 2026-12-02.
