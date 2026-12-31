import numpy as np, scipy.signal as ss, scipy.ndimage as ndi, soundfile as sf,soxr,os
from pathlib import Path
from math import *
from functools import lru_cache
from score import sec,TICK,DUR,number,Note,nm
from samplerinfo import pitch_name
SR=48000
P_DIR=next(Path('samples').glob('Sal*/samples'))
V_DIR=Path('samples/Strings/Solo Violin')
TUNE=[10,13,11,-3,-9,-9,-11,-7,-4,0,-6,-3,-3,-6,-3,0,-4,-8,-8,-5,-7,-8,-12,-13,-12,-17,-17,-27,-38,-38]
db=lambda f:10**(f/20)
rng=np.random.default_rng(762110)
def norm(x):return (np.mean(x**2)+1e-14)**.5
def pan(x,pos,width):
 m=x.mean(1);s=(x[:,0]-x[:,1])*.5*width
 return np.array([(m+s)*sqrt(1-pos),(m-s)*sqrt(1+pos)],dtype='f').T
def place(bus,start,y):
 i=round(start*SR);a=max(-i,0);b=min(len(y),len(bus)-i)
 if b>a:bus[i+a:i+b]+=y[a:b]
def fade(x,start=0,end=0):
 if start>0:
  k=min(len(x),round(start*SR));x[:k]*=np.sin(np.linspace(0,np.pi/2,k))[:,None]**2
 if end>0:
  k=min(len(x),round(end*SR));x[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None]**2
 return x
@lru_cache(maxsize=360)
def p_wave(n,layer,extended):
 m=int(3*round(n/3));src=P_DIR/(pitch_name(m)+'v%d.flac'%layer)
 a,s=sf.read(src,dtype='float32',frames=round((14 if extended else 3.2)*48000))
 cents=TUNE[(m-21)//3]+np.interp(m,[21,45,65,76,87,104],[-8,-2,0,1.5,5,17])
 r=2**((m-n-cents/100)/12)
 x=soxr.resample(a,s,round(SR*r),'HQ')
 # compensate key-to-key differences while preserving the velocity sample
 e=np.std(x[:round(.19*SR)])
 target=db(np.interp(n,[21,37,52,64,72,82,94,108],[-16,-17,-17.8,-18.5,-19,-21,-24,-29])+(layer-10)*1.08)
 x*=np.clip((target/e)**.68,.45,2.7)
 q=np.max(np.abs(x[:round(SR*.12)]),axis=1)
 lag=np.argmax(q>max(q)*.1)/SR
 return pan(x, -.079+.0024*(n-60),.87),min(.034,lag)
@lru_cache(maxsize=90)
def p_rel(n):
 a=P_DIR/('rel%d.flac'%(n-20))
 if not a.exists():return None
 x,s=sf.read(a,dtype='float32',frames=int(SR*.28))
 return fade(x.copy(),.001,.08)
def piano(notes,bus,seed=1985):
 rng=np.random.default_rng(seed)
 # damp previous instance of the same string on a repeated key
 prev={};dur={}
 for a in sorted(notes,key=lambda a:-a.t):
  dur[id(a)]=min(a.d*TICK,prev.get(a.n,1e3)-sec(a.t)+.01);prev[a.n]=sec(a.t)
 for a in notes:
  v=np.clip(a.v+rng.normal(0,1.55),22,123)
  layer=int(np.clip(np.searchsorted([26,34,36,43,46,50,56,64,72,80,88,96,104,112,120,127],v+rng.uniform(-1.8,1.8))+1,1,16))
  key=a.n
  at=sec(a.t)+a.timing+rng.normal(0,.0025 if a.part!='L' else .0021)
  hold=max(.025,dur[id(a)])
  long=hold>2.15 or a.art=='ring'
  sample,lag=p_wave(key,layer,long)
  stacc=(a.art in ['dry','secco'])
  accent=(a.art=='marc')
  rel=np.interp(key,[21,44,58,72,81,90,100],[.115,.098,.078,.084,.129,.29,.55])
  rel*=(.43 if stacc else .78 if accent else 1.02)
  if long:rel*=2.45 if a.art=='ring' else 1.6
  # dampers close as a two-stage exponential, let sympathetic high partials linger
  count=min(int((hold+.025+rel*6.5)*SR),len(sample));tail=min(count,round((hold+lag)*SR))
  gain=db(.057*(v-80)+.023*((v-5)-layer*8))*a.balance*.583
  y=sample[:count]*np.float32(gain)
  if tail<count:
   t=np.arange(count-tail,dtype='f')/SR
   y[tail:]*=(.83*np.exp(-t/rel)+.17*np.exp(-t/(rel*1.83)))[:,None]
  fade(y,.0009,.04)
  place(bus,at-lag,y)
  if v>54 and key<85 and hold>.083:
   extra=p_rel(key)
   if extra is not None:
    place(bus,at+hold-.01,extra*np.float32(.018*a.balance*(v/88)**.72))
def vpath(kind,root,v,roundrobin=1):
 note=pitch_name(root if kind!='spic' else root-12)
 if kind=='arco':return V_DIR/'Arco Vib'/f'LLVln_ArcoVib_{note}_{v}.wav'
 if kind=='spic':return V_DIR/'spic'/f'LLVln_spic_{note}_v{2 if v=="f" else 1}_rr{roundrobin}.wav'
 if kind=='pizz':return V_DIR/'Pizz'/f'LLVln_Pizz_{note}_{v}_RR{roundrobin}.wav'
@lru_cache(maxsize=150)
def loadV(ff):
 a,sr=sf.read(ff,frames=round(44100*4.65),dtype='float32')
 u=np.load(Path('tools/intonation')/(ff.stem+'.npz'))
 return a,sr,dict(u)
def vroot(x,art):
 keys=([55,57,60,64,67,69,72,76,79,81,88,93] if art=='pizz' else [55,57,60,64,67,69,72,76,79,81,84,88,91,93,96])
 return min(keys,key=lambda n:abs(x-n)+.02*abs(n-72))
def vshort(a,rr,kind,t,dur,bus,v,bal,rng):
 root=vroot(a.n,kind);vset='p' if v<68 else 'f'
 ff=vpath(kind,root,vset,rr)
 x,s,u=loadV(ff)
 cents=np.median(u['peak'][u['level']>u['level'].max()*.68])
 speed=2**((a.n-root+(rng.normal(1.7,2.3)-cents*.93)/100)/12)
 y=soxr.resample(x,s,round(SR/speed),'HQ')
 lag=float(u['lag'])/speed/s
 z=pan(y,.117,.58)
 k=kind=='spic'
 start=t-min(lag,.045)
 hold=min((.105 if k else .58),max(.043,dur*(.71 if k else 1)))+lag
 rel=.041 if k else .115
 length=min(round((hold+4.8*rel)*SR),len(y))
 z=z[:length]
 e=norm(z[:round(.098*SR)])
 if e<.0001:return
 shape=np.exp(-np.maximum(np.arange(length)/SR-hold,0)/rel)
 z*=shape[:,None]
 fade(z,.0018,.017)
 vol=db(.159*(v-80)+np.interp(a.n,[55,69,78,90],[1.7,0,-1,-3.2]))*(.077 if k else .066)
 place(bus,start,z*np.float32(vol*bal/e))
def violin(notes,bus,seed=6969):
 rng=np.random.default_rng(seed)
 vv=sorted(notes,key=lambda a:a.t);state={}
 times=[sec(a.t)+a.timing+rng.normal(0,.0021)+.0019 for a in vv]
 for i,a in enumerate(vv):
  at=times[i];key=a.n
  before=vv[i-1] if i else None;after=vv[i+1] if i+1<len(vv) else None
  ahead=times[i+1]-at if after else 10.
  dur=max(.024,min(ahead,a.d*TICK))
  v=a.v+rng.normal(0,1.3)
  bal=a.balance
  if a.art in ['pizz','spic']:
   rr=state[key]=3-state.get(key,2)
   vshort(a,rr,a.art,at,dur,bus,v,bal,rng);continue
  prevgap=at-(times[i-1]+before.d*TICK) if before else 1e4
  connect=before and prevgap<.031 and a.art not in ['bow','marc'] and before.n!=key and before.art not in ['pizz','spic','short']
  into=after and ahead-dur<.032 and after.art not in ['pizz','spic','bow','marc'] and after.n!=key
  same=before and key==before.n and prevgap<.04
  # a short portamento into a sustained tone, a more definite attack on a fresh bow
  root=vroot(key,'arco')
  dyn='p' if (v<67 or (a.art=='dolce' and v<80)) and key<94 else 'f'
  x,s,u=loadV(vpath('arco',root,dyn))
  rt=2**((key-root)/12)
  lead=min(.55*dur,.027 if connect else .045 if dur>.21 else .021)
  tail=(min(.032,dur*.24) if into else min(.108,dur*.33))
  if same or ahead<dur+.045:tail=min(tail,.036)
  if a.art=='short':dur*=.73;tail=min(.038,tail)
  length=round((dur+lead+tail)*SR)
  t=np.arange(length,dtype='f')/SR-lead
  a0=u['t'];e=u['level']
  if not connect and dur>.21 and dyn=='f' and not same:
   offset=max(.0002,min(.052,float(u['lag'])/s-.018))
  else:
   first=.29 if dyn=='f' else .9
   ok=np.flatnonzero((a0>first)&(a0<min(3.28,4.31-length/SR*rt))&(e>.50*np.quantile(e,.65)))
   offset=a0[rng.choice(ok)] if ok.size else max(.016,4.26-rt*length/SR)
  tu=offset+(t+lead)*rt
  # preserve the player's natural vibrato around a pitch center corrected for each sampled note
  local=u['peak'];slow=u['mean']
  cent=np.interp(tu,a0,-slow-(local-slow)*(.7 if dur<.185 else .32))
  cent+=rng.normal(1.0,2.0)+np.interp(key,[55,74,89],[0.,1.,4.])
  freq=rng.uniform(5.05,6.35)
  cent+=np.sin(2*pi*freq*t+rng.uniform(0,2*pi))*(5.+max(v-73,0)*.11)*np.clip((t-.07)/.16,0,1)
  frac=np.clip((t+lead)/max(.025,lead+.016),0,1)
  if connect:
   slide=-(key-before.n)*np.interp(abs(key-before.n),[1,3,7,12],[38,23,9,4])
   cent+=slide*(1-frac)**1.3
  elif not same:
   cent-=rng.uniform(8,24)*(1-frac)**1.2
  if into:cent+=np.clip((after.n-key)*5,-26,26)*np.clip((t-dur+.015)/(.015+tail),0,1)**1.8
  path=np.minimum(offset*s+np.cumsum(rt*s/SR*2**(cent/1200)),len(x)-3.1)
  u0=path.astype(np.int32);r=(path-u0).astype('f')[:,None]
  # cubic interpolation avoids the metallic edge of crude resampling
  p0=x[u0-1];p1=x[u0];p2=x[u0+1];p3=x[u0+2]
  z=p1+.5*r*((p2-p0)+r*((2*p0-5*p1+4*p2-p3)+r*(3*(p1-p2)+p3-p0)))
  env=np.interp(tu,a0,e)
  e0=max(np.quantile(env,.65),np.quantile(e,.6)*.55)
  z*=(e0/np.maximum(env,.48*e0))[:,None]**.52
  y=pan(z,.134,.47)
  amp=max(norm(y),.25*e0)
  amount=db(.153*(v-80)+np.interp(key,[55,67,75,81,88,95],[1.1,.4,-.8,-1.5,-2.4,-4]))*.0685*bal
  attack=np.sin(np.pi/2*np.clip((t+lead)/(lead+(.009 if connect else .016)),0,1))**1.45
  release=np.sin(np.pi/2*np.clip((dur+tail-t)/(tail+(.014 if into else min(.062,dur*.25))),0,1))**1.55
  phase=np.clip(t/dur,0,1)
  bow=.95+.1*np.sin(np.pi*phase)
  if dur>.38:
   bow=(.86+.22*np.maximum(0,np.sin(pi*phase))**.9+.073*np.cos(2*pi*(phase-.13)))
   if a.art=='cresc':bow*=.55+.66*phase
  if dur>.70:
   bow*=.92+.135*np.sin(phase*pi)+.041*np.sin(2*pi*phase+.3)
   if a.art=='dolce':bow*=1-.45*phase**3.0
  if a.art in ['marc','bow'] or same:bow+=.129*np.exp(-np.maximum(t,.0)/.05)
  y*=(attack*release*bow*amount/amp)[:,None]
  place(bus,at-lead,y)
  if a.art=='marc' or (same and dur<.21):
   rr=state[key]=3-state.get(key,2)
   vshort(a,rr,'spic',at,dur,bus,v-3,bal*.36,rng)
def render(notes,duration=DUR,stem='tracks',separate=True):
 byname={'piano':'RLM','violin':'V'}
 total=np.zeros((int(duration*SR),2),dtype='float32')
 for name,parts in byname.items():
  group=[a for a in notes if a.part in parts and 0<=sec(a.t)<duration]
  bus=np.zeros_like(total)
  if name=='piano':piano(group,bus)
  else:violin(group,bus)
  print(name,len(group),'RMS %.1f peak %.1f'%(20*log10(norm(bus)),20*log10(abs(bus).max()+1e-10)),flush=True)
  if separate:sf.write(stem+'/'+name+'.wav',bus,SR,subtype='FLOAT')
  total+=bus
 return total
if __name__=='__main__':
 import score
 score.intro()
 y=render(score.notes,duration=21,stem='analysis')
 sf.write('analysis/first.wav',y,SR,subtype='FLOAT')
