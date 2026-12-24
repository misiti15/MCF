# pseudo-code walk: minutes left to send a successor, for every possible clock start minute
ends=[90,420,750,930,1200]; bad=[];n=0
for s in range(1440):
    e=min(min(x+1440*k for x in ends for k in(0,1) if x+1440*k-s>=60), s+335)
    n+=1
    if e-s-60<=10: bad.append(s)
print(len(bad),n,len(bad)/n, bad[:12])
