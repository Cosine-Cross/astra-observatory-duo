from dataclasses import dataclass, replace
import numpy as np,re
from math import *
from collections import defaultdict
TICK=1/13
SHIFT=-.00275
DUR=210.90678
def sec(t):return t*TICK+SHIFT
def number(v):
 if isinstance(v,(int,float,np.integer)):return int(v)
 return (int(v[-1])+1)*12+[0,2,4,5,7,9,11]['CDEFGAB'.index(v[0].upper())]+v.count('#')-v.count('b')
def nm(n):
 n=int(n)
 return 'C Db D Eb E F Gb G Ab A Bb B'.split()[n%12]+str(n//12-1)
@dataclass
class Note:
 part:str
 t:float
 n:int
 d:float
 v:float
 art:str=''
 balance:float=1.
 timing:float=0.
