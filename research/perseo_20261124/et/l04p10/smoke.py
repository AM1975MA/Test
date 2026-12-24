"""Known synthetic cases for the two denominators and missing AUC months."""
import score10 as s
import numpy as np
x=np.arange(34);s.month=np.repeat(x,9);s.y=np.tile([0,1,2],102);s.names=['P10','Shuffle','Init','S147','S347','P9','Fixed9'];s.prob=np.ones((306,7,3))/3;s.label=np.tile(s.y[:,None],(1,7))
s.g='cat';s.m='synthetic';s.periods={};s.q={'dates':np.arange(55)};s.starts=np.arange(35)*9;s.bands=[];s.summary=[];s.conf=[];s.monthly=[];s.keys='nn nc np cn cc cp pn pc pp'.split()
s.calc(s.y>=0,90);assert s.summary[0]['BA']==1 and s.summary[0]['signAUC']==.5
s.prob[:]=np.eye(3)[s.y,None]*.7+.1
s.y[:9]=1;s.label[:,0]=2-s.y;s.summary.clear()
s.calc(s.y>=0,90);a=s.summary[0]
assert a['signMonths']==33 and a['signAUC']==1 and a['signedRecall']==0 and abs(a['opposite']-1)<1e-10
print('Synthetic checks OK')
