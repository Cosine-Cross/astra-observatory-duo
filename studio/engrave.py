from notation import *
import os,lilypond,subprocess,sys
root=Path('tmp/pdfs').resolve()
os.environ['XDG_CACHE_HOME']=str(Path('tools/fontcache').resolve())
os.environ['HOME']=str(Path('tools/lilyhome').resolve())
os.makedirs(os.environ['HOME'],exist_ok=True);os.makedirs(os.environ['XDG_CACHE_HOME'],exist_ok=True)
def lilyname(n):
 return n[0].lower()+n[1:-1].replace('#','s').replace('b','f')+("'"*max(0,int(n[-1])-3))+(","*max(0,3-int(n[-1])))
def noteduration(d):
 return {2:'8',3:'8',4:'4',6:'4',9:'4.',12:'2',18:'2.',24:'1'}[d]
def token(s):
 pitches=[lilyname(n) for n in s['names']]
 pitch=('R' if s['mmrest'] else 'r') if not pitches else (pitches[0] if len(pitches)==1 else '<'+' '.join(pitches)+'>')
 out=pitch+noteduration(s['d'])
 if s['staccato']:out+='-.'
 if s['accent']:out+='->'
 if s['sl']:out+='('
 if s['sr']:out+=')'
 if s['tie_out']:out+='~'
 if s['fermata']:out+=r'\fermata'
 if s['dyn']:out+='\\'+s['dyn']
 if s['tu_start']:out=r'\tuplet 3/2 { '+out
 if s['tu_end']:out+=' }'
 return out
def create_voice(part,bars,mode):
 p=part
 main='R' if mode=='piano' else 'V'
 breaks=BREAKS[mode];newpages={r[-1] for r in breaks};breakat={k for r in breaks for k in r}
 rows=[r"\clef "+('bass' if p=='L' else 'treble'), r"\numericTimeSignature \time 4/4"]
 rows.append(r'\set Staff.extraNatural = ##f')
 if p==main:
  rows.extend([r'\autoLineBreaksOff \autoPageBreaksOff'])
 wedges=wedge_positions(bars,part)
 for b,x in notation(bars,part):
  m=b.no;txt=''
  if m in KEYS:
   txt+=r'\key '+KEYS[m][0]+r' \minor '
  if p==main:
   if m in MARKS:
    letter,desc=MARKS[m]
    txt+=r'\mark \markup { \box \bold "'+letter+r'" \hspace #0.4 \fontsize #-1 \italic "'+desc+'" } '
  for k,s in enumerate(x):
   ev=token(s)
   hp=wedges.get((m,s['u']))
   if hp and not (hp=='!' and s['dyn']):ev+=chr(92)+hp
   finger=fing(part,m,s)
   if finger is not None:
    ev+=('^' if part!='L' else '_')+str(finger)
   if part=='V' and (m,s['u']//3) in POSITIONS and not s['rest'] and not s['tie_in']:
    ev+=r'^\markup { \small \italic "III" }'
   if k==0:
    ins=(VINS.get(m) or WORDS_V.get(m)) if p=='V' else WORDS_P.get(m) if p=='R' else None
    if ins:
     ev+=r'^\markup { \fontsize #-1 \italic "'+ins+'" }'
   txt+=ev+' '
  if m in [15,27,43,59,77,95,111,121,129,136,152,158]:txt+=r'\bar "||" '
  if m==len(bars):txt+=r'\bar "|." '
  txt+=' | '
  if p==main and m<len(bars):
   if m in newpages:txt+=r'\pageBreak'
   elif m in breakat:txt+=r'\break'
  rows.append(txt+' % '+str(m))
 return '\n'.join(rows)
def engrave(mode):
 compose()
 size={'score':16.8,'violin':18.1,'piano':17.6}[mode]
 staffspace={'score':11,'violin':12,'piano':13}[mode]
 header=r'''\version "2.24.3"
\language "english"
#(set-global-staff-size SIZEX)
#(set-default-paper-size "a4")
\header { tagline = ##f }
\paper {
  top-margin = 18\mm
  bottom-margin = 17\mm
  left-margin = 14.5\mm
  right-margin = 14.5\mm
  print-page-number = ##f
  indent = 12\mm
  short-indent = 0\mm
  ragged-right = ##f
  ragged-last = ##f
  ragged-bottom = ##f
  ragged-last-bottom = ##f
  top-system-spacing.basic-distance = #10
  top-system-spacing.minimum-distance = #7
  top-markup-spacing.basic-distance = #1
  markup-system-spacing.basic-distance = #14
  system-system-spacing.basic-distance = #15
  system-system-spacing.minimum-distance = #10
  system-system-spacing.padding = #1.8
  system-system-spacing.stretchability = #30
  last-bottom-spacing.basic-distance = #8
  last-bottom-spacing.minimum-distance = #5
  oddHeaderMarkup = ##f
  evenHeaderMarkup = ##f
  oddFooterMarkup = ##f
  evenFooterMarkup = ##f
}
\layout {
  \context {
   \Score
   \override BarNumber.font-size = #-1
   \override BarNumber.break-visibility = ##(#f #f #t)
   \override BarNumber.self-alignment-X = #RIGHT
   \override BarNumber.extra-offset = #'(-0.4 . 0.25)
   \override RehearsalMark.self-alignment-X = #LEFT
   \override RehearsalMark.padding = #1.5
   \override RehearsalMark.font-size = #0
   \override SpacingSpanner.common-shortest-duration = #(ly:make-moment 1/8)
   \override DynamicText.font-size = #-0.6
   \override Fingering.font-size = #-3
   \override Fingering.staff-padding = #0.6
   \override TextScript.staff-padding = #1.4
   \override TupletBracket.bracket-visibility = ##t
  }
  \context {
   \Staff
   \override VerticalAxisGroup.staff-staff-spacing.basic-distance = #STAFFSPACE
   \override VerticalAxisGroup.staff-staff-spacing.minimum-distance = #8.2
   \override VerticalAxisGroup.staff-staff-spacing.padding = #1.0
  }
  \context {
   \PianoStaff
   \override StaffGrouper.staff-staff-spacing.basic-distance = #11
   \override StaffGrouper.staff-staff-spacing.minimum-distance = #8.5
   \override StaffGrouper.staff-staff-spacing.padding = #1.0
  }
}
'''.replace('SIZEX',str(size)).replace('STAFFSPACE',str(staffspace))
 # reserve a precise title block for CJK and Roman display text and tempo
 header+=r'\markup { \vspace #'+str({'score':5.35,'piano':5.55,'violin':5.7}[mode])+' }\n'
 voice={p:create_voice(p,B,mode) for p in 'VRL'}
 score=r'\score { <<'+'\n'
 if mode!='piano':score+=r'\new Staff \with { instrumentName = \markup \italic "Vln." } {'+'\n'+voice['V']+'\n}\n'
 if mode!='violin':
  score+=r'\new PianoStaff \with { instrumentName = \markup \italic "Pno." } <<'+'\n'
  for p in 'RL':score+=r'\new Staff {'+'\n'+voice[p]+'\n}\n'
  score+='>>\n'
 score+='>> }\n'
 fname=root/(mode+'.ly')
 fname.write_text(header+score,encoding='utf-8')
 result=subprocess.run([str(lilypond.executable()),'-dno-point-and-click','-o',mode,fname.name],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (root/(mode+'.log')).write_bytes(result.stdout)
 print(mode,result.returncode,result.stdout.decode('utf-8')[:950],flush=True)
if __name__=='__main__':
 for s in sys.argv[1:] or ['score','violin','piano']:engrave(s)
