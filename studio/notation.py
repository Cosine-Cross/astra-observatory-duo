from duo import *
from pathlib import Path
from collections import defaultdict
from fractions import Fraction
KEYS={1:('c',-3),44:('bf',-5),60:('c',-3),96:('cs',4),130:('d',-1)}
MARKS={1:('A','Cantabile'),16:('B','Leggiero'),28:('C','Ritmico'),44:('D','Espressivo'),60:('E','Dolce'),68:('F','Con moto'),78:('G','Sospeso'),96:('H','Deciso'),112:('I','Delicato'),122:('J','Con slancio'),130:('K','Brillante'),137:('L','Con fuoco'),153:('M','Energico'),159:('N','Smorzando')}
DYNAMICS={1:'mp',5:'mf',9:'mp',12:'mf',16:'p',20:'mp',24:'mf',27:'p',28:'mf',36:'f',44:'f',52:'f',58:'ff',60:'p',68:'mf',74:'mp',78:'p',82:'mf',88:'f',92:'p',94:'mf',95:'p',96:'f',104:'f',111:'mp',112:'p',116:'mp',119:'mf',121:'mp',122:'f',130:'f',136:'mp',137:'f',145:'f',153:'f',157:'ff',159:'mp',160:'mf',161:'mp',162:'p',164:'pp'}
VINS={28:'pizz.',36:'arco'}
WORDS_V={1:'',16:'',60:'sul tasto',68:'ord.',122:'',159:''}
WORDS_P={1:'poco ped.',28:'secco',44:'poco ped.',60:'con ped.',96:'poco ped.',112:'con ped.',153:'marcato',161:'lasciare vibrare'}
# beginnings and ends: four bars to a line where figures are busy
BREAKS={
 'score':[[4,8,12,15],[19,23,27,31,35],[39,43,49,54,59],[63,67,72,77,81],[86,91,95,99,103],[107,111,115,121,125],[129,133,137,141,145],[149,152,156,160,164]],
 'violin':[[6,12,15,21,27,33,39,45,52,59],[65,71,77,83,89,95,100,105,111,117],[121,126,131,136,142,147,152,156,160,164]],
 'piano':[[4,8,12,15,21,27],[32,37,43,48,53,59],[63,67,72,77,81,86],[91,95,99,103,107,111],[116,121,125,129,133,137],[142,147,152,156,160,164]]}
# exact engraving subdivisions in units of one triplet sixteenth
def segments(e):
 if e.d in [4,2]:return [(e.d,e.u)]
 k=e.u//3;rem=e.d//3;out=[]
 while rem>0:
  if rem==8 and k==0:q=8
  elif rem==6 and k in (0,2) and not e.rest:q=6
  else:
   avail=min(rem,4-k%4)
   if avail>=4 and k%4==0:q=4
   elif avail==3 and not e.rest:q=3
   elif avail>=2 and k%2==0:q=2
   elif avail>=2 and rem==2 and not e.rest and k%4==1:q=2
   else:q=1
  out.append((q*3,k*3));rem-=q;k+=q
 return out
def notation(bars,part):
 sl=False;tie=False
 for b in bars:
  step=getattr(b,part)
  acc=[]
  for e in step:
   ss=segments(e)
   for j,(d,u) in enumerate(ss):
    first=j==0;last=j==len(ss)-1
    startslur=first and '(' in e.code
    endslur=last and ')' in e.code
    t_in=not e.rest and (tie if first else True)
    t_out=not e.rest and (not last or '~' in e.code)
    dc=(DYNAMICS.get(b.no) if part in ['V','R'] and not e.rest and first and not t_in and not any(not a['rest'] for a in acc) else None)
    acc.append(dict(d=d,u=u,rest=e.rest,names=e.names,tie_in=t_in,tie_out=t_out,
      sl=startslur,sr=endslur,staccato=first and '.' in e.code and not (part=='V' and 28<=b.no<=35),
      accent=first and '>' in e.code,tuple=d in [2,4],tu_start=d==4 and u%12==0,tu_end=d==4 and u%12==8,
      dyn=dc,mmrest=e.rest and d==24,fermata=(b.no==164 and part=='R' and u==18) or (b.no==164 and part in ('V','L') and d==24)))
   tie='~' in e.code
  assert sum(z['d'] for z in acc)==24
  yield b,acc
# Sparse fingerings, only on the first appearance of a passage. Indexed by attack position.
FINGER={
 (1,'R'):{2:1,3:2,4:5},
 (1,'L'):{0:5,1:1},
 (16,'R'):{1:1,2:5,3:4,5:2,6:5,7:3},
 (28,'R'):{1:1,2:5,3:4},
 (44,'R'):{0:2,1:1,2:2,3:4,5:5,6:3},
 (44,'L'):{0:5,3:1,5:5},
 (60,'R'):{0:1,1:2,2:3,3:5},
 (96,'R'):{0:1,1:2,2:3,3:5},
 (122,'R'):{0:2,1:1,2:2,3:3,4:5},
 (137,'R'):{0:1,1:2,2:5,3:4},
 (140,'V'):{0:3},
 (141,'V'):{0:1},
 (142,'V'):{4:3},
 (155,'V'):{6:3}
}
POSITIONS={(140,0):'III',(148,0):'III',(155,5):'III'}
# Hairpins end at a dynamic or an explicit release.
SWELLS={18:'<',23:'<',25:'>',32:'<',56:'<',59:'>',75:'<',80:'<',85:'<',90:'>',93:'<',116:'<',120:'>',126:'<',134:'>',155:'<',158:'>',161:'>',163:'>'}
STOPS={19,26,35,58,77,81,87,91,118,129,135,156,162}
def fing(part,barno,s):
 if s['rest'] or s['tie_in'] or s['u']%3:return None
 return FINGER.get((barno,part),{}).get(s['u']//3)
# Gradual change is shown once per phrase on the two melodic staves.
HAIRPINS = [
 (22,0,24,0,'<','RV'),(32,0,34,6,'<','RV'),(56,0,58,0,'<','RV'),
 (59,3,59,7,'>','R'), (59,5,59,7,'>','V'),(76,0,77,7,'<','R'),
 (80,2,82,0,'<','RV'),(89,0,91,6,'<','R'),(108,0,110,6,'<','RV'),
 (117,0,119,0,'<','RV'),(127,0,129,6,'<','RV'),(155,0,157,0,'<','RV'),(162,0,164,0,'>','R')]
def wedge_positions(bars,staff):
 idx=[(b.no,s['u']) for b,staffnotes in notation(bars,staff) for s in staffnotes if not s['rest']]
 rez={}
 for first,u,end,v,h,parts in HAIRPINS:
  if staff not in parts:continue
  startkey=next(k for k in idx if k>=(first,u*3))
  endkey=next(k for k in idx if k>=(end,v*3))
  assert startkey<endkey
  rez[startkey]=h;rez[endkey]='!'
 return rez
