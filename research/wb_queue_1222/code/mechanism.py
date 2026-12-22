"""WB-QUEUE-1222 mechanism table, written 2026-12-22 BEFORE any replay / 2-year scoring of this round: the market
reason each exit / frequency part of the fixed WB-TOP30-1204 menu (parts.py, unchanged) is meant to exploit. Every
shortlisted parent is PROVEN (live avg R > 0 and > 0 w/o best day), so C3-WB rule 1 allows only these E parts.
A pick is pre-registered with the mechanism below; no mechanism, no copy. Educational only - not financial advice."""
GEOM_TXT = {"t1s1": (1.0, 1.0), "t05s1": (0.5, 1.0), "t1s05": (1.0, 0.5), "t05s05": (0.5, 0.5), "hold": (None, 1.0),
            "holdtr": (None, 1.0)}


def geom_mech(old, new):
    (ot, os_), (nt, ns) = GEOM_TXT[old], GEOM_TXT[new]
    why = []
    big = 9.0
    otv, ntv = (ot or big), (nt or big)
    if ntv > otv:
        why.append("moves that work keep running (continuation after the trigger), so a farther / no target keeps the tail")
    elif ntv < otv:
        why.append("the move after the trigger is short-lived (reversion fades), so a nearer target banks it before it gives back")
    if ns < os_:
        why.append("good entries go the right way at once; lots that move 0.5R against rarely recover, so a tighter stop cuts them")
    elif ns > os_:
        why.append("noise around the entry stops out lots that later work, so a wider stop keeps them")
    if new == "holdtr" and old != "holdtr":
        why.append("a 1R trail once +1R protects open gains on days the move reverses late")
    if old == "holdtr" and new == "hold":
        why.append("the 1R trail exits on ordinary pullbacks of trending lots; no trail lets them run to the close")
    return "; ".join(why) or "exit geometry fit"


MECH = {
    "E-r-wide": "the entry bar's noise is larger than 0.25 x daily ATR, so a 25% wider R unit avoids noise stop-outs (target scales too)",
    "E-r-tight": "winners show small adverse excursion and react quickly, so a 20% tighter R unit raises R per lot without more stop-outs",
    "E-trail-tight": "open gains past +1R are given back on late reversals; a closer 0.75R trail keeps more of them",
    "E-trail": "structural target lots that reach +1R often give it back; a 1R trail once +1R locks part of the move",
    "E-ts60": "the edge decays after the first hour (signal information is used up); stale lots drift to costs",
    "E-ts30np": "lots that have not reached +0.5R in 30 minutes are dead money (the trigger failed); freeing them early cuts the slow losers",
    "E-ts-long": "the move needs more time than the current time stop gives; a longer horizon lets it finish",
    "E-ts-short": "the edge is front-loaded; a shorter time stop exits before the drift back",
    "E-refire-on": "the first trigger on a name is often early; a second qualifying bar 30+ min later is a fresh, still-positive signal (parent avg R > 0)",
    "E-refire-off": "repeat signals on the same name-day are correlated and weaker than the first; one lot per name-day keeps the cleaner trigger",
    "E-spyx": "the setup's lots are tape-driven; when SPY moves 0.3% against the lot the stock-specific edge is overwhelmed, so exit early",
}


def mechanism(pid, txt=""):
    if pid.startswith("E-geom-"):
        import re
        m = re.search(r"exit geometry (\w+) -> (\w+)", txt)
        return geom_mech(m.group(1), m.group(2)) if m else "exit geometry fit"
    return MECH.get(pid, "")
