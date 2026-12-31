from book import *
import book,datetime
hints=[
 '第 4 小节把三连音均分在两拍内，钢琴守住八分音符。',
 '钢琴右手先休止半拍，钟声从第一拍的后半拍进入。',
 '小提琴先拨弦，第 35 小节留三拍拿稳弓，第 36 小节起弓奏。',
 '长弓拉平，钢琴在右手分解和弦中带出重音。',
 '小提琴靠指板轻拉，钢琴轻换踏板，避免低音混在一起。',
 '回到常规弓位。先对齐每小节的第一拍，再连起切分。',
 '钢琴接回钟声音型。第 95 小节由右手独奏。',
 '转入升 C 小调。先练第 95 至 96 小节的衔接。',
 '两声部都收轻，留意第 121 小节钢琴右手的弱起。',
 '右手保持八分音符均匀，和小提琴一起推向第 130 小节。',
 '转入 D 小调。第 136 小节把休止留足，再一起进入再现段。',
 '小提琴第 140 小节可在 E 弦用第三把位，三指落在高音 C。',
 '第 155 小节先找好第三把位，随后两小节逐渐加强。',
 '第 161 小节第一拍一起休止。末音让钢琴自然消散。']
def ts(n,t,frac=True):
 s=1/13-.00275+n*240/t
 if frac:
  i=int(s*10+.5)
  return f'{i//600:02d}:{i%600/10:04.1f}'
 return f'{int(s)//60:02d}:{int(s)%60:02d}'
def tab():
 rows=[]
 for j,(n,(key,term)) in enumerate(MARKS.items()):
  end=list(MARKS)[j+1]-1 if j+1<len(MARKS) else 164
  rows.append((key,PHRASE[key],str(n)+'–'+str(end),ts(n,195),ts(n,156),hints[j]))
 return rows
def onepage():
 # Assemble all strings before subsetting the selected Simplified Chinese face.
 items=[]
 def add(text,x,y,style='CN',size=9.1,color=ink,align='left',space=0):
  items.append([text,x,y,style,size,color,align,space])
 def rule(y,a=41.1,b=554.13,sw=.46,c='AFBFBE'):
  p.draw_line((a,y),(b,y),color=rgb(c),width=sw)
 def rect(x,y,w,h,fill,stroke=None,sw=.4):
  p.draw_rect(fitz.Rect(x,y,x+w,y+h),fill=rgb(fill) if fill else None,color=rgb(stroke) if stroke else None,width=sw)
 d=fitz.open();p=d.new_page(width=595.276,height=841.89)
 C=p.rect.width/2;L=41.1;R=p.rect.width-L
 motif(p,C,33.5,1.04)
 add('Observatory',C,81,'Ital',38.5,ink,'center',.04)
 add('小提琴与钢琴二重奏',C,102,'CN',11.2,sub,'center',1.9)
 add('合练索引',L,133,'CNB',13,teal,'left',1.6)
 add('Camellia',R,133,'Roman',12,ink,'right')
 rule(143)
 add('点击表中任一行可跳到总谱对应段落。时间从音频开头算起，练习版含四拍预备。',L,163,'CN',9.65,sub)
 # section map
 top=179;head=23.7;rh=27.9
 rect(L,top,R-L,head,'173844')
 for x,text,how in [(L+10,'段落','left'),(154,'小节','center'),(203,'原速 195','center'),(258,'慢速 156','center'),(300,'合练提示','left')]:
  add(text,x,top+15.6,'CNB',9.25,'FFFFFF',how)
 for j,(key,name,span,t1,t2,note) in enumerate(tab()):
  y=top+head+j*rh
  if j%2==0:rect(L,y,R-L,rh,'EEF4F2')
  rect(L+7.7,y+6.7,14.5,14.5,None,teal,.64)
  add(key,L+15,y+17.7,'Bold',10.1,teal,'center')
  add(name,L+29,y+17.1,'CNB',9.0)
  add(span,154,y+17.1,'Sans',9.45,ink,'center')
  add(t1,203,y+17.1,'Sans',9.45,ink,'center')
  add(t2,258,y+17.1,'Sans',9.45,teal,'center')
  add(note,300,y+17.1,'CN',8.25,ink)
 rule(top+head+14*rh)
 # playable reduction at a glance
 add('两人合练',L,622,'CNB',12.4,teal,space=1.5)
 add('4/4',R-131,622,'Bold',11.5,sub,'right')
 add('164 小节',R-71,621.3,'CN',9.5,sub,'right')
 add('195 BPM',R,622,'SansB',10.4,sub,'right')
 add('钢琴',L,648,'CNB',10.5,ink,space=1)
 add('左手单音，右手最多双音。全曲用到 30 个琴键，右手双音最宽为纯五度。',L+55,648,'CN',9.7,sub)
 add('小提琴',L,669,'CNB',10.5,ink,space=1)
 add('全程单声部，音域 D4 至 C6。谱中的指法和把位供参考，可按手型调整。',L+55,669,'CN',9.7,sub)
 add('速度',L,690,'CNB',10.5,ink,space=1)
 add('可用二分音符数大拍，每小节数两拍。慢速每分钟 78 拍，原速每分钟 97.5 拍。',L+55,690,'CN',9.7,sub)
 rect(L,710,R-L,65,'F5F2EA')
 rect(L,710,2.2,65,'AC7742')
 add('怎样用伴奏练习',L+13,730,'CNB',10.5,ink,space=.55)
 add('练钢琴时播放 Violin，练小提琴时播放 Piano。需要听合奏时选 Duo。',L+13,749,'CN',9.7,ink)
 add('文件名前的 156 和 195 表示速度。跟谱视频上半屏是当前行，下半屏预告下一行。',L+13,765,'CN',9.7,ink)
 rule(798)
 add('VIOLIN  &  PIANO',L,815,'SansB',8.2,sub,space=.97)
 add('排练标记  A–N',R,815,'CN',8.75,sub,'right')
 book.allchars+=''.join(row[0] for row in items)
 t=Text({k:fs[k] for k in ['Roman','Bold','Ital','Sans','SansB','CN','CNB']})
 for args in items:
  for ch in args[0]:
   assert t.faces[args[3]].has_glyph(ord(ch)),(args,ch)
  length=t.draw(p,*args)
  if args[6]=='left' and args[1]+length>R+.05:print('OUT',args[0],args[1]+length)
 d.set_metadata({'title':'Observatory · 合练索引','author':'Camellia (かめりあ) · Composer'})
 d.save(tmp/'guide.pdf',deflate=True,garbage=4);d.close()
def collect():
 d=fitz.open();names=[tmp/'guide.pdf']+[out/(FILENAME[k]+'.pdf') for k in ['score','violin','piano']]
 toc=[];labels=[]
 for k,file in enumerate(names):
  source=fitz.open(file)
  title=['合练索引','合奏总谱','小提琴分谱','钢琴分谱'][k];offset=len(d)
  toc.append([1,title,offset+1])
  labels.append({'startpage':offset,'prefix':['Guide-', 'Score-', 'Vln-', 'Pno-'][k],'style':'D','firstpagenum':1})
  for lvl,lab,pg,opts in source.get_toc(simple=False):
   x=opts.get('to',fitz.Point(0,0));toc.append([2,lab,offset+pg,float(x.y)])
  d.insert_pdf(source);source.close()
 d.set_toc(toc,collapse=1);d.set_page_labels(labels)
 d.set_metadata({'title':'Observatory · 小提琴与钢琴二重奏','subject':'合练索引、合奏总谱、小提琴分谱、钢琴分谱','author':'Camellia (かめりあ) · Composer','creator':'LilyPond 2.24 · Violin and piano reduction'})
 # In the guide, the row itself jumps to the matching place in the full score.
 for i in range(14):
  l,txt,num,y=toc[i+2]
  assert l==2
  p=d[0];row=179+23.7+i*27.9
  p.insert_link({'kind':fitz.LINK_GOTO,'from':fitz.Rect(41.1,row,554.15,row+27.9),'page':num-1,'to':fitz.Point(0,y)})
 fn=out/'Observatory-Book.pdf';d.save(fn,deflate=True,garbage=4);d.close()
 doc=fitz.open(fn)
 assert len(doc)==18 and len(doc[0].get_links())==14
 print(len(doc),'pages',len(doc.get_toc()),'bookmarks',fn.stat().st_size)
if __name__=='__main__':onepage();collect()
