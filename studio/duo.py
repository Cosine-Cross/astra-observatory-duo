"""Observatory. Reduction for one violin & one piano.
1 bar=24 units; regular quavers 3, triplet crotchets 4. 195 bpm.
One explicit voice per hand. Always write sounding / written pitch.
"""
from dataclasses import dataclass
from collections import Counter
from fractions import Fraction
from math import *
import re
from score import number, nm, Note
@dataclass
class E:
 names:tuple
 n:tuple
 u:int
 d:int
 code:str
 vel:int
 @property
 def end(self):return self.u+self.d
 @property
 def rest(self):return not self.n
@dataclass
class Bar:
 no:int
 V:list
 R:list
 L:list
 ped:float
 info:str=''
 @property
 def j(self):return 1+16*self.no
def parse(txt,vel,part,barno):
 t=0;lst=[]
 for tok in txt.split():
  m=re.fullmatch(r'([>(.!]*)([A-G][b#]?[2-7](?:\+[A-G][b#]?[2-7])?|-)(?::([1-8tu]))?([~)!.]*)(?:/([+-]?\d+))?',tok)
  if not m: raise Exception((barno,part,tok))
  ps=tuple(m[2].split('+')) if m[2]!='-' else ()
  nums=tuple(number(p) for p in ps)
  code=m[1]+m[4]
  dur=m[3] or '1'
  d={'t':4,'u':2}.get(dur) or int(dur)*3
  expr=(int(m[5]) if m[5] else 0)+(5 if '>' in code else 0)
  if part=='V':
   expr+=(2 if t in [0,12] else (-2 if t%6 else 0))
   expr+=-1 if ')' in code else 0
  else:
   expr+=3 if t==0 else (1 if t in [6,12,18] else -2)
   if len(ps)==2:expr-=2
  lst.append(E(ps,nums,t,d,code,vel+expr));t+=d
 if t!=24:raise ValueError(f'bar {barno} {part} ({t}) {txt}')
 return lst
B=[]
def bar(v,r,l,dyn=75,ped=.4,comment='',vp=0,rp=0,lp=0):
 i=len(B)+1
 B.append(Bar(i,parse(v,dyn+4+vp,'V',i),parse(r,dyn-3+rp,'R',i),parse(l,dyn-2+lp,'L',i),ped,comment))
def trip(*s):
 return ' '.join(x+':t' for x in s)
def assertbar(j):
 assert 17+len(B)*16==j,(len(B)+1,17+len(B)*16,j)
rest='-:8'
def opening():
 # 1-15. Alternating hands carry the original arpeggio underneath one clean bowed line.
 for a in [0,3]:
  bar('C5:6 (Bb4 Ab4)','-:2 (D4 Eb4 Bb4 Eb4 D4:2)','C3 G3:3 -:3 G3',73+a,.85)
  bar('G4:6 (F4 Eb4)','-:2 (G3 Ab3 Eb4 Ab3 G3:2)','F3 C3:3 -:3 C3',70+a,.86)
  bar('D4:6 (D4 Eb4)','-:2 (Bb3 C4 G4 C4 Bb3:2)','Ab2 Eb3:3 -:3 Eb3',69+a,.88)
  if not a:
   bar('(F4:t Ab4:t G4:t) (D4:t Bb4:t F4:t)','-:2 (C4 D4) -:2 C4:2','Bb2 F3:3 F3 Bb3:2 F3',74,.56)
   bar('G4:5 (F4 Eb4 G4)','-:2 (Eb4 F4 C5 F4 Eb4:2)','Db3 Ab3:3 -:3 F3',73,.78)
   bar('(D5:t Eb5:t D5:t) (C5:t F4:t Bb4:t)','-:2 (D4 Eb4 Bb4 Eb4 D4:2)','C3 G3:3 -:3 Eb3',75,.73)
   bar('G4:2 (Ab4 Bb4 C5:2) (B4 C5)','-:2 (C4 D4 Eb4 D4 C4:2)','A2 E3:3 -:3 E3',77,.64)
   bar('F5:2 (E5 F5) >G5:4','-:2 F4 G4 -:2 B3 F4','D3 A3:3 Db3 Ab3:3',79,.56)
  else:
   bar('(F4:t Ab4:t G4:t) (D5:t Eb5:t D5:t)','-:2 (F3 B3 F4 B3 F3:2)','Bb2 D3:3 -:3 D3',77,.58)
   bar('C5:6 (Bb4 C5)','-:2 (Eb4 F4 C5 F4 Eb4:2)','Db3 Ab3:3 -:3 F3',77,.76)
   bar('(D5:t Eb5:t F5:t) (Bb4:t C5:t F5:t)','-:2 (D4 Eb4 Bb4 Eb4 D4:2)','C3 G3:3 -:3 Eb3',80,.60)
   bar('(Eb5:t D5:t Eb5:t) (F5:t B4:t F5:t)','-:2 C4 F4 -:2 B3 F4','A2 E3:3 Db3 Ab3:3',81,.45)
 assertbar(257)
def bells():
 # 16-27. Fold the music-box figure into a single hand. The quaver before the notes matters.
 a='- G4 Eb5 D5 - Eb4 Bb4 G4'
 b='- G4 Eb5 D5 - Eb4 Bb4 D5'
 c='- G4 Eb5 D5 - Eb5 D5 G4'
 bar('D5:8~',a,'C3:4 G3:4',68,.95,rp=3)
 bar('D5:4 -:4',b,'C3:4 -:4',63,.54,rp=4)
 bar(rest,a,'C3:4 G3:4',59,.53,rp=6)
 bar(rest,b,'G3:2 D3:2 G3:2 Bb3:2',63,.38,rp=5)
 for k in range(7):
  v=['C5:3 Bb4 Eb5:3 D5','C5:4 (Bb4:2 G4:2)','G4:2 Bb4:2 (Eb5:2 D5:2)','C5:2 Bb4:2 (G4:2 Bb4:2)',
     '(D5:2 Eb5:2) Bb4:2 G4:2','(F4:2 G4:2) Bb4:2 Eb5:2','D5:2 (Eb5 D5) (C5 Bb4 G4 F4)'][k]
  r=(a if k%2==0 else b) if k<4 else ['- G4 Bb4 D5 - Eb5 Bb4 G4','- G4 Bb4 D5 - Eb4 Bb4 D5','- G4 Bb4 D5 - Eb5 D5 G4'][k-4]
  l='C3:2 G3:2 C3:2 G3:2' if k<5 else 'C3:2 C3:2 G3:2 C3:2'
  bar(v,r,l,68+k*2,.34)
 bar(rest,c,rest,75,.05,rp=6)
 assertbar(449)
def rhythm():
 # 28-43. Short attacks, gaps on the beat, then exchange the two registers.
 for k in range(16):
  i=k%8;j=k%4
  root='C3' if i<4 else 'Ab2'
  follow=['Eb3','Bb2','Eb3','Eb3','D3','Eb3','Eb3','G3'][i]
  l=f'>{root}:3 -:2 {root}. - {follow}.' if j%2==0 else f'>{root}:3 -:2 {root}. {follow}:2'
  if j==3:l=f'>{root}:3 - C3 D3 Eb3 G3'
  # Single piano line, alternating with the violin. No octave doubles.
  if k<8:
   v=('C5:2' if i<4 else 'Eb5:2')+' -:3 .Eb5 .Bb4 '+('.C5' if j==1 else '.G4')
   r='- .G4 >Eb5 .D5 -:2 .Bb4 '+('.C5' if j==1 else '.G4')
   if j==3:
    v=('C5:2' if i<4 else 'Eb5:2')+' - D5 Eb5 D5 .Bb4 .G4'
    r='- .G4 >Eb5 .D5 C5 Bb4 G4 -'
  else:
   chord='C4+Eb4' if i<4 else 'C4+G4'
   v='>G4:2 .G5 .D5 - (Eb5 Bb4 '+('C5)' if j==1 else 'G4)')
   r=chord+':2 - .D4 - >Eb4 .Bb4 .G4'
   if j==3:
    v='>C5:2 .G5 (D5 C5 Bb4 D5 Bb4)'
    r=chord+':2 - D4 Eb4 G4 Bb4 G4'
  if k==7:v='Eb5:2 -:6'
  if k==15:
   v='Eb5:2 G5 - (Bb5:2 F5 Eb5)'
   r='- .G4 >Eb5 .D5 - Bb4 G4 F4'
   l='>Ab2:3 -:5'
  bar(v,r,l,80+(k//4)*2,.09 if j!=3 else .2,vp=0,rp=3,lp=3)
 assertbar(705)
def rise():
 # 44-59. B-flat minor. Hold one violin note across the moving piano.
 for k in range(16):
  j=k%8
  v=['>Bb4:8','(C5:8)','Db5:8','Ab5:8','F5:8~','F5:6 (Ab4 Bb4)','(Db5:2 F5:2) (Db5:2 Ab4:2)','(Db5:2 F5:2) (Eb5:2 C5:2)'][j]
  if k in (1,9):v='C5:8'
  if k==13:v='F5:6 (Gb5 Ab5)'
  if k==14:v='>Bb5:8~'
  if k==15:v='Bb5:5 (Ab5 Gb5 F5)'
  lead=['>Db4 F4 Ab4 C5 - >Db5 Ab4 F4','>Db4 F4 Ab4 C5 - >Db5 Eb5 Db5','>F4 Ab4 Bb4 C5 - >Db5 Ab4 F4','>Db4 F4 Ab4 C5 - >Db5 C5 Ab4']
  r=lead[j%4]
  if k>=8:
   r=['>Db4+F4:2 Bb4 C5 - >Db5 Ab4 F4','>Db4+F4:2 Ab4 C5 - >Db5 Eb5 Ab4','>Db4+F4:2 Bb4 C5 - >Db5 Ab4 F4','>Db4 F4 Ab4 C5 - >Db5 C5 Ab4'][j%4]
  if j==4:r='>Db4 F4 Bb4 C5 - >Db5 Ab4 F4'
  if j==5:r='>Db4 F4 Ab4 C5 - >Db5 Eb5 Ab4'
  if k==15:r='F4 Ab4 Bb4 Db5 Eb5 Db5 Bb4 Ab4'
  l=['>Bb2:3 F3:2 Bb2 Db3:2','>Bb2:3 F3:2 Eb3 Ab2:2','>Bb2:3 F3:2 Bb2 Db3:2','>Bb2:3 Db3 Ab2:2 Eb3:2','>Gb3:3 Db3:2 Gb3 F3:2','>Gb3:3 Db3:2 F3 Ab3:2','>Gb3:3 Db3:2 Gb3 Eb3:2','>Gb3:3 Db3 Ab2:2 Eb3:2'][j]
  if k==14:l='>Eb3:3 Bb3:2 Eb3 C3:2'
  if k==15:l='>Eb3:3 Bb3 Ab3:2 Gb3:2'
  bar(v,r,l,83+(3 if k>7 else 0),.32,vp=3,rp=3,lp=3)
 assertbar(961)

def reverie():
 # 60-67. Long notes and a quiet answer in the upper staff.
 arps=['Eb4 F4 Bb4 Eb5 Bb4 F4 Eb4 F4','D4 G4 A4 D5 A4 G4 D4 G4','C4 F4 G4 C5 G4 F4 C4 F4','D4 Eb4 Bb4 D5 Bb4 F4 D4 Eb4']
 def arp(i):return arps[i]
 bar('Eb5:8~',arp(0),'Gb3:4 Bb3:4',64,.74,vp=-1)
 bar('Eb5:4 (Ab5:2 Eb5 Db5)',arp(0),'F3:4 Ab3:4',63,.71)
 bar('C5:8~',arp(1),'A2:4 E3:4',63,.71)
 bar('C5:4 (Eb5:2 Ab4 G4)','C4 F4 G4 C5 G4 F4 G4 Ab4','Ab2:4 Eb3:4',64,.67)
 bar('(F4:3 Eb4 F4:2) (Eb4 F4)',arp(2),'Gb3:4 Db3:4',63,.76)
 bar('(Bb4:2 Ab4:2) Eb5:4',arp(2),'Bb2:4 F3:4',64,.67)
 bar('D5:8~',arp(3),'C3:4 G3:4',64,.65)
 bar('D5:6 -:2',arp(3),'C3:4 Bb3:2 G3:2',68,.58)
 assertbar(1089)
 # 68-77. Keep the off-beat melody in the violin, rhythm in the piano.
 bar('>C5:3 (G5 Ab5 G5:2 Ab5)','C4 Eb4 G4 Bb4 C5 Bb4 G4 Eb4','F3:3 C3 Ab3:4',77,.6)
 bar('G5:3 (F5 C5:2 F5 C5)','D4 F4 G4 Bb4 D5 Bb4 G4 F4','Eb3:3 Bb2 G3:4',76,.52)
 bar('Bb4:3 (F5 G5 F5:2 G5)','C4 Eb4 F4 Bb4 C5 Bb4 G4 F4','Db3:3 Ab2 F3:4',76,.52)
 bar('F5:3 (Eb5 Bb5:2 Eb5 Bb4)','C4 F4 G4 Bb4 C5 Bb4 G4 F4','C3:3 G3 Eb3:4',77,.47)
 bar('Ab4:3 Eb5:5~','C4 F4 Ab4 C5 Eb5 C5 Ab4 F4','Bb2:3 F3 Ab3:4',78,.55)
 bar('Eb5:3 (Db5 Eb5:2 Db5 Ab4)','C4 Eb4 G4 Bb4 C5 Bb4 G4 Eb4','Eb3:3 G3 Bb3:4',78,.54)
 for k in range(4):
  v=['(Gb4:4 Db5:2 Bb4:2)','(Gb4:4 Ab4:2 Bb4:2)','(Db5:4 C5:2 Bb4:2)','Gb4:4 -:4'][k]
  r='Bb3 C4 F4 Bb4 Db5 Bb4 F4 C4' if k<2 else 'Bb3 C4 F4 Bb4 Db5 C5 Bb4 F4'
  l=['Gb3:4 Db3:4','Gb3:2 Db3:2 Gb3:4','Gb3:2 Db3:2 Gb3:2 Db3:2','Gb3:2 Gb3:2 Gb3 Db3 Gb3 Db3'][k]
  bar(v,r,l,74+k*3,.31,vp=-2)
 assertbar(1249)
def bridge():
 # 78-81. Motif in the piano against a held response.
 bar('C5:8','- G4 Eb5 D5 - Eb4 Bb4 G4','C3:4 G3:4',62,.86,rp=6)
 bar('D5:8','- G4 Eb5 D5 - Eb4 Bb4 C5','C3:4 G3:4',63,.74,rp=6)
 bar('Eb5:4 (D5:2 Eb5:2)','- G4 Eb5 D5 - Eb4 Bb4 G4','C3:4 G3:4',66,.67,rp=5)
 bar('G4:2 (Bb4 D5) (F5:2 D5 Bb4)','- G4 Eb5 D5 - Eb4 D4 G4','C3:2 G3:2 Eb3:2 Bb2:2',70,.47,rp=3)
 assertbar(1313)
 # 82-91. Ten-bar link before the second break.
 bar('>G4:8','C4 G4 Eb5 D5 C5 Eb4 Bb4 G4','F3:3 C3 Ab3:2 G3:2',79,.52)
 bar('G4:2 (D5:5 C5)','Eb4 G4 Bb4 D5 - Eb4 Bb4 C5','Eb3:3 Bb2 G3:2 Bb3:2',79,.5)
 bar('C5:5 (F5 Eb5 C5)','F4 G4 Eb5 D5 C5 Eb4 Bb4 G4','Db3:3 Ab2 F3:2 Ab3:2',81,.51)
 bar('Bb4:6 (D5 Bb4)','Eb4 G4 Bb4 D5 - Eb4 Bb4 G4','C3:3 G3 Eb3:2 G3:2',80,.51)
 bar('Bb4:2 (Ab4:4 F4:2)','C4 F4 Ab4 C5 - Eb4 C4 F4','Bb2:3 F3 Ab3:2 F3:2',79,.48)
 bar('G4:6 (Bb4 B4)','C4 Eb4 Bb4 C5 - Eb4 Bb4 G4','Ab2:3 Eb3 G3:2 Eb3:2',82,.45)
 bar('>C5:6 (Ab5 F5)','Db4 F4 Ab4 C5 - Db5 Ab4 F4','Gb3:3 Db3 Ab2:2 Db3:2',82,.43)
 bar('(F5:3 Ab5) (Db5:2 Eb5 F5)','Db4 F4 Ab4 C5 Db5 C5 Ab4 F4','Gb3:2 Db3:2 Ab2:2 Db3:2',84,.37)
 bar('(G5:2 F5:2) (G5:2 Ab5:2)','Db4 F4 Ab4 C5 Db5 Eb5 Db5 Ab4','Gb3:2 Db3:2 Gb3:2 Db3:2',85,.3)
 bar('>C5:8~','F4 Ab4 Bb4 C5 Db5 C5 Ab4 F4','Gb3:2 Db3:2 Gb3:2 Db3:2',87,.22)
 assertbar(1473)
 bar('C5:2 -:6','-:2 G4 Bb4 - C5 F4 -','C3:4 -:4',58,.38)
 bar('-:4 (Eb5:2 G5:2)','- F4 G4 Eb4 Bb4 C5 G4 Eb4','F3:4 C3:4',65,.44)
 bar('(F5 G5:3) (Eb5:2 G5:2)','C4 Eb4 G4 C5 G4 Bb4 G4 Eb4','F3:2 C3:2 F3:2 C3:2',76,.33)
 bar(rest,'- G4 Eb5 D5 - Eb5 D5 G4',rest,77,.05)
 assertbar(1537)

def orbit():
 # 96-111. Sharps enter with the new tonal centre. Two light pulses alternate with the melody.
 pattern=[
 ('>G#5:4 (B4 G#5 D#5 E5)','C#4 E4 G#4 B4 - G#4 B4 G#4','A2:3 E3 - A2 E3:2'),
 ('(G#5:2 C#5:2) D#5 (F#5 G#5 E5)','C#5 B4 G#4 E4 - E4 G#4 B4','A2:3 E3 - A2 C#3:2'),
 ('>F#5:4 (B4:2 D#5 E5)','D#4 F#4 B4 D#5 - B4 G#4 F#4','G#2:3 D#3 - G#2 D#3:2'),
 ('(F#5:2 G#5 F#5) (D#5:2 C#5 D#5)','D#4 F#4 B4 D#5 - B4 G#4 F#4','G#2:3 D#3 - G#2 B2:2'),
 ('>G#5:3 (A5 G#5:2 F#5 C#5)','C#4 F#4 A4 C#5 - A4 G#4 F#4','F#3:3 C#3 - F#3 C#3:2'),
 ('(F#5:2 G#5:3) (C#5 F#5 E5)','C#4 F#4 A4 C#5 - B4 A4 F#4','F#3:3 C#3 - F#3 E3:2'),
 ('D#5:2 (G#5 C#5) E5:2 (D#5 E5)','E4 G#4 B4 C#5 - G#4 B4 G#4','C#3:3 G#3 - C#3 E3:2'),
 ('(E5:2 B4:2) (G#4 C#5:2 B4)','E4 G#4 B4 D#5 - C#5 B4 G#4','C#3:3 G#3 - C#3 G#3:2')]
 for i,(v,r,l) in enumerate(pattern):
  bar(v,r,l,84+i%2,.27,vp=1,rp=2,lp=4)
 for i,(v,r,l) in enumerate(pattern[:4]):
  v=['>D#5:2 (C#5 E5) (F#5:2 E5 C#5)','G#5:2 (E5 C#5:2) (G#5:2 F#5)','F#5:3 D#5 (G#5 F#5 D#5 C#5)','(F#5:2 E5 F#5) (D#5:2 B4 D#5)'][i]
  bar(v,r,l,87,.22,rp=2,lp=3)
 bar('>G#5:3 (A#4 C#5 E5 C#5 E5)','C#4 E4 A#4 C#5 - A#4 G#4 E4','A#2:3 E3 - A#2 E3:2',87,.25)
 bar('C#5:3 (F#5 E5:2 D#5 F#5)','C#4 E4 A#4 C#5 - A#4 C#5 A#4','A#2:3 E3 - A#2 C#3:2',88,.23)
 bar('C#5:3 F#5 (E5:2 D#5 C#5)','D#4 F#4 A#4 C#5 - A#4 F#4 D#4','D#3:3 A#3 - D#3 G#3:2',89,.21)
 bar('B#4:2 -:2 F#4:4','D#4+G#4:2 -:2 B#3+F#4:4','G#2:2 -:2 G#3:4',75,.65,vp=-2)
 assertbar(1793)
def night():
 # 112-121. The high answering figure stays close to the keys.
 bar('C#5:4 (B4:3 D#5)','E4:2 -:2 F#4 B4 F#4 B4','A2:4 E3:4',64,.9,rp=4)
 bar('G#5:2 (D#5:2 E5:2 D#5 B4)','D#5:2 C#5 G#4 - F#4 G#4 B4','A2:4 G#3:4',66,.73,rp=4)
 bar('F#5:8','D#5:2 B4 D#5 B4 G#4 B4 F#4','G#2:4 D#3:4',64,.88,rp=4)
 bar('G#5:2 F#5:2 (E5:3 D#5)','G#4 B4 F#4 B4 E4 G#4 B4 D#5','G#2:4 B2:2 D#3:2',67,.63,rp=4)
 bar('C#5 (D#5:2 E5) (G#5:2 E5 G#5)','C#5 G#4 E4 G#4 A#4 C#5 A#4 G#4','F#3:2 C#3:2 E3:2 F#3:2',70,.49)
 bar('>G#5:6 (C#5 G#5)','D#4 E4 G#4 A#4 C#5 A#4 G#4 E4','F#3:2 C#3:2 E3:2 F#3:2',73,.43)
 bar('C#5:6 (A#4 C#5)','D#4 F#4 A#4 C#5 A#4 F#4 A#4 C#5','D#3:2 A#3:2 D#3:2 F#3:2',76,.38)
 bar('D#5 (G#5:2 F#5) (B#4:2 D#5:2)','B#4 G#4 F#4 D#4 G#4 B#4 G#4 F#4','G#2:2 D#3:2 G#2:2 D#3:2',80,.29)
 bar('>G#5:3 (C#5 B#4:2 A4 G#4)','D#4 F#4 G#4 B#4 D#5 B#4 G#4 F#4','G#2 D#3 G#3 D#3 G#2 D#3 G#3 D#3',84,.19)
 bar(rest,'- G#4 B4 D#5 - B4 D#5 G#4',rest,75,.07,rp=5)
 assertbar(1953)
def peak():
 # 122-129. The two rising phrases meet on the key change.
 bar('>G#5:8','C#4 E4 G#4 B4 D#5 C#5 B4 G#4','C#3:3 G#3 E3:2 C#3:2',86,.49,vp=2)
 bar('A5 (G#5:5 A5 G#5)','C#4 E4 G#4 A4 C#5 A4 G#4 E4','F#3:3 C#3 F#3:2 E3:2',85,.5,vp=1)
 bar('B4:4 (C#5:2 G#5:2)','C#4 E4 G#4 B4 D#5 B4 G#4 E4','A2:3 E3 A2:2 C#3:2',84,.45)
 bar('(F#5 A5:2 G#5) (F#5:2 E5 C#5)','D#4 F#4 A4 B4 D#5 B4 A4 F#4','B2:3 F#3 B2:2 D#3:2',85,.47)
 bar('(C#5:2 G#5:2) (C#5:2 F#5 E5)','D4 F#4 G#4 C#5 - A4 G#4 F#4','D3:3 A3 D3:2 F#3:2',86,.46)
 bar('D#5 (E5 G#5:2) (C#5:2 G#5:2)','C#4 E4 G#4 B4 D#5 C#5 B4 G#4','C#3:3 G#3 C#3:2 E3:2',88,.4)
 bar('G#5 (D#5 E5:2) (C#5 E5:3)','C#4 E4 G#4 B4 C#5 B4 G#4 E4','A#2:3 E3 A2:2 E3:2',87,.41)
 bar('G5:2 (E5 B4 C#5:3 D5)','E4 G4 B4 C#5 B4 G4 E4 G4','E3:3 B3 A3:2 E3:2',88,.36)
 assertbar(2081)
 # 130-137. D minor. Bring the upper line down an octave for the sustained exchange.
 bar('>D5:6 (C5 Bb4)','D4 F4 A4 C5 D5 A4 F4 D4','D3:3 A3 D3:2 F3:2',88,.5,vp=2)
 bar('A4:6 (G4 A4)','D4 G4 A4 Bb4 D5 Bb4 A4 G4','G3:3 D3 G3:2 F3:2',85,.43)
 bar('E5 (D5:5 E5 F5)','D4 F4 A4 C5 D5 A4 F4 D4','Bb2:3 F3 Bb2:2 D3:2',85,.51)
 bar('(G5 Bb5 G5 E5) C5:4','E4 G4 A4 C5 D5 C5 A4 G4','C3:3 G3 C3:2 E3:2',86,.43)
 bar('D5 (Bb4 G4:2) D5:3 C5','D4 G4 Bb4 D5 Eb5 D5 Bb4 G4','Eb3:3 Bb2 Eb3:2 G3:2',85,.38)
 bar('E5 (A5:2 F5) A5:2 (D5 G5)','D4 F4 A4 C5 D5 C5 A4 F4','D3:3 A3 D3:2 F3:2',86,.38)
 bar('F5:2 -:2 G5:3 -','- A4 - F4 - C#5 -:2','A2:2 -:2 E3:2 -:2',78,.03,rp=4)
 bar('>E5:5 (D5 E5 A4)','F4 A4 D5 C5 - A4 C5 A4','D3:3 A3 D3:2 F3:2',87,.29)
 assertbar(2209)

def finale():
 # 138-152. The transposed answer to the earlier B-flat minor rise.
 for i in range(1,16):
  vs=['>D5:8','E5:8','F5:8','>C6:8','A5:8~','A5:4 (C6:2 D5:2)','C5:3 (G5:4 F5)','(G5 F5 D5 F5) (G5 F5 E5 C5)']
  v=vs[i%8]
  if i==5:v='A5:4 (C6:2 A5 F5)'
  if i==13:v='A5:4 (F5:2 G5:2)'
  if i==14:v='>D5:8'
  if i==15:v='(D5 E5 G5:2) (A5 G5 E5 C#5)'
  right=['>F4 A4 D5 C5 - A4 C5 A4','>F4 A4 D5 C5 - A4 C5 E4',
         '>F4 A4 C5 E4 - A4 C5 A4','>F4 A4 D5 C5 - A4 C5 A4',
         '>F4+Bb4:2 D5 C5 - F4 C5 A4','>F4 A4 D5 C5 - F4 C5 A4',
         '>F4 A4 D5 C5 - D5 C5 A4','>F4 A4 C5 D5 C5 A4 G4 E4']
  r=right[i%8]
  if i in [8,9,10]:r=['>F4+A4:2 D5 C5 - A4 C5 A4','>E4+A4:2 D5 C5 - A4 C5 E4','>F4+A4:2 C5 E4 - A4 C5 A4'][i-8]
  if i==13:r='G4 A4 D5 C5 - G4 C5 A4'
  if i==14:r='G4 Bb4 D5 C5 - G4 Bb4 G4'
  if i==15:r='F4 A4 D5 C5 A4 F4 E4 D4'
  l=['>D3:3 A3 D3:2 F3:2','>D3:3 A3 D3:2 C3:2','>D3:3 A3 D3:2 F3:2','>D3:3 A3 D3:2 C3:2',
     '>Bb2:3 F3 Bb2:2 F3:2','>Bb2:3 F3 Bb2:2 C3:2','>Bb2:3 F3 Bb2:2 G3:2','>Bb2:2 F3:2 C3:2 G3:2'][i%8]
  if i==13:l='G3:3 D3 G3:2 A3:2'
  if i==14:l='Eb3:3 Bb2 Eb3:2 G3:2'
  if i==15:l='D3:2 A3:2 D3:2 A3:2'
  bar(v,r,l,85+int(i>7)*2,.3,vp=2,rp=3,lp=4)
 assertbar(2449)
 # 153-158. Two instruments trade short runs instead of duplicating fast electronic notes.
 for i,(v,r,l) in enumerate([
  ('>A5:2 (D5 E5:2) (C5 A4 D5)','F4 A4 D5 C5 - A4 C5 A4','Bb2:2 F3:2 Bb2:2 F3:2'),
  ('(C5 D5 E5 F5) (A5:2 E5 G5)','F4+A4:2 - C5 A4 F4 E4 D4','A3:2 E3:2 A3:2 E3:2'),
  ('>D5:2 (G5 E5:2) (A5 C6 A5)','F4 A4 D5 C5 - A4 C5 A4','Bb2:2 F3:2 Bb2:2 F3:2'),
  ('(G5 A5 E5 F5) (E5:2 A5 F5)','F4+A4:2 - C5 A4 F4 E4 D4','A3:2 E3:2 A3:2 E3:2'),
  ('(G5 Bb5 A5 F5) (D5 F5 G5 Bb5)','G4 Bb4 D5 C5 - G4 A4 F4','G3:2 D3:2 F3:2 E3:2'),
  ('(A5 F5 D5 C5) (F5 A5 G5 D5)','Eb4 G4 Bb4 C5 D5 C5 Bb4 G4','Eb3:2 Bb2:2 Eb3:2 Bb2:2')]):
  bar(v,r,l,88+i,.2,rp=3,lp=4)
 assertbar(2545)
 bar('(G5 A5:2 C5) (F5:2 G5 Bb4)','- A4 F4 C5 - A4 Bb4 F4','D3:4 -:4',69,.47,rp=4)
 bar('A4:2 (G4:2 C5:2 G4 D5)','C4 F4 A4 C5 D5 C5 A4 -','G3:3 D3 Eb3:2 C3 -',79,.24,rp=4)
 assertbar(2577)
 bar('-:2 D5:6~','-:2 F4+A4:4 G4:2','-:2 Bb2:6~',72,.94,rp=3,lp=4)
 bar('D5:8','C5:2 A4:3 F4:3','Bb2:4 F3:4',60,.9,rp=2)
 bar(rest,'C5:2 A4:3 F4:3','Bb3:8~',51,.96,rp=4)
 bar(rest,'C5:2 A4:2 F4:2 A4:2','Bb3:8',42,.95,rp=4)
 assert len(B)==164

def compact(bars):
 # Respect the limited keyboard span through all the key changes.
 for bar_ in bars:
  for e in bar_.L:
   if e.n and e.n[0]<46:
    e.names=tuple(q[:-1]+'3' for q in e.names);e.n=tuple(n+12 for n in e.n)
  for e in bar_.R:
   if e.names==('E5',):
    e.names=('E4',);e.n=(64,)
def compose():
 B.clear()
 opening();bells();rhythm();rise();reverie();bridge();orbit();night();peak();finale()
 compact(B)
 return B
