"""Export the same sounding events as both the printed score and the sample render."""
from notation import *
from lxml import etree as ET
from mido import MidiFile, MidiTrack, Message, MetaMessage, bpm2tempo
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'Observatory'
PB={r[-1]+1 for r in BREAKS['score']}
SB={n+1 for page in BREAKS['score'] for n in page}
DB=[15,27,43,59,77,95,111,121,129,136,152,158]
parts=['V','R','L']
def make_midi():
 ppq=960;u=ppq//6;bt=24*u;end=len(B)*bt
 f=MidiFile(type=1,ticks_per_beat=ppq)
 def save_track(name,events):
  tr=MidiTrack()
  tr.name=name;last=0
  for t,p,msg in sorted(events,key=lambda a:(a[0],a[1])):
   assert t>=last
   msg.time=t-last;tr.append(msg);last=t
  assert last<=end
  tr.append(MetaMessage('end_of_track',time=end-last));f.tracks.append(tr)
 conductor=[(0,-3,MetaMessage('text',text='Camellia - Observatory / Violin and piano reduction')),
          (0,-2,MetaMessage('time_signature',numerator=4,denominator=4,clocks_per_click=24)),
          (0,-1,MetaMessage('set_tempo',tempo=bpm2tempo(195)))]
 for k,(__,a) in KEYS.items():
  conductor.append(((k-1)*bt,0,MetaMessage('key_signature',key={-3:'Cm',-5:'Bbm',4:'C#m',-1:'Dm'}[a])))
 for k,(c,d) in MARKS.items():conductor.append(((k-1)*bt,1,MetaMessage('marker',text=c+' - '+d)))
 save_track('Observatory - Camellia',conductor)
 for ch,part in enumerate(parts):
  ev=[]
  def add(t,rank,typ,**kw):ev.append((t,rank,Message(typ,channel=ch,**kw)))
  add(0,-4,'program_change',program=40 if part=='V' else 0)
  add(0,-3,'control_change',control=7,value=[96,99,97][ch])
  add(0,-2,'control_change',control=10,value=[57,73,68][ch])
  add(0,-1,'control_change',control=91,value=30)
  has_tie=False;slur=False
  for b in B:
   t0=(b.no-1)*bt
   if part=='V' and b.no in VINS:
    add(t0,1,'program_change',program=45 if b.no==28 else 40)
    ev.append((t0,1,MetaMessage('text',text=VINS[b.no])))
   if part!='V' and b.ped>=.46:
    for phase in [0,12]:
     d=min(12,7.5+4.5*b.ped)
     add(t0+phase*u+u//2,1,'control_change',control=64,value=min(112,round(52+b.ped*60)))
     add(t0+round((phase+d)*u)-12,1,'control_change',control=64,value=0)
   for e in getattr(b,part):
    tick=t0+e.u*u
    if e.rest:assert not has_tie;continue
    if '(' in e.code:slur=True
    if ')' in e.code:slur=False
    if not has_tie:
     for i,n in enumerate(e.n):
      v=e.vel-(4 if len(e.n)==2 and i==0 else 0)
      if part=='V' and 28<=b.no<=35:v+=3
      add(tick,2,'note_on',note=n,velocity=max(25,min(119,v)))
    has_tie='~' in e.code
    if not has_tie:
     stacc='.' in e.code
     dur=e.d*u
     if stacc:dur=round(.53*dur)
     elif part=='V' and 28<=b.no<=35:dur=round(.76*dur)
     elif (part!='V' or not slur) and b.no!=164:dur-=min(42,int(.05*dur))
     for n in e.n:add(tick+dur,0,'note_off',note=n,velocity=0)
  assert not has_tie and not slur
  save_track(['Violin','Piano - RH','Piano - LH'][ch],ev)
 f.save(out/'Observatory-Duo.mid')
 print('MIDI seconds',f.length)
def child(h,name,content=None,**at):
 c=ET.SubElement(h,name,{k.replace('_','-'):str(v) for k,v in at.items()})
 if content is not None:c.text=str(content)
 return c
def one_direction(measure,tag,txt=None,where='above',staff=1,play=None,**attrs):
 d=child(measure,'direction',placement=where)
 dt=child(d,'direction-type')
 if tag=='dyn':child(child(dt,'dynamics'),txt)
 elif tag=='tempo':
  tempo=child(dt,'metronome',parentheses='no')
  child(tempo,'beat-unit','quarter');child(tempo,'per-minute','195')
 else:child(dt,tag,txt,**attrs)
 if staff:child(d,'staff',staff)
 if play:child(d,'sound',**play)
def beam_groups(lst):
 beams={}
 groups=defaultdict(list)
 # Beam each consecutive string of eighth notes within a half bar.
 for j,s in enumerate(lst):
  if not s['rest'] and s['d']==3:groups[s['u']//12].append(j)
 for ids in groups.values():
  for j in ids:
   a=j-1 in ids;b=j+1 in ids
   if a or b:beams[j]='continue' if a and b else 'end' if a else 'begin'
 return beams
def element_notes(measure,seg,part,idx,beam):
 u=seg['u'];staff=2 if part=='L' else 1
 tie=(['stop'] if seg['tie_in'] else [])+(['start'] if seg['tie_out'] else [])
 f=fing(part,idx,seg)
 for j,name in enumerate(seg['names'] or [None]):
  note=child(measure,'note')
  if j>0:child(note,'chord')
  if name:
   p=child(note,'pitch')
   child(p,'step',name[0])
   if len(name)==3:child(p,'alter',{'#':1,'b':-1}[name[1]])
   child(p,'octave',name[-1])
  else:child(note,'rest',**({'measure':'yes'} if seg['mmrest'] else {}))
  child(note,'duration',seg['d']*8)
  for x in tie:child(note,'tie',type=x)
  child(note,'voice',staff)
  if not seg['mmrest']:
   child(note,'type',{3:'eighth',4:'quarter',6:'quarter',9:'quarter',12:'half',18:'half',24:'whole'}[seg['d']])
   if seg['d'] in (9,18):child(note,'dot')
  if seg['tuple']:
   tm=child(note,'time-modification')
   child(tm,'actual-notes',3);child(tm,'normal-notes',2)
   child(tm,'normal-type','quarter')
  if part!='V':child(note,'staff',staff)
  if not j and beam:child(note,'beam',beam,number='1')
  if tie or (not j and (f is not None or any(seg[k] for k in ['tu_start','tu_end','sl','sr','accent','staccato','fermata']))):
   ann=child(note,'notations')
   for x in tie:child(ann,'tied',type=x)
   if j:continue
   if seg['sr']:child(ann,'slur',type='stop',number=1)
   if seg['sl']:child(ann,'slur',type='start',number=1)
   if seg['tu_start']:child(ann,'tuplet',type='start',number=1,bracket='yes',show_number='actual')
   if seg['tu_end']:child(ann,'tuplet',type='stop',number=1)
   if f is not None:child(child(ann,'technical'),'fingering',f,placement='below' if part=='L' else 'above')
   if seg['accent'] or seg['staccato']:
    arts=child(ann,'articulations')
    if seg['accent']:child(arts,'accent')
    if seg['staccato']:child(arts,'staccato')
   if seg['fermata']:child(ann,'fermata',type='upright')
def make_xml():
 root=ET.Element('score-partwise',version="4.0")
 child(child(root,'work'),'work-title','Observatory')
 child(root,'movement-title','Observatory')
 idn=child(root,'identification')
 child(idn,'creator','Camellia (かめりあ)',type='composer')
 enc=child(idn,'encoding');child(enc,'software','Observatory · Violin & Piano')
 for att in ('new-system','new-page'):child(enc,'supports',type='yes',element='print',attribute=att,value='yes')
 defs=child(root,'defaults');sc=child(defs,'scaling')
 child(sc,'millimeters','6.5');child(sc,'tenths','40')
 paper=child(defs,'page-layout')
 child(paper,'page-height','1827.69');child(paper,'page-width','1292.31')
 m=child(paper,'page-margins',type='both')
 for edge,w in [('left',86),('right',86),('top',68),('bottom',72)]:child(m,edge+'-margin',w)
 for typ,txt,size,x,y,align in [('title','Observatory',24,646,1732,'center'),('subtitle','Violin & Piano',11,646,1688,'center'),('composer','Camellia (かめりあ)',11,1206,1662,'right')]:
  cred=child(root,'credit',page=1);child(cred,'credit-type',typ);child(cred,'credit-words',txt,font_size=size,default_x=x,default_y=y,justify=align,valign='top')
 pl=child(root,'part-list')
 for n,name,abb,sound,prog,pan in [(1,'Violin','Vln.','strings.violin',41,-11),(2,'Piano','Pno.','keyboard.piano.grand',1,10)]:
  pid='P'+str(n);iid=pid+'-I1';part=child(pl,'score-part',id=pid)
  child(part,'part-name',name);child(part,'part-abbreviation',abb)
  ins=child(part,'score-instrument',id=iid);child(ins,'instrument-name',name);child(ins,'instrument-sound',sound)
  midi=child(part,'midi-instrument',id=iid);child(midi,'midi-channel',n);child(midi,'midi-program',prog);child(midi,'volume','80');child(midi,'pan',pan)
 material={p:{b.no:a for b,a in notation(B,p)} for p in parts}
 wedge={p:wedge_positions(B,p) for p in parts}
 for pnum,voices in [(1,'V'),(2,'RL')]:
  part=child(root,'part',id='P'+str(pnum))
  v=pnum==1;staff=None if v else 1
  for b in B:
   k=b.no;meas=child(part,'measure',number=k)
   if k in SB:child(meas,'print',**({'new_page':'yes'} if k in PB else {'new_system':'yes'}))
   if k in KEYS:
    att=child(meas,'attributes')
    if k==1:child(att,'divisions','48')
    key=child(att,'key');child(key,'fifths',KEYS[k][1]);child(key,'mode','minor')
    if k==1:
     timesig=child(att,'time');child(timesig,'beats','4');child(timesig,'beat-type','4')
     if not v:child(att,'staves',2)
     for j,p in enumerate(voices):
      clef=child(att,'clef',**({} if v else {'number':j+1}));child(clef,'sign','F' if p=='L' else 'G');child(clef,'line',4 if p=='L' else 2)
   if v and k==1:one_direction(meas,'tempo',staff=None,play={'tempo':'195'})
   if v and k in MARKS:
    c,desc=MARKS[k]
    one_direction(meas,'rehearsal',c,staff=None,font_weight='bold',enclosure='square')
    one_direction(meas,'words',desc,staff=None,font_style='italic',relative_x='33')
   inst=(VINS.get(k) or WORDS_V.get(k)) if v else WORDS_P.get(k)
   if inst:one_direction(meas,'words',inst,staff=staff,font_style='italic',play=({'pizzicato':'yes' if k==28 else 'no'} if v and k in VINS else None))
   for p in voices:
    if p=='L':child(child(meas,'backup'),'duration',24*8)
    ss=material[p][k];beams=beam_groups(ss)
    for j,s in enumerate(ss):
     ispos=(k,s['u']//3)
     if v and ispos in POSITIONS and not s['rest'] and not s['tie_in']:
      one_direction(meas,'words',POSITIONS[ispos],staff=None,font_style='italic')
     hp=wedge[p].get((k,s['u']))
     if hp:one_direction(meas,'wedge',where='below',staff=staff,type={'!':'stop','<':'crescendo','>':'diminuendo'}[hp],number=1)
     if s['dyn']:one_direction(meas,'dyn',s['dyn'],where='below',staff=staff)
     element_notes(meas,s,p,k,beams.get(j))
   if k in DB or k==len(B):child(child(meas,'barline',location='right'),'bar-style','light-heavy' if k==len(B) else 'light-light')
 fn=out/'Observatory-Duo.musicxml'
 tree=ET.ElementTree(root)
 tree.write(fn,encoding='UTF-8',pretty_print=True,xml_declaration=True,doctype='<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 4.0 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">')
 schema=Path('tools/xsd/musicxml.xsd')
 xs=ET.XMLSchema(ET.fromstring(schema.read_bytes().replace(b'http://www.musicxml.org/xsd/',b''),base_url=schema.resolve().as_uri()))
 xs.assertValid(ET.parse(fn))
 print('valid XML',fn.stat().st_size,'bytes')
if __name__=='__main__':
 compose();make_midi();make_xml()
