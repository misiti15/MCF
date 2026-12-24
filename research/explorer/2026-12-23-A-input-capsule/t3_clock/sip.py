"""SIP NBBO as of a second (GET only), same query as fastval ka_lib._get; shared cache scratchpad/sip/*.jsonl: [sym, epoch_ns, [bid,ask,qts,bps] | null].
A failed request raises and is never cached as 'no quote'. Educational only - not financial advice."""
import glob, json, os, threading, time
from concurrent.futures import ThreadPoolExecutor
import pandas as pd, requests
class Sip:
    def __init__(self, d, tag="t3"):
        self.d, self.c, self.L, self.loc = d, {}, threading.Lock(), threading.local(); self.new = self.n429 = 0
        self.fh = open(f"{d}/{tag}_{os.getpid()}.jsonl", "a"); self.load()
    def load(self):
        for f in glob.glob(f"{self.d}/*.jsonl"):
            for l in open(f):
                try: s, t, v = json.loads(l)
                except ValueError: continue
                self.c[(s, int(t))] = v
    def _get(self, sym, tv):
        S = getattr(self.loc, "s", None)
        if S is None:
            S = self.loc.s = requests.Session()
            S.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
        tu = pd.Timestamp(tv, tz="UTC"); z = lambda x: x.isoformat().replace("+00:00", "Z")
        for w in (5, 120, 900):
            for a in range(8):
                try: r = S.get(f"https://data.alpaca.markets/v2/stocks/{sym}/quotes", params={"start": z(tu - pd.Timedelta(seconds=w)), "end": z(tu), "feed": "sip", "limit": 20, "sort": "desc"}, timeout=30)
                except requests.RequestException: time.sleep(1 + a); continue
                if r.status_code == 429: self.n429 += 1; time.sleep(2 + 2 * a); continue
                if r.status_code >= 500: time.sleep(1 + a); continue
                break
            else: raise RuntimeError(f"no answer {sym} {tu}")
            if not r.ok: raise RuntimeError(f"HTTP {r.status_code} {sym}")
            for x in r.json().get("quotes") or []:
                if x["ap"] > 0 and x["bp"] > 0 and x["ap"] >= x["bp"]:
                    return [float(x["bp"]), float(x["ap"]), x["t"], (x["ap"] - x["bp"]) / ((x["ap"] + x["bp"]) / 2) * 1e4]
        return None
    def one(self, k):
        try: v = self._get(*k)
        except RuntimeError as e: print("FAIL", e, flush=True); return
        with self.L:
            self.c[k] = v; self.new += 1; self.fh.write(json.dumps([k[0], k[1], v]) + "\n")
            if self.new % 2000 == 0: self.fh.flush(); print(self.new, self.n429, time.strftime("%X"), flush=True)
    def fetch(self, keys, workers=24):
        todo = [k for k in dict.fromkeys(keys) if k not in self.c]; print("need", len(set(keys)), "to fetch", len(todo), flush=True)
        with ThreadPoolExecutor(workers) as ex: list(ex.map(self.one, todo))
        self.fh.flush(); print("done", self.new, "429s", self.n429, flush=True)
