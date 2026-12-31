from samplerinfo import *
import scipy.ndimage as ndi
def identify(ff,kind):
 y,sr=sf.read(ff,frames=230000,dtype='float32')
 nm=ff.stem.split('_')[2];root=pitch(nm)+(12 if kind=='spic' else 0)
 f0=440*2**((root-69)/12)
 if kind=='arco':y=y[:int(sr*4.45)]
 env,st=onset(y,sr)
 step=int(.009*sr)
 w=int(sr*.046/2)*2;nft=4096
 win=np.hanning(w).astype('f')
 X=abs(fft.rfft(np.lib.stride_tricks.sliding_window_view(np.pad(y.mean(-1),(w//2,w//2)),w)[::step]*win,nft,axis=1))
 f=f0/sr*nft
 hs=np.arange(1,min(11,int(7300/f0)+1))
 cand=f*hs[:,None]*2**(np.arange(-100,101,2)[None,:]/1200)
 i=np.floor(cand).astype(int)
 s=(X[:,i]*(i+1-cand)+X[:,i+1]*(cand-i))
 fit=np.sum(s**1.5,axis=1)
 o=np.argmax(fit,axis=1)
 o=np.clip(o,1,99)
 vals=fit[np.arange(len(o))[:,None],o[:,None]+np.arange(-1,2)]
 peak=(o+ .5*(vals[:,0]-vals[:,2])/(vals[:,0]-2*vals[:,1]+vals[:,2]-1e-13))*2-100
 t=np.arange(len(peak))*step/sr
 amp=np.interp(t*sr/st,np.arange(len(env)),env)
 level=np.sqrt(ndi.gaussian_filter1d(amp**2,3))
 k=np.flatnonzero((abs(peak)<98)&(level>level.max()*.12))
 peak=np.interp(t,t[k],peak[k])
 peak=ndi.gaussian_filter1d(peak,1.05)
 mean=ndi.gaussian_filter1d(peak,10)
 # level correction for changes of bow pressure, retain the original microdynamics
 ar=ndi.gaussian_filter1d(level,4)
 lag=int(round((env>np.max(env)*.27).argmax()*st))
 if kind=='arco':
  print(nm,ff.stem[-1],root,round(peak[k].mean()),round(peak[k].std()),round(db(level.max())),round(db(np.percentile(ar,50))),round(t[k[-1]],2))
 return dict(t=t,level=ar,peak=peak,mean=mean,lag=lag,root=root)
if __name__=='__main__':
 od=Path('tools/intonation');od.mkdir(exist_ok=True)
 for kind,path in [('arco','Arco Vib'),('spic','spic'),('pizz','Pizz')]:
  for ff in sorted(Path('samples/Strings/Solo Violin',path).glob('*.wav')):
   vals=identify(ff,kind)
   np.savez(od/(ff.stem+'.npz'),**vals)
