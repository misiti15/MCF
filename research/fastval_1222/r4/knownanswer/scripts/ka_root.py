import re
def root(name):
    s = str(name)
    while True:
        t = re.sub(r"-(FD|WB\d+|RQ[A-Za-z0-9]*(-\d+)?)$", "", s)
        if t == s:
            return s
        s = t
