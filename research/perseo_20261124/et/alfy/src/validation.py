import numpy as np
from .data import C

def folds(h,days):
    length=max(1,C['refit']//h)
    test=np.arange(C['first_test'],days-h-1,h)
    train=np.arange(C['first_train'],days-h-1,h)
    for j in range(0,len(test),length):
        block=test[j:j+length]
        fit=train[train+1+h+h<block[0]]
        if (len(fit)<2 or np.diff(fit).min()<h or fit[-1]+1+h+h>=block[0]):
            raise ValueError('purge/embargo')
        yield fit,block
