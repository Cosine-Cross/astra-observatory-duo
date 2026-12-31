from math import sin, cos,pi
from score import number
import numpy as np
def touch(ev,bar,e):
 # Phrase the dynamic contours without moving the metric downbeats.
 b=bar.no;q=e.u/24
 v=ev.v
 if ev.part=='V':
  if 60<=b<=67 or 112<=b<=115 or b in (16,78,79,80,161):
   if ev.art not in ['spic','pizz']:ev.art='dolce' if not '(' in e.code and e.u==0 else ev.art
  # Scale the attack so the G string and A string speak with comparable force.
  ev.balance*=10**(np.interp(ev.n,[62,65,69,71,72,73,74,78,81,84],[-1.15,-.82,-.48,-.14,.68,.39,0,0,.3,-.18])/20)
  if b>=153 and b<159:ev.balance*=1.034
  if b in (20,21,22,23):ev.balance*=.94
  if ev.art=='pizz':ev.balance*=1.20
  if b in (6,8,12,14,15,36,38,40,42,59,69,70,86,96,103,116,159):ev.v+=3.25*sin(q*pi)
  if ev.d>=8 and not ('~' in e.code):ev.timing+=.003
  if b<=15:ev.timing+=.0025*sin(1.8*b-1.1+2*pi*q)
 else:
  if ev.part=='R':
   # Contour of the broken chords, piano replies at phrase ends.
   if b<=15:ev.v+=2.7*sin(pi*q)-1.5
   if b in [16,17,18,19,27,78,79,80,81,95,121] and q in (.125,.625):ev.v+=3.8
   if b in range(60,68):ev.balance*=.892
   if b in [61,63,65,67]:ev.v+=2*sin(2*pi*q)
   if b in [96,98,100,102,104,106,108,110]:ev.v-=1.2
   if 1<=b<=15 or b in [60,61,62,63,64,65,66,67,112,113,114,115]:
    ev.timing+=.0055*cos(pi*(q-.89))
   if 161<=b<=164 and ev.n>=60:
    ev.art='ring'
    if b==164:ev.d=29 if q==.75 else (13 if q==.5 else 7)
    elif b>=162:ev.d=10
  else:
   if 44<=b<=59 or 96<=b<=111 or 122<=b<=158:
    ev.balance*=1.05
    if e.u==0:ev.v+=1.8
   if b==163:ev.d=44
  # Relax into each cadence.
  if (b in [4,8,12,15,35,59,77,91,95,111,121,136,158] and q>.5):
   ev.timing+=.007*(q-.5)*2
  if b in (162,163,164):ev.timing+=.006*q*(b-160)
 ev.v=min(116,max(32,ev.v))
def shaping(bus,pace,SR,voice):
 # A slowly moving gain envelope follows the dynamic groups of the supplied performance.
 markers=[(1,-1.95),(4,-2.15),(6,-1.24),(8,-.7),(9,-1.7),(12,-1.04),(15,-.3),(16,-2.15),(19,-1.34),(23,-.64),(26,.12),(27,-1.21),(28,-.24),(35,-.52),(36,.13),(42,.18),(43,-.30),(44,.45),(49,.12),(51,-.1),(52,.37),(58,.95),(59.7,.84),(60,-2.82),(63,-2.58),(66,-2.41),(67,-2.5),(68,-1.15),(73,-.71),(74,-1.8),(77,.15),(78,-2.32),(81,-1),(82,.24),(88,.51),(91,.53),(92,-2.85),(94,-.56),(95,-1.7),(96,.79),(101,.10),(104,.51),(110,.56),(111,-2.01),(112,-2.8),(115,-1.64),(119,-.15),(120,.64),(121,-.85),(122,.78),(129,.1),(130,.82),(134,.55),(136,-.49),(137,.54),(143,.21),(145,.75),(152,.52),(153,.76),(158,.83),(159,-1.32),(160,-.01),(161,-3.5),(162,-5.21),(163,-6.5),(164,-7.11),(166,-7.45)]
 if voice=='v':
  markers=[(m,y+(.45 if 1<=m<=15 else .1)) for m,y in markers]
 for i in range(0,len(bus),120000):
  block=bus[i:i+120000]
  u=((i+np.arange(len(block)))/SR-.07417)*pace/240
  r=np.interp(u,*zip(*markers))
  block*=(10**(r/20.)).astype('f')[:,None]
 return bus
