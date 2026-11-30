"""HIS IDEA: start the stop wide so the trade can breathe, then walk it in over time.
"minimise risk but not minimise chance of profit."

EVERY config is run against SHUFFLED bars as well. Shuffled = same bar shapes, same
volatility, order destroyed, so no trend exists and the only honest answer is "lose the
spread". If shuffled is positive, the number is an artifact and gets thrown away."""
import sys; sys.path.insert(0,"engine")
import numpy as np, pandas as pd, pine
real=pd.read_parquet("data/xauusd_m1.parquet"); real=real[real.dt>="2024-01-01"].reset_index(drop=True)
o,h,l,c=(real[x].values.astype(float) for x in ("open","high","low","close"))
dh,dl,dc=h-o,l-o,c-o; gap=np.concatenate([[0.0],o[1:]-c[:-1]])
GBP=0.767; DAYS=len(o)/1440.0; BARRANGE=(h-l).mean()

def build(shuffle,seed=0):
    rng=np.random.default_rng(seed); idx=np.arange(len(o))
    if shuffle: rng.shuffle(idx)
    g,H_,L_,C_=gap[idx],dh[idx],dl[idx],dc[idx]
    O=np.empty(len(idx));cl=np.empty(len(idx));px=3000.0
    for k in range(len(idx)):
        px+=g[k];O[k]=px;cl[k]=px+C_[k];px=cl[k]
    return O,O+H_,O+L_,cl

def sim(O,H,L,CL,s0=2.5,s1=2.5,decay=0,tdist=0.5,tarm=0.6,beAtr=0.05,
        smin=1.0,smax=8.0,slip=0.10,sp0=0.320,ret=False):
    """s0 -> s1 over `decay` bars. decay=0 means a fixed stop at s0."""
    st,dr,_,_=pine.pine_supertrend(H,L,CL,1.2,7); atr=pine.pine_atr(H,L,CL,7)
    N=len(O); pos=0;entry=0.;stop=0.;peak=0.;ext=0.;pat=1.;held=0
    pnl=[];mind=[]
    for i in range(30,N-1):
        a=atr[i] if atr[i]==atr[i] else 1.0
        if pos!=0:
            adj=0. if pos>0 else sp0; hi,lo=H[i]+adj,L[i]+adj
            if (lo<=stop) if pos>0 else (hi>=stop):
                pnl.append((stop-pos*slip-entry)*pos); pos=0
            else:
                held+=1
                # 1. time decay of the protective stop -- only ever tightens
                if decay>0 and s1<s0:
                    f=min(1.0, held/float(decay))
                    want=entry-pos*min(max((s0+(s1-s0)*f)*pat,smin),smax)
                    stop=max(stop,want) if pos>0 else min(stop,want)
                # 2. break-even and trail
                fav=(hi-entry) if pos>0 else (entry-lo)
                if fav>peak: peak=fav; ext=hi if pos>0 else lo
                nl=None
                if beAtr>0 and peak>=beAtr*pat and peak>0: nl=entry
                if tdist>0 and peak>=tarm*pat:
                    lv=ext-pos*tdist*pat
                    nl=lv if nl is None else (max(nl,lv) if pos>0 else min(nl,lv))
                if nl is not None: stop=max(stop,nl) if pos>0 else min(stop,nl)
                mind.append(abs(stop-(CL[i])))
        if dr[i]!=dr[i-1]:
            if pos!=0:
                adj=0. if pos>0 else sp0
                pnl.append((O[i+1]+adj-entry)*pos); pos=0
            pos=1 if dr[i]==-1 else -1; pat=a; held=0
            entry=O[i+1]+sp0 if pos>0 else O[i+1]
            stop=entry-pos*min(max(s0*pat,smin),smax); peak=0.; ext=entry
    p=np.array(pnl)
    return (p,np.median(mind) if mind else 0.0) if ret else p
