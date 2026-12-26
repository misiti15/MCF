import numba_fast  # noqa: F401  a package that does not exist

SIDE = "long"
GEOM = "t05s1"


def mask(df):
    return df["close"].to_numpy() < 0
