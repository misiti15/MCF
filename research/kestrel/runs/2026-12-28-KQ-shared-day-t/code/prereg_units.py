"""KQ-02 pre-registration: freeze the list of units (cuts) by the eligibility rule. COUNTS ONLY - no R is read.
Usage: python code/prereg_units.py data/lots.csv.gz data/prereg_units.csv
Educational only - not financial advice."""
import sys
import pandas as pd

MIN_LOTS, MIN_DAYS = 30, 15
src, out = sys.argv[1], sys.argv[2]
L = pd.read_csv(src, usecols=["date", "graveyard", "setup", "family_group", "origin", "side", "dup"])
L = L[L.dup == 0]
WIN = {"ALL": ("2026-10-06", "2026-12-24"), "PRE": ("2026-10-06", "2026-12-01"), "POST": ("2026-12-02", "2026-12-24")}
rows = []
for pop, g in (("arena", 0), ("graveyard", 1)):
    for w, (a, b) in WIN.items():
        Y = L[(L.graveyard == g) & (L.date >= a) & (L.date <= b)]
        cuts = [("BOOK", Y.assign(k="book").groupby("k")), ("SIDE", Y.groupby("side")),
                ("ORIGIN_SIDE", Y.groupby(["origin", "side"])), ("FG", Y.groupby("family_group")),
                ("FG_SIDE", Y.groupby(["family_group", "side"])), ("SETUP", Y.groupby("setup"))]
        for cls, gb in cuts:
            for key, x in gb:
                key = "|".join(key) if isinstance(key, tuple) else str(key)
                n, d, s = len(x), x.date.nunique(), x.setup.nunique()
                rows.append(dict(population=pop, window=w, unit_class=cls, unit=key, n_lots=n, active_sessions=d,
                                 n_setups=s, window_sessions=Y.date.nunique(),
                                 eligible=int(n >= MIN_LOTS and d >= MIN_DAYS)))
U = pd.DataFrame(rows).sort_values(["population", "window", "unit_class", "unit"])
U.to_csv(out, index=False)
E = U[U.eligible == 1]
print(E.groupby(["population", "window", "unit_class"]).size().unstack(fill_value=0).to_string())
print("eligible units", len(E), "of", len(U))
