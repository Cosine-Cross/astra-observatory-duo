from edit_export import *
import mido, music21 as m21, numpy as np
from collections import Counter
from itertools import chain
def verify():
 compose()
 src={p:[] for p in parts}
 for part in parts:
  tie=False
  for b in B:
   for e in getattr(b,part):
    time=(b.no-1)*24+e.u
    if tie:
     for j in range(len(e.n)):
      src[part][-1-j][2]+=e.d
    else:
     for n in e.n:src[part].append([time,n,e.d])
    tie='~' in e.code
 xml=m21.converter.parse(str(out/'Observatory-Duo.musicxml'),forceSource=True)
 for part,x in zip(parts,xml.parts):
  assert len(x.getElementsByClass('Measure'))==164
  assert x.duration.quarterLength==656
  notes=[]
  for measure in x.getElementsByClass('Measure'):
   assert measure.duration.quarterLength==4
   for n in measure.recurse().notes:
    off=int(n.getOffsetInHierarchy(x)*6);du=int(n.duration.quarterLength*6)
    if n.tie and n.tie.type!='start':
     for j in range(len(n.pitches)):
      assert notes[-j-1][1]==n.pitches[-j-1].midi
      notes[-j-1][2]+=du
    else:
     for pt in n.pitches:notes.append([off,pt.midi,du])
  assert sorted(notes)==sorted(src[part]),(part,len(notes),len(src[part]))
  print('MusicXML',part,'OK',len(notes),'pitches, onsets, durations')
 midi=mido.MidiFile(out/'Observatory-Duo.mid')
 assert len(midi.tracks)==4
 allp=Counter()
 for part,t in zip(parts,midi.tracks[1:]):
  ons={};t0=0;ns=[];mx=0;sustain=False
  timeunit=midi.ticks_per_beat//6
  for m in t:
   t0+=m.time
   if m.type=='note_on' and m.velocity>0:
    assert t0%timeunit==0 and m.note not in ons
    ns.append([t0//timeunit,m.note]);ons[m.note]=t0
    if part!='V':allp[t0]+=1
   elif m.type=='note_off' or m.type=='note_on':
    assert m.note in ons and ons.pop(m.note)<t0
    if part!='V':allp[t0]-=1
   elif m.type=='control_change' and m.control==64:sustain=m.value>=64
   mx=max(mx,len(ons))
  assert t0==midi.ticks_per_beat*656 and not ons and not sustain and mx=={'R':2,'L':1,'V':1}[part]
  assert sorted(ns)==sorted([q[:2] for q in src[part]])
  print('MIDI',part,'OK',len(ns),'pitches and onsets, max polyphony',mx)
 assert max(np.cumsum([allp[t] for t in sorted(allp)]))==3
 # Also check the physical key-down overlap in the written version on each subdivision.
 piano=Counter()
 for key in ['L','R']:
  for off,n,d in src[key]:
   for u in range(off,off+d):piano[u]+=1
 print('Polyphony on keyboard incl. written holds',max(piano.values()))
 assert max(piano.values())==3
 print('TOTAL',sum(len(v) for v in src.values()))
if __name__=='__main__':verify()
