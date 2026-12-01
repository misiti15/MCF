"""Fetch daily SIP bars (adjustment=all) for the EDGE_12DAY universe, two segments around the locked block.
Educational only - not financial advice. Market-data GET only (optdata.underlying_daily). Output kept in scratch."""
import sys
import pandas as pd
sys.path.insert(0, "research/options_1201/data")
import optdata as od  # noqa: E402

ETFS = "SPY QQQ IWM DIA XLK XLF XLE XLV XLY XLP XLI XLU XLB XLC SMH".split()
STOCKS = ("AAPL MSFT NVDA AMZN GOOGL META TSLA AVGO JPM V MA UNH LLY JNJ XOM CVX WMT COST HD PG KO PEP MRK ABBV BAC GS "
          "MS WFC C ORCL CRM ADBE AMD INTC QCOM TXN CSCO IBM NFLX DIS MCD NKE SBUX CAT DE BA GE HON LMT UNP UPS TMO ABT "
          "PFE AMGN MU AMAT LRCX KLAC BKNG LOW T VZ CMCSA PM").split()
SEGS = {"A": ("2015-06-01", "2024-10-31"), "B": ("2025-03-01", "2026-11-27")}

if __name__ == "__main__":
    out = sys.argv[1]
    syms = ETFS + STOCKS + ["VIXY"]
    parts = []
    for seg, (s, e) in SEGS.items():
        for i in range(0, len(syms), 40):
            df = od.underlying_daily(syms[i:i + 40], s, e, adjustment="all")
            df["seg"] = seg
            parts.append(df)
    df = pd.concat(parts, ignore_index=True)
    lk = (df.date >= "2024-11-01") & (df.date <= "2025-02-28")
    assert not lk.any()
    df.to_parquet(out)
    print(df.groupby("seg").symbol.nunique(), len(df), df.date.min(), df.date.max())
