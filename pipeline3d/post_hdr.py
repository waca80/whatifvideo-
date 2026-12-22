import math,sys,json,os
META=json.load(open('/home/claude/caf/meta.json'))
from script import LINES
ORDER=[k for k,_,_ in LINES]
GAP={k:0.06 for k in ORDER}; GAP.update({'c2':0.15,'d1':0.9,'d2':0.3,'v1':0.4,'e1':0.6,'e2':0.4})
LT={}; cur=0.1
for k in ORDER: cur+=GAP[k] if k!='h1' else 0; LT[k]=cur; cur+=META[k]['dur']
END=cur+1.3
def D(k): return META[k]['dur']
def FR(k,f): return LT[k]+D(k)*f
def clamp(x,a=0,b=1): return min(max(x,a),b)
def lerp(a,b,u): return a+(b-a)*u
def sm(x): x=clamp(x); return x*x*(3-2*x)
T_HURD=FR('b2',0.62); T_CHAIR=FR('b3',0.3); T_SPIN=FR('b3',0.55); T_SLIP=LT['c1']+0.45; T_LAND=FR('c4',0.62); T_HLAND=T_LAND-1.2
