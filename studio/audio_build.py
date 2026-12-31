from play import *
import duo
duo.compose()
if __name__=='__main__':
 import sys
 for tempo in map(int,sys.argv[1:]):
  prefix='duo%d'%tempo
  perform(B,tempo,prefix)
  mix(prefix,'analysis/'+prefix+'.wav')
