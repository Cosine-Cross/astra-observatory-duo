import numpy as np, soundfile as sf, scipy.signal as ss,scipy.fft as fft
from pathlib import Path
def pitch_name(m):return 'C C# D D# E F F# G G# A A# B'.split()[m%12]+str(m//12-1)
def pitch(n):return (int(n[-1])+1)*12+'C C# D D# E F F# G G# A A# B'.split().index(n[:-1])
def db(y):return 20*np.log10(y+1e-9)
def onset(y,sr):
 step=int(sr*.0025)
 e=np.sqrt(np.mean(y[:(len(y)//step)*step].reshape(-1,step,2)**2,axis=(1,2)))
 return e,step
if __name__=='__main__':
 for kind in ['Arco*','spic','Pizz']:
  for ff in sorted(Path('samples/Strings/Solo Violin').glob(kind+'/*.wav')):
   if ('_p' in ff.stem or 'rr2' in ff.stem.lower() or 'v1_' in ff.stem) and kind!='Arco*':continue
   y,sr=sf.read(ff,frames=180000);e,step=onset(y,sr)
   attack=[(e>k*e.max()).argmax()*step/sr for k in [.04,.3,.65]]
   mid=int(sr*.15);yy=y.mean(axis=1)[mid:sr+mid] if kind=='Arco*' else y.mean(axis=1)[:int(sr*.18)]
   z=np.abs(fft.rfft(yy*np.hanning(len(yy)),n=sr));ix=ss.find_peaks(z)[0];peaks=ix[z[ix].argsort()[::-1][:5]]
   print(ff.stem.split('_',2)[-1],sr, *np.round(attack,3),round(db(e.max())),*peaks)
 print('piano')
 for f in range(24,108,6):
  ff=next(Path('samples').glob('Sal*/samples/'+pitch_name(f)+'v10.flac'))
  y,sr=sf.read(ff,frames=44100);e,step=onset(y,sr);print(pitch_name(f),sr,*np.round([(e>k*e.max()).argmax()*step/sr for k in [.04,.3,.65]],3),round(db(e.max())),round(db(np.std(y[:8800]))),round(db(np.std(y[:8800,0])/np.std(y[:8800,1])),1))
