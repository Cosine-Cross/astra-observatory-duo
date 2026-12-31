from pathlib import Path
from notation import *
import fitz, io,os,sys,glob
from fontTools.ttLib import TTFont
from fontTools import subset
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
out=Path(__file__).resolve().parents[1]/'Observatory'
tmp=Path('tmp/pdfs')
fontsrc=Path('/usr/share/fonts')
fs={
 'Roman':fontsrc/'opentype/urw-base35/P052-Roman.otf',
 'Ital':fontsrc/'opentype/urw-base35/P052-Italic.otf',
 'Bold':fontsrc/'opentype/urw-base35/P052-Bold.otf',
 'Sans':fontsrc/'truetype/liberation/LiberationSans-Regular.ttf',
 'SansB':fontsrc/'truetype/liberation/LiberationSans-Bold.ttf',
 'CN':fontsrc/'opentype/noto/NotoSansCJK-Regular.ttc',
 'CS':fontsrc/'opentype/noto/NotoSerifCJK-Regular.ttc',
 'CNB':fontsrc/'opentype/noto/NotoSansCJK-Bold.ttc'
}
def rgb(color):return tuple(int(color[i:i+2],16)/255 for i in [0,2,4])
ink='172737';sub='41576A';teal='196A72';gold='AC7742';muted='425560';rule='9EB2B1'
def smallfont(style,text):
 path=tmp/(style+'.otf')
 options=subset.Options(retain_gids=True)
 font=TTFont(fs[style],fontNumber=2)
 sub=subset.Subsetter(options=options)
 sub.populate(text=text)
 sub.subset(font)
 font.save(path)
 return path
PAGENAME={'score':'合奏总谱','violin':'小提琴分谱','piano':'钢琴分谱'}
ENG={'score':'FULL SCORE','violin':'VIOLIN','piano':'PIANO'}
FILENAME={'score':'Observatory-Score','violin':'Observatory-Violin','piano':'Observatory-Piano'}
PHRASE={'A':'引子','B':'钟声','C':'拨弦与切分','D':'长弓主题','E':'间奏','F':'旋律交接','G':'钟声再现','H':'转调','I':'过门','J':'渐强','K':'主题变奏','L':'再现','M':'尾段','N':'尾声'}
allchars='小提琴与钢琴二重奏合奏总谱分谱建议指法第三把位小节作曲かめりあ（）·原速每分钟拍第页练习预备右手左手' + ''.join(PHRASE.values())+'0123456789–— '
class Text:
 def __init__(self,fonts=fs):
  self.faces={};self.data={}
  for name,raw in fonts.items():
   if name.startswith('C'):raw=smallfont(name,allchars)
   self.data[name]=Path(raw).read_bytes()
   self.faces[name]=fitz.Font(fontbuffer=self.data[name])
 def draw(self,p,text,x,y,k='Sans',size=9,color=ink,align='left',space=0):
  if not text:return
  p.insert_font(fontname='Obs'+k,fontbuffer=self.data[k])
  f=self.faces[k];length=f.text_length(text,fontsize=size)+space*(len(text)-1)
  x=x-length*(.5 if align=='center' else 1 if align=='right' else 0)
  if space:
   for ch in text:
    if ch!=' ':p.insert_text((x,y),ch,fontsize=size,fontname='Obs'+k,color=rgb(color))
    x+=f.text_length(ch,fontsize=size)+space
  else:p.insert_text((x,y),text,fontsize=size,fontname='Obs'+k,color=rgb(color))
  return length
def motif(p,x,y,sz):
 # an orbital diagram connecting two halves of a fine rule
 p.draw_line((x-38*sz,y),(x-15*sz,y),width=.58,color=rgb(rule))
 p.draw_line((x+15*sz,y),(x+38*sz,y),width=.58,color=rgb(rule))
 p.draw_circle((x,y),7.35*sz,width=.54,color=rgb(teal))
 p.draw_oval(fitz.Rect(x-13*sz,y-3.1*sz,x+13*sz,y+3.1*sz),width=.6,color=rgb(teal),morph=(fitz.Point(x,y),fitz.Matrix(21)))
 pts=[fitz.Point(x+v[0]*sz,y+v[1]*sz) for v in ((0,-4.4),(.93,-.88),(3.55,0),(.93,.88),(0,4.4),(-.93,.88),(-3.55,0),(-.93,-.88),(0,-4.4))]
 p.draw_polyline(pts,color=None,fill=rgb(gold))
 p.draw_circle((x+9.9*sz,y-5.31*sz),1.19*sz,color=None,fill=rgb(gold))
def tempo(p,x,y):
 p.draw_oval(fitz.Rect(x,y-3.8,x+5.85,y+.34),color=None,fill=rgb(ink),morph=(fitz.Point(x+3,y-2),fitz.Matrix(23)))
 p.draw_line((x+5.38,y-2.6),(x+5.38,y-13.3),width=.74,color=rgb(ink))
def headers(t,p,mode,i,n,a,b):
 W,H=p.rect.width,p.rect.height; L=41.1;R=W-L;C=W/2
 def label(*args,**kwargs):return t.draw(p,*args,**kwargs)
 if i==0:
  motif(p,C,33.5,1.04)
  label('Observatory',C,81,'Ital',38.5,ink,'center',.04)
  label('小提琴与钢琴二重奏',C,102,'CS',11.2,sub,'center',1.9)
  y=132 if mode=='score' else 124
  tempo(p,L,y+.2)
  label('= 195',L+11.0,y,'Bold',11.25,ink)
  label(PAGENAME[mode],C,y,'CN',9.35,teal,'center',2.0)
  nme='Camellia'
  width=label('（かめりあ）',R+3,y-.35,'CN',8.55,sub,'right')
  label(nme,R+1-width,y,'Roman',11,ink,'right')
  p.draw_line((L,y+10),(R,y+10),color=rgb(rule),width=.47)
 else:
  label('Observatory',L,34,'Ital',13.1,ink)
  label('Camellia',C,34,'Roman',10.5,sub,'center')
  label(PAGENAME[mode],R,33.4,'CN',8.8,teal,'right',1.05)
  p.draw_line((L,43.3),(R,43.3),width=.46,color=rgb(rule))
 p.draw_line((L,H-44),(R,H-44),width=.46,color=rgb(rule))
 label('mm.  '+str(a)+' – '+str(b),L,H-26.8,'Sans',8.4,sub)
 label(ENG[mode],C,H-26.8,'SansB',7.8,sub,'center',1.)
 label(str(i+1)+'  /  '+str(n),R,H-26.8,'Sans',8.55,sub,'right')
def publish(t,mode):
 d=fitz.open(tmp/(mode+'.pdf'))
 name=FILENAME[mode]+'.pdf'
 assert len(d)==len(BREAKS[mode])
 start=1;toc=[]
 for i,p in enumerate(d):
  stop=BREAKS[mode][i][-1]
  headers(t,p,mode,i,len(d),start,stop)
  for b,(k,desc) in MARKS.items():
   if b<start or b>stop:continue
   # Anchor in the system where the rehearsal letter is printed
   co=[j for j in p.get_text('words') if j[4]==k]
   height=max(0,co[0][1]-45) if co else 0
   if start==1 and b==1:height=0
   toc.append([1,f'{k}    {PHRASE[k]}    ·    m. {b}',i+1,height])
  start=stop+1
 d.set_toc(toc)
 d.set_metadata({'title':'Observatory  |  '+PAGENAME[mode],'subject':'小提琴与钢琴二重奏 · '+PAGENAME[mode],'author':'Camellia (かめりあ) · Composer','creator':'LilyPond 2.24 · Violin and piano reduction'})
 d.save(out/name,garbage=4,deflate=True);d.close()
 d=fitz.open(out/name)
 assert PAGENAME[mode] in d[0].get_text().replace(' ','')
 print(name,len(d),len(d.get_toc()), (out/name).stat().st_size)
if __name__=='__main__':
 fonts=Text({k:fs[k] for k in ['Roman','Bold','Ital','Sans','SansB','CN','CS']})
 for s in sys.argv[1:] or ['score','violin','piano']:publish(fonts,s)
