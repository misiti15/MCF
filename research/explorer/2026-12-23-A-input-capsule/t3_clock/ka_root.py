import re
def root(name):
    """Family = fastval root(): strips -FD / -WB<n> / -RQ*."""
    s = str(name)
    while True:
        t = re.sub(r"-(FD|WB\d+|RQ[A-Za-z0-9]*(-\d+)?)$", "", s)
        if t == s:
            return s
        s = t
