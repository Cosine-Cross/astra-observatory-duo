from book import fs,Path,MARKS,PHRASE,out
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageChops
import numpy as np,pickle,os,sys,subprocess as sp,soundfile as sf,math
from functools import lru_cache
tmp=Path('tmp/movie')
systems=pickle.load((tmp/'data.pickle').open('rb'))
line={no:k for k,g in enumerate(systems) for no in g['pos']}
assert sorted(line)==list(range(1,165))
W=1920;H=1080;FPS=26
ink='#132A35';teal='#176C70';sub='#3D535A';gold='#AD723B';muted='#547174'
lt='#ADBFBA';paper='#FAFAF6'
origin=1/13-.00275
@lru_cache(None)
def font(name,sz):
 return ImageFont.truetype(str(fs[name]),sz,index=2 if name.startswith('C') else 0)
def label(im,s,x,y,sty='Sans',size=28,color=ink,align='l'):
 d=ImageDraw.Draw(im);f=font(sty,size)
 b=d.textbbox((0,0),s,font=f)
 w=b[2]-b[0];h=b[3]-b[1]
 x=round(x-b[0]-w*{'l':0,'r':1,'c':.5}[align])
 d.text((x,round(y-b[1]-h/2)),s,font=f,fill=color)
 return x+b[2]
def orbital(im,cx,cy,r=19):
 # supersampled, matching the printed edition
 s=4
 icon=Image.new('RGB',(s*8*r,s*4*r),paper)
 d=ImageDraw.Draw(icon);x=s*4*r;y=s*2*r;k=r*s
 d.ellipse((x-k,y-k,x+k,y+k),outline=teal,width=round(2.1*s))
 theta=np.deg2rad(np.arange(0,362))
 def ellipse(t):
  a=1.83*k*np.cos(t);b=.42*k*np.sin(t);ang=np.deg2rad(-21)
  return x+a*np.cos(ang)-b*np.sin(ang),y+a*np.sin(ang)+b*np.cos(ang)
 d.line(list(zip(*ellipse(theta))),width=2*s,fill=teal)
 x0,y0=ellipse(np.deg2rad(-28));r0=k*.185
 d.ellipse((x0-r0,y0-r0,x0+r0,y0+r0),fill=gold)
 d.polygon([(x+k*dx,y+k*dy) for dx,dy in [(0,-.68),(.135,-.14),(.49,0),(.135,.14),(0,.68),(-.135,.14),(-.49,0),(-.135,-.14)]],fill=gold)
 im.paste(icon.resize((8*r,4*r),Image.Resampling.LANCZOS),(cx-4*r,cy-2*r))
def tempo(im,x,y,n):
 w=Image.new('RGB',(96,152),paper)
 d=ImageDraw.Draw(w)
 d.ellipse((5,99,68,143),fill=ink)
 w=w.rotate(21,resample=Image.Resampling.BICUBIC,center=(35,121),fillcolor=paper)
 d=ImageDraw.Draw(w);d.line((61,115,61,9),width=8,fill=ink)
 im.paste(w.resize((24,38),Image.Resampling.LANCZOS),(x,y-20))
 label(im,'= '+str(n),x+34,y+2,'Bold',30,ink)
@lru_cache(6)
def strip(idx,secondary=False):
 m=systems[idx]
 im=Image.open(tmp/f'sys-{idx:02d}.png')
 w,h=im.size
 scale=min((1782 if secondary else 1804)/w,(432 if secondary else 456)/h)
 im=im.resize((round(w*scale),round(h*scale)),Image.Resampling.LANCZOS)
 im=ImageOps.colorize(im,'#2F4247' if secondary else '#10191E',paper)
 return im
def find_mark(n):
 m=max(i for i in MARKS if i<=max(1,n))
 return MARKS[m]
def create(n,tempo_value):
 page=Image.new("RGB",(W,H),paper);d=ImageDraw.Draw(page)
 k=line[max(n,1)];info=systems[k]
 orbital(page,96,48,20)
 titleend=label(page,'Observatory',153,51,'Ital',54)
 d.line((titleend+31,29,titleend+31,67),fill=lt,width=2)
 label(page,'Camellia',titleend+59,49,'Roman',32,sub)
 key,term=find_mark(n)
 # rehearsal location
 d.rounded_rectangle((835,24,881,70),radius=5,fill=teal)
 label(page,key,858,47,'Bold',31,paper,'c')
 x=label(page,PHRASE[key],905,47,'CNB',29,ink)
 label(page,term,x+20,49,'Ital',27,muted)
 tempo(page,1340,47,tempo_value)
 d.line((1602,28,1602,67),fill=lt,width=2)
 if n<1:label(page,'预 备',1735,47,'CNB',28,teal,'c')
 else:
  label(page,str(n),1722,46,'Bold',37,ink,'r')
  label(page,'/ 164',1742,47,'Sans',27,muted)
 d.line((62,95,W-62,95),width=2,fill='#C2D1CD')
 st=strip(k);w,h=st.size;sc=w/info['size'][0];x=(W-w)//2;y=340-h//2
 pos=info['pos'][max(1,n)]
 x0,x1=(round(x+v*sc) for v in pos['bounds'])
 # Slight overscan beyond the staves so dynamics and fingerings stay readable
 y0=max(116,round(y+(info['top']-7.6)*sc));y1=min(563,round(y+(info['bottom']+6.4)*sc))
 page.paste(st,(x,y))
 if n>0:
  rect=(x0,y0,x1,y1)
  page.paste(ImageChops.multiply(page.crop(rect),Image.new('RGB',(x1-x0,y1-y0),'#DCF5F0')),rect)
 d.line((62,589,814,589),width=2,fill=lt);d.line((1106,589,W-62,589),width=2,fill=lt)
 if k+1<len(systems):
  nxt=systems[k+1]
  label(page,'下一行',853,588,'CNB',22,teal)
  label(page,str(nxt['start'])+' – '+str(nxt['end']),1009,589,'SansB',23,sub,'c')
  preview=strip(k+1,True)
  page.paste(preview,((W-preview.width)//2,839-preview.height//2))
 else:
  label(page,'尾    声',960,589,'CNB',23,teal,'c')
  orbital(page,960,721,34)
  label(page,'Observatory',960,838,'Ital',100,ink,'c')
  label(page,'Camellia',960,929,'Roman',39,sub,'c')
  label(page,'小 提 琴  与  钢 琴  二 重 奏',960,1004,'CS',27,teal,'c')
 return page, np.array(pos['time']), np.array(pos['x'])*sc+x, y0,y1
def frame(base,n,u,final=False):
 page,ut,xt,y0,y1=base
 im=page.copy()
 d=ImageDraw.Draw(im)
 beat=min(3,int(u//6))
 for j in range(4):
  x=1495+j*25
  if not final and j==beat:
   d.ellipse((x-8,40,x+8,56),fill=teal if j else gold)
  else:d.ellipse((x-5,43,x+5,53),fill=lt)
 stop=62+round((W-124)*max(0,(n-1+u/24))/164)
 if stop>62:d.rectangle((62,93,stop,96),fill=teal)
 for m in MARKS:
  t=62+round((W-124)*(m-1)/164)
  d.ellipse((t-4,91,t+4,99),fill=gold if t<=stop else '#A0B6B3')
 if n and not final:
  x=round(np.interp(u,ut,xt))
  box=(x-3,y0,x+3,y1)
  im.paste(ImageChops.multiply(im.crop(box),Image.new('RGB',(6,y1-y0),'#62BEBB')),box)
  d.polygon([(x-10,104),(x+10,104),(x,115)],fill=teal)

 return im
def chapterdata(tempo,duration):
 meta=tmp/f'chapters{tempo}.txt'
 txt=';FFMETADATA1\ntitle=Observatory · 小提琴与钢琴二重奏\nartist=Camellia (かめりあ)\ncomment=Violin and piano arrangement. Piano samples by Alexander Holm, Salamander Grand Piano V3 CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/), edited for dynamics and expression. Solo violin samples from Versilian Studios VSCO 2 CE (CC0).\n'
 ns=list(MARKS)
 for m,k in enumerate(ns):
  start=0 if m==0 else round((origin+240/tempo*k)*1000)
  end=round((origin+240/tempo*ns[m+1])*1000) if m+1<len(ns) else round(1000*duration)
  key=MARKS[k][0]
  txt+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={start}\nEND={end}\ntitle={key}   {PHRASE[key]} · m. {k}\n'
 meta.write_text(txt)
 return meta
def video(tempo=195):
 source='analysis/duo195.wav' if tempo==195 else 'tmp/audio/countin156.wav'
 duration=sf.info(source).duration;length=math.ceil(duration*FPS)
 meta=chapterdata(tempo,duration)
 output=out/'Observatory-Score.mp4' if tempo==195 else out/'Practice/156-Score.mp4'
 args=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s:v',f'{W}x{H}','-r',str(FPS),'-i','-','-i',source,'-i',str(meta),'-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-profile:v','high','-preset','veryfast','-tune','stillimage','-threads','3','-crf','15','-g',str(FPS*5),'-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-t',str(duration),str(output)]
 proc=sp.Popen(args,stdin=sp.PIPE,bufsize=2**23)
 last=-1
 try:
  for t in range(length):
   b=max(0,(t/FPS-origin)*tempo/240.)
   n=min(int(b+1.e-7),164);u=min(24,max(0,(b-n)*24))
   if n!=last:
    base=create(n,tempo);last=n
    if n%16==0:print('bar',n,'frame',t,flush=True)
   im=frame(base,n,u,b>=165)
   proc.stdin.write(im.tobytes())
 finally:
  proc.stdin.close()
  code=proc.wait()
  assert code==0
 print(output,output.stat().st_size)
if __name__=='__main__':
 if len(sys.argv)>1:video(int(sys.argv[1]))
 else:
  for k in [0,1,4,11,16,28,44,60,88,94,96,121,137,153,164]:
   frm=frame(create(k,195),k,6)
   frm.save(tmp/f'demo{k}.png')
   frm.resize((960,540),Image.Resampling.LANCZOS).save(tmp/f'sm{k}.png')
