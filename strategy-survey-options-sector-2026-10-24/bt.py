import json,glob,datetime as dt,statistics as S,sys
def load(p,k):
    d={}
    for f in glob.glob(f'{p}_{k}*.json'):
        for r in json.load(open(f)): d[r[0]]=r
    return [d[t] for t in sorted(d)]
def bt(D,N,minw,maxw,ent=.25,tp=.75,sbuf=.5,cost=.019,pos=450,trendf=True,verbose=False):
    eq=0;pk=0;mdd=0;tr=[];i=N+14
    while i<len(D)-1:
        w=D[i-N:i];lo=min(r[1] for r in w);hi=max(r[2] for r in w);W=hi/lo-1
        atr=S.mean([D[j][2]-D[j][1] for j in range(i-14,i)])
        sma=S.mean(r[4] for r in D[i-20:i]);sma0=S.mean(r[4] for r in D[i-30:i-10])
        ok=minw<=W<=maxw and (not trendf or abs(sma/sma0-1)<W/4)
        if not ok: i+=1;continue
        E=lo+ent*(hi-lo);SL=lo-sbuf*atr;TP=lo+tp*(hi-lo)
        if D[i][1]<=E and D[i][3]>SL:
            e=min(E,D[i][3]);j=i;res=None
            if D[i][1]<=SL: res=SL
            while res is None and j<len(D)-1:
                j+=1
                if D[j][1]<=SL: res=min(SL,D[j][3])
                elif D[j][2]>=TP: res=max(TP,D[j][3])
            if res is None: res=D[j][4]
            pnl=pos*(res/e-1)-pos*cost;eq+=pnl;pk=max(pk,eq);mdd=max(mdd,pk-eq)
            tr.append((dt.date.fromtimestamp(D[i][0]),round(e),round(res),round(pnl,1),j-i))
            i=j+1
        else: i+=1
    n=len(tr);wn=sum(t[3]>0 for t in tr)
    if verbose:
        for t in tr: print('   ',t)
    return n,wn,round(eq,1),round(mdd,1)
for p in ['BTC-USD','ETH-USD']:
    D=load(p,'d');H=load(p,'6h')
    print(p,'daily',len(D),dt.date.fromtimestamp(D[0][0]),'6h',len(H),dt.date.fromtimestamp(H[0][0]))
    for N in (20,30,45,60):
      for mw in (.08,.12):
        print(' daily N',N,'minw',mw,bt(D,N,mw,.30), 'notrendf',bt(D,N,mw,.30,trendf=False))
    for N in (120,180,240):
        print(' 6h N',N,bt(H,N,.08,.30))
    print(' detail daily N30 minw.08:');bt(D,30,.08,.30,verbose=True)
