Educational only — not financial advice

# KH-20 Survivorship bend — PROPOSALS

Proposals only. **Nothing here is applied**: no config, setup, exit, rule, workflow, backlog or ledger change was
made by this run. BAR STUDY on Live session bars and 2-year history bars (never mixed); no R. Verdict of the run:
FAIL (could not be measured; 4 dead names / 55 name-sessions at 0-3 months). Evidence for every line: `NOTES.md`.

## P1. Rewrite one KNOWLEDGE line (correction)

The line of 2026-12-30 "Survivorship can understate a Move Hunt rate ..." is wrong in its reading. This run added
a dated correction line beneath it (2027-01-01) and left the old line untouched. Proposed replacement text for the
old line, when KNOWLEDGE is next edited by its owner:

> Names later gone from the packs repeat at 9.64% vs a 5.75% base (ratio 1.68; 1,431 rows, 110-111 names), but this
> is NOT survivorship: 97 of them are still listed and had fallen under the $5 floor (11.31% / 6.09%, ratio 1.86);
> the 10 truly dead ones repeat at their base rate (5.11% / 5.03%, ratio 1.02). The Live-vs-2-year ratio gap (1.80
> vs 1.54) is not explained by survivorship (KH-20).

Source: `SKEPTIC_MEANING.md` F3-F4, `SKEPTIC_UNIVERSE.md` finding 7, `ANALYST_C.md` D5.

## P2. Add a size and a floor caveat to the bar-pack line of 2026-12-27

Keep "treat that tier as survivor-biased". Add: above $75-95M a day and at 0-3 months the dead share is 0.09% of
name-sessions and every who-moves rate bends by under 1% of itself (arithmetic: per-name rates read high, lifts
read low, ratios unchanged); the hole before 2026-10-06 is projected at 0.2%-5.6% of liquid names, not measured;
below a $5M floor dead names look 3 times as likely to be movers (POST-HOC, 14 names). This run added those facts
as new dated lines; the old line was not edited.

## P3. Forward check with a test that can fail (registry KH-40)

PREREG section 10's forward check stands unchanged (first 40 good Live sessions from 2027-01-04, list snapshot at
least 60 days after the 40th). Proposed additions, to be pre-registered separately before any of those sessions
is scored:
- a $5M-floor row (dead names' mover rate against kept names matched on session, dollar volume and ATR);
- the spread gate applied to every dead row and its control (paced quote sample, market closed);
- the null = dropping random kept names on the same sessions (placebo), sign-flip p and the entity-level t
  instead of day t, and the result stated as "bias per 1% of name-sessions dropped";
- a go / no-go count fixed first: do not score until at least 8 dead entities / 100 name-sessions exist.

## P4. One-company-one-row entity map for the bar packs (data tool, registry KH-41)

Build once, from Alpaca corporate actions plus an exact-history match: renames (34 off-list pack symbols point to a
carried symbol; the builder's price match found 13 and missed INDV -> SUPN and PSKY -> SKYD), duplicated histories (PSKY / SKYD 179 sessions, ECHO / SATS
200 sessions; 758 rows) and re-used tickers. A literal "closes within 0.5% on 5 dates" rule must not be used: it
matched KVUE, ROKU, VAL, VRNS and INDV to unrelated funds. No pack is rewritten; the tool is a lookup file plus a
re-statement of the standing 2-year who-moves rates on de-duplicated rows.

## P5. Note for the Explorer queue row B29 (theirs; not edited here)

When dead tickers are put back for the setup re-scores: (a) use corporate-action renames and drop re-used tickers
first, or the same company is counted twice; (b) the Alpaca bulk asset list is not a clean death clock (names dead
5 days are off it, one dead 16 months is still on it), so take "dead" from single-symbol lookups or corporate
actions; (c) expect the effect to sit below $75-95M a day and mostly in names that fail the spread gate, so report
gate-passing rows separately.

## P6. Two habits for later measurement runs (Kestrel method note)

- **Power first.** The builder knew before scoring that the dropped set was 5 / 56 against a FAIL line of 8 / 100.
  When a verdict input is already under its FAIL line after the build, stop and report (or pre-register a wider
  population) instead of scoring 12 configurations that cannot change the verdict.
- **A "no difference" class needs a test that could fail.** A band test on a paired difference of two universes
  that share 99.9% of rows passes by construction. State the largest effect the sample could show, and use the
  delete-random-names placebo as the null.

## Not proposed

No setup, gate, filter, sizing or universe change. Nothing for the backlog: this run found no trade idea. The wide-
universe result (P3) is a measurement lead about bar studies, not a reason to trade or avoid any name.
