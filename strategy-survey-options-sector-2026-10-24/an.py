import json,glob,datetime as dt,statistics as S
def load(p,k):
    d={}
    for f in glob.glob(f'{p}_{k}*.json'):
        for r in json.load(open(f)): d[r[0]]=r
    return [d[t] for t in sorted(d)]  # t,low,high,open,close,vol
for p in ['BTC-USD','ETH-USD']:
    D=load(p,'d'); D=[r for r in D if r[0]>=D[-1][0]-185*86400]
    print(p,len(D),dt.date.fromtimestamp(D[0][0]),'->',dt.date.fromtimestamp(D[-1][0]))
    # monthly hi/lo
    m={}
    for r in D:
        k=dt.datetime.utcfromtimestamp(r[0]).strftime('%Y-%m'); a=m.setdefault(k,[1e9,0,None,None]); a[0]=min(a[0],r[1]);a[1]=max(a[1],r[2]); a[2]=a[2] or r[3]; a[3]=r[4]
    for k,v in m.items(): print(' ',k,'lo %.0f hi %.0f open %.0f close %.0f'%tuple(v))
    for n in (30,60,90,120):
        w=D[-n:]; lo=min(r[1] for r in w); hi=max(r[2] for r in w)
        cl=[r[4] for r in w]; print(f'  {n}d lo {lo:.1f} hi {hi:.1f} width {100*(hi/lo-1):.1f}% closes lo {min(cl):.1f} hi {max(cl):.1f}')
    tr=[max(D[i][2],D[i-1][4])-min(D[i][1],D[i-1][4]) for i in range(1,len(D))]
    print('  ATR14 %.1f (%.2f%%)'%(S.mean(tr[-14:]),100*S.mean(tr[-14:])/D[-1][4]))
    rng=[100*(r[2]/r[1]-1) for r in D[-90:]]; print('  90d daily hi-lo %% median %.2f; >3%%:%d >5%%:%d >8%%:%d of 90'%(S.median(rng),sum(x>3 for x in rng),sum(x>5 for x in rng),sum(x>8 for x in rng)))
    print('  last 20 closes',[round(r[4]) for r in D[-20:]])
