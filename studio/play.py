from duo import *
import render
import nuance
import numpy as np, soundfile as sf,scipy.signal as ss,scipy.ndimage as ndi
import pyloudnorm as pyln
from render import SR,db,place,fade,pan,norm
from pathlib import Path
def timespec(b,e):
 return b.j+e.u*(2/3), e.d*(2/3)
def eventlist(bars):
 events=[]
 for part in ['V','R','L']:
  slurred=False;tie=None
  for b in bars:
   for e in getattr(b,part):
    leg_in=slurred
    if '(' in e.code:slurred=True
    if ')' in e.code:slurred=False
    if e.rest:continue
    t,d=timespec(b,e)
    if tie:
     for item in tie:item.d+=d
     if '~' not in e.code:tie=None
     continue
    yes=[]
    for i,n in enumerate(e.n):
     short='.' in e.code;acc='>' in e.code
     v=e.vel
     td=d
     if part=='V':
      art='' if leg_in else 'bow'
      if 28<=b.no<=35:art='pizz'
      elif short:art='spic'
      elif acc and (d<=4 or b.no in [44,52,96,122,130,138]):art='marc'
      elif not slurred and d<=2 and not leg_in:art='short'
      if art in ('bow','marc') and not slurred and '~' not in e.code:td=max(.6,d-.18)
      bal=1
      if b.no in [16,17,60,61,62,63,66,67,78,79,80,112,113,114,115]:bal=.9
      timing=.002
     else:
      art='dry' if short else ('marc' if acc else '')
      if len(e.n)>1 and i==0:v-=4
      if part=='L' and n<=48:v-=1
      release=min(.38,d*.165)
      if short:td*=.52
      elif '~' not in e.code:
       # half-pedal decay to the end of this harmony, no added key events
       until=8-(t-1)%8
       exp=min(4.55,max(0,until-d))*b.ped
       td=d-release*(1-b.ped)+exp
      bal=(.92 if part=='L' else 1.)
      timing=(-.0022 if part=='L' else .0013)+i*.00235
     item=Note(part,t,n,td,v,art,bal,timing)
     nuance.touch(item,b,e)
     yes.append(item);events.append(item)
    if '~' in e.code:tie=yes
 return events
def perform(bars,tempo=195,prefix='mix',preview=False):
 ratio=195/tempo
 seq=eventlist(bars)
 for item in seq:
  item.t=(item.t-1)*ratio+1;item.d*=ratio
 events={c:[] for c in 'LRV'}
 for e in seq:events[e.part].append(e)
 duration=210.90678 if tempo==195 else 4*60/tempo*(len(bars)+1)+7.65
 if preview: duration=(len(bars)+1)*4*60/tempo+1.2
 pianonotes=sorted(events['L']+events['R'],key=lambda note:note.t)
 for part,ev,fun in [('p',pianonotes,render.piano),('v',events['V'],render.violin)]:
  bus=np.zeros((int(duration*SR),2),'f')
  fun(ev,bus)
  nuance.shaping(bus,tempo,SR,part)
  print(part,len(ev),'RMS %.1f peak %.1f'%(20*log10(norm(bus)),20*log10(abs(bus).max()+1e-10)),flush=True)
  assert np.all(np.isfinite(bus))
  sf.write('tracks/'+prefix+'_'+part+'.wav',bus,SR,subtype='FLOAT')
def peq(x,f,q,amount):
 a=10**(amount/40)
 w=2*pi*f/SR;c=cos(w);al=sin(w)/(2*q)
 b=np.array([1+al*a,-2*c,1-al*a])
 aa=np.array([1+al/a,-2*c,1-al/a])
 return ss.lfilter(b,aa,x,axis=0).astype('f')
def hp(x,f,order=2):
 return ss.sosfilt(ss.butter(order,f,btype='highpass',fs=SR,output='sos'),x,axis=0).astype('f')
def lp(x,f,order=2):
 return ss.sosfilt(ss.butter(order,f,btype='lowpass',fs=SR,output='sos'),x,axis=0).astype('f')
def room_ir(seed=310,decay=1.92,pre=.024):
 rng=np.random.default_rng(seed)
 y=np.zeros((int(SR*(decay*1.25+pre)),2),dtype='f')
 t=np.arange(len(y),dtype='f')/SR-pre
 for band,rtime,hi in [(.54,1.12,470),(.85,.95,3600),(.61,.59,9500)]:
  noise=lp(rng.normal(0,1,y.shape).astype('f'),hi)
  env=np.exp(-6.91*np.maximum(0,t)/(decay*rtime))*np.clip(t/.043,0,1)**1.3
  y+=band*noise*env[:,None]
 y=hp(y,128)
 for ch in range(2):
  y[:,ch]*=.868/np.linalg.norm(y[:,ch])
  for ti,am in [(.008,.16),(.013,.16),(.022,.18),(.029,.158),(.036,.134),(.044,.119),(.057,.096),(.062,.07)]:
   y[round(SR*(ti+pre*.54+rng.uniform(-.0029,.0029))),ch]+=am*rng.choice([-1,1])
 return lp(hp(y,125),9900)
def verb(x,seed=310,decay=1.92,pre=.024):
 ir=room_ir(seed,decay,pre)
 y=np.zeros_like(x)
 mono=x.mean(1)
 for ch in range(2):
  src=x[:,ch]*.30+mono*.70
  y[:,ch]=ss.oaconvolve(src,ir[:,ch])[:len(y)]
 return y
def leveler(x,amount=1,threshold=-18):
 step=240
 rms=np.sqrt(np.mean(x[:len(x)//step*step].reshape(-1,step*2)**2,axis=1))
 q=20*np.log10(ndi.gaussian_filter1d(rms,8)+1e-8)
 cut=np.log1p(np.exp((q-threshold)*.45))/.45
 g=ndi.gaussian_filter1d(ndi.maximum_filter1d(cut,12),10)
 env=(10**(-amount*g/20)).astype('f')
 return x*np.interp(np.arange(len(x)),step*np.arange(len(env)),env).astype('f')[:,None]
def shape(x,part):
 if part=='p':
  x=hp(x,43)
  x=peq(x,195,.64,-1.4)
  x=peq(x,1020,1.1,-.5)
  x=peq(x,4240,.58,1.7)
  x=leveler(x,.24,-20)
  y=x+.185*verb(x,319,1.98,.020)
 else:
  x=hp(x,178)
  x=peq(x,420,1.2,1)
  x=peq(x,1020,.94,-1.3)
  x=peq(x,2640,1.01,-2.0)
  x=peq(x,3580,1.88,-1.35)
  x=peq(x,7260,.72,.88)
  x=peq(x,2100,.83,-.84)
  x=leveler(x,.32,-23)
  y=x+.25*verb(x,311,2.15,.023)
 return y
def limiter(y,thr=.832):
 m=np.max(np.abs(y),axis=1)
 env=ndi.maximum_filter1d(m,int(.008*SR))
 down=env[::24]
 g=np.minimum(1,thr/(down+1e-9))
 g=ndi.gaussian_filter1d(ndi.minimum_filter1d(g,23),4.5)
 y*=np.interp(np.arange(len(y)),np.arange(len(g))*24,g).astype('f')[:,None]
 return y
def master(y,target=-15.5,fin=True):
 meter=pyln.Meter(SR)
 if fin:fade(y,.025,1.24)
 else:fade(y,.018,.74)
 y=leveler(y,.21,-19)
 val=meter.integrated_loudness(y)
 y*=db(target-val)
 y=limiter(y)
 print('Max peak',round(20*np.log10(abs(y).max()),2),'LUFS',round(meter.integrated_loudness(y),2))
 return y
def mix(prefix='mix',out='analysis/test.wav',preview=False):
 p=shape(sf.read('tracks/'+prefix+'_p.wav',dtype='float32')[0],'p')
 v=shape(sf.read('tracks/'+prefix+'_v.wav',dtype='float32')[0],'v')
 if not preview:
  for i,x in [('p',p),('v',v)]:sf.write('tracks/'+prefix+'_'+i+'FX.wav',x,SR,subtype='FLOAT')
 y=p*.92+v*1.12
 y=master(y,fin=not preview)
 sf.write(out,y,SR,subtype='PCM_24')
if __name__=='__main__':
 import duo
 if hasattr(duo,'compose'):duo.compose()
 else:opening();bells();rhythm();rise();reverie();bridge()
 perform(B,195,'audition',True);mix('audition','analysis/duo.wav',True)
