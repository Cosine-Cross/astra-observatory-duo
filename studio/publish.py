from pathlib import Path
import numpy as np,subprocess as sp,soundfile as sf,sys
from play import SR,db,master,limiter
out=Path(__file__).resolve().parents[1]/'Observatory'
pdt=out/'Practice'
for folder in [out,pdt,Path('tmp/audio')]:folder.mkdir(parents=True,exist_ok=True)
credit="Arrangement for one pianist and one violinist, transcribed from the supplied recording. Sampled instruments: Salamander Grand Piano V3 by Alexander Holm (FreePats FLAC edition, CC BY 3.0, https://creativecommons.org/licenses/by/3.0/) and VSCO 2 CE solo violin by Versilian Studios (CC0). Pitches, envelopes, intonation, expression and ambience adjusted."
def renderfile(src,dst,title,tempo,encoding='mp3',track=1):
 enc={'mp3':['-c:a','libmp3lame','-b:a','320k','-id3v2_version','3'],'mp3p':['-c:a','libmp3lame','-b:a','224k','-id3v2_version','3'],'flac':['-c:a','flac','-compression_level','8']}[encoding]
 tags={'title':title,'artist':'Camellia (かめりあ) · Violin & Piano Arrangement','album':'Observatory  /  小提琴与钢琴','album_artist':'Violin & Piano','composer':'Camellia (かめりあ)','genre':'Chamber Music','TBPM':str(tempo),'track':str(track),'comment':credit}
 args=['ffmpeg','-nostdin','-y','-loglevel','error','-i',str(src),'-map','0:a','-map_metadata','-1','-ar','48000','-ac','2',*enc]
 for k,v in tags.items():args+=['-metadata',k+'='+v]
 sp.run([*args,str(dst)],check=True)
 print(dst.name,round(dst.stat().st_size/1e6,2),flush=True)
def release():
 for fmt in ['mp3','flac']:
  renderfile('analysis/duo195.wav',out/('Observatory-Duo.'+fmt),'Observatory · 小提琴与钢琴二重奏',195,fmt,1)
def countin(x,tempo):
 # Four short count-in clicks before the ensemble enters, never on the concert master.
 onset=1/13-.00275;beat=60/tempo
 for k in range(4):
  n=round((onset+beat*k)*SR)
  t=np.arange(round(.067*SR))/SR
  f=1420. if k==0 else 985.
  click=(np.sin(2*np.pi*f*t)+.225*np.sin(2*np.pi*f*1.51*t))*np.exp(-t*76)*(1-np.exp(-t/.00035))*.23
  x[n:n+len(t)]+=click[:,None]
 return x
def study():
 for i,(tempo,part,desc) in enumerate([(156,'Duo','慢速合奏'),(156,'Piano','仅钢琴 · 练小提琴'),(156,'Violin','仅小提琴 · 练钢琴'),(195,'Piano','仅钢琴 · 练小提琴'),(195,'Violin','仅小提琴 · 练钢琴')],start=2):
  if part=='Duo':x,sr=sf.read('analysis/duo%d.wav'%tempo,dtype='float32')
  else:
   x,sr=sf.read('tracks/duo%d_%sFX.wav'%(tempo,part[0].lower()),dtype='float32')
   x=master(x,target=-17.8)
  assert sr==SR
  y=countin(x,tempo)
  tmp='tmp/audio/study.wav';sf.write(tmp,y,SR,subtype='PCM_24')
  renderfile(tmp,pdt/(f'{tempo}-{part}.mp3'),f'Observatory · {tempo} BPM · {desc}',tempo,'mp3p',i)
if __name__=='__main__':
 for arg in sys.argv[1:]:{'study':study,'release':release}[arg]()
