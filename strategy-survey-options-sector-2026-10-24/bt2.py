import json,glob,datetime as dt,statistics as S
exec(open('../bt.py').read().split('for p in')[0])
# Variant: reclaim entry. Range from prior N days. Need day i low<=lo+0.15W and close>lo+0.15W... plus price above 50d SMA slope flat/up.
def bt2(D,N,minw,maxw,zone=.25,tp=.7,cost=.019,pos=450,f50=True,v=False):
    eq=pk=mdd=0;tr=[];i=max(N,60)
    while i<len(D)-1:
        w=D[i-N:i];lo=min(r[1] for r in w);hi=max(r[2] for r in w);W=hi/lo-1;Z=lo+zone*(hi-lo)
        atr=S.mean([D[j][2]-D[j][1] for j in range(i-14,i)])
        s50=S.mean(r[4] for r in D[i-50:i]);s50b=S.mean(r[4] for r in D[i-60:i-10])
        ok=minw<=W<=maxw and (not f50 or s50>=s50b*0.98)
        if ok and D[i][1]<=Z and D[i][4]>D[i][1]+0.5*(D[i][2]-D[i][1]) and D[i][4]<Z+0.1*(hi-lo) and D[i][1]>lo-0.5*atr:
            e=D[i][4];SL=min(D[i][1],lo)-0.5*atr;TP=lo+tp*(hi-lo);j=i;res=None
            while res is None and j<len(D)-1:
                j+=1
                if D[j][1]<=SL: res=min(SL,D[j][3])
                elif D[j][2]>=TP: res=max(TP,D[j][3])
            if res is None: res=D[j][4]
            pnl=pos*(res/e-1)-pos*cost;eq+=pnl;pk=max(pk,eq);mdd=max(mdd,pk-eq)
            tr.append((str(dt.date.fromtimestamp(D[i][0])),round(e),round(res),round(pnl,1),j-i));i=j+1
        else:i+=1
    if v:
        for t in tr:print('   ',t)
    return len(tr),sum(t[3]>0 for t in tr),round(eq,1),round(mdd,1)
for p in ['BTC-USD','ETH-USD']:
    D=load(p,'d')
    for N in (20,30,45):
        for f in (True,False): print(p,N,'f50',f,bt2(D,N,.08,.30,f50=f))
    print(p,'detail N30 f50');bt2(D,30,.08,.30,v=True)
