from pathlib import Path
import subprocess as sp,json,numpy as np,soundfile as sf,fitz
from scipy.signal import correlate
from guide import out,MARKS,ts,BREAKS
from collections import defaultdict
def ff(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,codec_type,sample_rate,channels,duration,nb_frames:chapter=start_time,end_time:chapter_tags=title','-of','json',str(f)]))
def audit():
 origin=1/13-.00275
 for f in sorted(out.rglob('*')):
  if f.suffix.lower() not in ['.flac','.mp3','.mp4']:continue
  data=ff(f)
  bpm=156 if '156' in f.name else 195
  info=sf.info(f'analysis/duo{bpm}.wav')
  sr=info.samplerate
  vid=f.suffix=='.mp4'
  au=[s for s in data["streams"] if s['codec_type']=='audio'][0]
  assert au['channels']==2 and int(au['sample_rate'])==sr
  if vid:
   v=data['streams'][0]
   assert v['width']==1920 and v['height']==1080 and abs(float(v['duration'])-info.duration)<.05
   assert len(data['chapters'])==len(MARKS)
   for ii,(b,ch) in enumerate(zip(MARKS,data['chapters'])):
    assert abs(float(ch['start_time'])-(0 if ii==0 else origin+240/bpm*b))<.00051
    assert ch['tags']['title'][0]==MARKS[b][0]
   sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(f),'-map','0:v','-an','-f','null','-'],check=True)
  x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(f),'-map','0:a:0','-f','f32le','-']),np.float32).reshape(-1,2)
  peak=np.max(np.abs(x))
  assert np.all(np.isfinite(x)) and abs(len(x)/sr-info.duration)<.025 and peak<.990
  if 'Practice' in str(f):
   for beat in range(4):
    i=int(sr*(origin+60/bpm*beat))
    assert np.max(abs(x[i:i+1000]))>.1 and np.max(abs(x[i-1100:i-100]))<.001
  else:
   assert np.max(abs(x[:sr]))<.001
  name='duo'
  if 'Piano' in f.name:name='p'
  elif 'Violin' in f.name:name='v'
  orig=f'analysis/duo{bpm}.wav' if name=='duo' else f'tracks/duo{bpm}_{name}FX.wav'
  z,_=sf.read(orig,dtype='float32')
  corr=[]
  for b in [1,28,67,98,130,153,159]:
   i=round((origin+b*240/bpm)*sr)
   a=x[i:i+sr,0];o=z[i:i+sr,0]
   c=correlate(a,o,'full')/(np.linalg.norm(a)*np.linalg.norm(o))
   assert abs(c.argmax()+1-sr)<=1
   corr.append(c.max())
  assert min(corr)>.97
  print(f.name,round(len(x)/sr,3),'sec',round(20*np.log10(peak),1),'dBFS','aligned',round(min(corr),4),flush=True)
 for f in out.glob('*.pdf'):
  d=fitz.open(f)
  book=f.stem.endswith('Book')
  if book:
   assert len(d)==18 and len(d.get_toc())==46
   assert len(d[0].get_links())==14
   assert all(ts(n,156) in d[0].get_text() and ts(n,195) in d[0].get_text() for n in MARKS)
   print('page labels',d.get_page_labels())
  else:assert len(d.get_toc())==14
  for page in d:
   im=page.get_pixmap(matrix=fitz.Matrix(1.2,1.2),colorspace=fitz.csGRAY)
   arr=np.frombuffer(im.samples,np.uint8).reshape(im.height,im.width)
   assert np.min(arr)<50
   for sl in [arr[:16],arr[-16:],arr[:,:10],arr[:,-10:]]:assert np.min(sl)==255
  print(f.name,len(d),'pages, margins OK')
if __name__=='__main__':audit()
