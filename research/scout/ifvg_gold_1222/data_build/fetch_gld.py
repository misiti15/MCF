import os,sys,json,urllib.request,urllib.parse,time
out=sys.argv[1]; H={'APCA-API-KEY-ID':os.environ['ALPACA_API_KEY'],'APCA-API-SECRET-KEY':os.environ['ALPACA_SECRET_KEY']}
feed=os.environ.get('ALPACA_DATA_FEED','iex')
bars=[];tok=None
while True:
  q={'timeframe':'1Min','start':'2020-01-01T00:00:00Z','end':'2026-12-22T23:00:00Z','limit':'10000','feed':feed}
  if tok:q['page_token']=tok
  r=urllib.request.Request('https://data.alpaca.markets/v2/stocks/GLD/bars?'+urllib.parse.urlencode(q),headers=H)
  j=json.load(urllib.request.urlopen(r,timeout=120))
  bars+= [(b['t'],b['c']) for b in j['bars']]; tok=j.get('next_page_token')
  if not tok:break
json.dump(bars,open(out,'w'));print(len(bars),bars[0],bars[-1])
