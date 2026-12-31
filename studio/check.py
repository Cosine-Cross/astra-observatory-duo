import numpy as np
from duo import *
from itertools import chain
def inspect(bars,display=True):
 strikes={};hands={}
 for part in ['L','R','V']:
  ev=[((b.no-1)*24+e.u,e) for b in bars for e in getattr(b,part) if not e.rest]
  keys=set(n for _,e in ev for n in e.n);hands[part]=keys
  dist=[];u=0;t=0;jumps=[]
  for i,(pos,e) in enumerate(ev):
   assert len(e.n)<=(1 if part!='R' else 2) and tuple(sorted(e.n))==e.n
   if part!='V':strikes[pos]=strikes.get(pos,0)+len(e.n)
   if '(' in e.code:u+=1
   if ')' in e.code:u-=1
   assert u in (0,1),(part,pos//24+1,e)
   if '~' in e.code:assert ev[i+1][0]==pos+e.d and ev[i+1][1].n==e.n,(part,pos//24+1,e)
   if i>0:
    prev,old=ev[i-1];delta=pos-prev
    jump=abs(np.mean(e.n)-np.mean(old.n))
    if (delta<=4 and jump>9) or (delta<=6 and jump>12):
     jumps.append((pos//24+1,'+'.join(old.names)+'-'+'+'.join(e.names),delta))
  assert u==0
  onset_d=np.diff([p for p,e in ev]);print(part,len(ev),min(keys),max(keys),'keys',len(keys),'max notes',max(len(e.n) for p,e in ev),'max span',max(max(e.n)-min(e.n) for p,e in ev),'max speed',round(6*3.25/min(onset_d),2),'jumps',jumps)
 print('piano',len(hands['R']|hands['L']),' '.join(nm(i) for i in sorted(hands['R']|hands['L'])),Counter(strikes.values()))
 for b in bars:
  for arm in 'LRV':
   assert sum(e.d for e in getattr(b,arm))==24
  for l in b.L:
   for r in b.R:
    if not l.rest and not r.rest and l.u<r.end and r.u<l.end:
     assert min(r.n)-max(l.n)>=2,(b.no,l,r)
if __name__=='__main__':
 import duo
 if hasattr(duo,'compose'):duo.compose()
 else:opening();bells();rhythm();rise()
 inspect(B)
