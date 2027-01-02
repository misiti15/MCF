"""WK-09 item 3: the class of a setup = family x side x gate x window. Mechanical, frozen 2027-01-02; used for the
board now and, unchanged, for the one forward score.
  family  'GEN' for GEN-* ; else the setup prefix (mcf.research.shadow_calib.family_of: text before the first '-',
          a trailing _a/_b dropped).
  side    long / short = the side of the setup's lots (majority; forward: majority of its forward lots).
  gate    'mkt' if the setup's config block has a non-empty `context` (market context: spy_fo, qqq_fo, breadth, ...),
          else 'none'. Setup absent from every config file: 'mkt' if its name has a market token
          (spyup / spydn / qqqup / qqqdn / SPYup / SPYdn / BRop / BRvw / iwm), else 'none'.
  window  from the config `window` [a, b] (HHMM): AM if b <= 1200; PM if a >= 1300; MID if a >= 1030 and b <= 1400;
          else FULL. No `window` in the config: FULL.
Config = every config/*.yaml `strategies` block of the code branch (union; account files override default).
Educational only - not financial advice."""
import glob, re
import yaml

TOK = re.compile(r"spyup|spydn|qqqup|qqqdn|BRop|BRvw|iwm", re.I)


def load_cfg(cfgdir):
    S = {}
    for f in sorted(glob.glob(f"{cfgdir}/*.yaml"), key=lambda p: (not p.endswith("default.yaml"), p)):
        for k, v in ((yaml.safe_load(open(f)) or {}).get("strategies") or {}).items():
            if isinstance(v, dict):
                S.setdefault(k, {}).update(v)
    return S


def family(s):
    s = str(s)
    if s.startswith("GEN-"):
        return "GEN"
    return s.split("-", 1)[0] if "-" in s else re.sub(r"_[a-z]$", "", s)


def gate(s, cfg):
    if s in cfg:
        return "mkt" if cfg[s].get("context") else "none"
    return "mkt" if TOK.search(s) else "none"


def window(s, cfg):
    w = (cfg.get(s) or {}).get("window")
    if not (isinstance(w, (list, tuple)) and len(w) == 2):
        return "FULL"
    a, b = int(w[0]), int(w[1])
    return "AM" if b <= 1200 else "PM" if a >= 1300 else "MID" if a >= 1030 and b <= 1400 else "FULL"


def klass(s, side, cfg):
    return f"{family(s)}|{'long' if side > 0 else 'short'}|{gate(s, cfg)}|{window(s, cfg)}"
