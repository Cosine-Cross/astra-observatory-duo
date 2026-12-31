from book import BREAKS,notation,compose,B,Path
import fitz,numpy as np,pickle,io
from PIL import Image,ImageOps
from itertools import chain
tmp=Path('tmp/movie')
def group(xs,tolerance=2.25):
 r=[]
 for x in sorted(xs):
  if len(r)>0 and (x-r[-1][-1])<tolerance:r[-1].append(x)
  else:r.append([x])
 return np.array([np.mean(q) for q in r]).round(3)
def extract(draw=False):
 compose()
 doc=fitz.open('tmp/pdfs/score.pdf');segments={p:dict((b.no,lst) for b,lst in notation(B,p)) for p in 'VRL'}
 start=1;systems=[]
 for page,ends in zip(doc,BREAKS['score']):
  dr=[d['rect'] for d in page.get_drawings()]
  lines=sorted([r for r in dr if r.width>300 and r.height<.05],key=lambda r:r.y0)
  assert len(lines)==len(ends)*15
  raw=page.get_text('rawdict')
  glyphs=[(ord(c['c']),(c['bbox'][0]+c['bbox'][2])/2,c['origin'][1]) for block in raw['blocks'] for line in block.get('lines',[]) for span in line['spans'] if span['font']=='Emmentaler-16' for c in span['chars'] if ord(c['c']) in [0,1,2,6,13,14]]
  scale=5
  pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),colorspace=fitz.csGRAY)
  gray=np.frombuffer(pix.samples,np.uint8).reshape((pix.height,pix.width))
  ys=np.where(gray.min(1)<247)[0]
  def cut(top,bottom):
   central=(top+bottom)/2
   gaps=np.diff(ys)
   candidate_y=(ys[:-1]+ys[1:])/2/scale
   idx=(candidate_y>=top)&(candidate_y<=bottom)
   return round(candidate_y[(gaps/scale-.63*abs(candidate_y-central)-1000*(~idx)).argmax()]*scale)
  prev=0
  for s,end in enumerate(ends):
   ls=lines[s*15:(s+1)*15];y0=ls[0].y0;y1=ls[4].y0;yb=ls[-1].y0
   stop=gray.shape[0] if s==len(ends)-1 else cut(yb,lines[s*15+15].y0)
   ys0=ys[(ys>=prev)&(ys<stop)]
   top=ys0.min()-4;bottom=ys0.max()+5
   assert not np.any(gray[top:top+1,:]<248) and not np.any(gray[bottom:bottom+1,:]<248)
   assert bottom-top<scale*155,(end,bottom-top)
   a=22*scale;b=558*scale
   if draw:Image.fromarray(gray[top:bottom,a:b]).save(tmp/f'sys-{len(systems):02d}.png')
   vlines=group([r.x0 for r in dr if r.width<.5 and abs(r.y0-y0)<.55 and abs(r.y1-y1)<.55],5.)
   info={'start':start,'end':end,'top':(y0*scale-top)/scale,'bottom':(yb*scale-top)/scale,'pos':{},'size':((b-a)/scale,(bottom-top)/scale),'p':page.number}
   if len(vlines)!=end-start+1:print('WRONG BAR COUNT',start,end,vlines)
   left=ls[0].x0
   for no,right in zip(range(start,end+1),vlines):
    times=sorted(set(q['u'] for p in 'VRL' for q in segments[p][no] if not q['mmrest']))
    xs=group([x for c,x,y in glyphs if left<x<right and top/scale<y<bottom/scale],2.7)
    if len(xs)!=len(times):
     print('MISMATCH',no,times,xs,[(c,round(x,1),round(y,1)) for c,x,y in glyphs if left<x<right and top/scale<y<bottom/scale])
    boundleft=left if no>start else xs[0]-6.2
    info['pos'][no]={'bounds':(float(boundleft-a/scale),float(right-a/scale)),'time':times+[24],'x':list(xs-a/scale)+[right-a/scale]}
    left=right
   systems.append(info)
   prev=stop;start=end+1
 print('systems',len(systems),'sizes',np.array([i['size'][1] for i in systems]))
 with (tmp/'data.pickle').open('wb') as f:pickle.dump(systems,f)
 return systems
if __name__=='__main__':extract(True)
