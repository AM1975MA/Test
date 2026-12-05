"""Estimate a cluster-specific residual from mature months matched by family membership."""
from collections import Counter, deque
import numpy as np


class Storia:
    def __init__(self):
        self.months=deque(maxlen=36)

    def add(self, families, clusters, usable, features, errors):
        by_family={}
        records=[]
        for c in np.unique(clusters[usable]):
            members=np.flatnonzero(clusters==c)
            ids=members[usable[members] & np.isfinite(errors[members])]
            if len(ids)<3:
                continue
            keys=sorted(families[members])
            a=features[ids]-features[ids].mean(axis=0)
            b=errors[ids]-errors[ids].mean()
            gid=len(records)
            for family in keys:
                by_family[family]=gid
            records.append((len(keys),keys[0],a.T@a/len(ids),a.T@b/len(ids)))
        self.months.append((by_family,records))

    def predict(self,families,clusters,usable,features):
        correction=np.zeros(len(families)); histories=np.zeros(len(families),int)
        if len(self.months)<12:
            return correction,histories
        for c in np.unique(clusters[usable]):
            members=np.flatnonzero(clusters==c)
            ids=members[usable[members]]
            keys=families[members]
            gram=np.zeros((2,2));rhs=np.zeros(2);n=0
            for lookup,records in self.months:
                overlap=Counter(lookup[k] for k in keys if k in lookup)
                best=None
                for group,common in overlap.items():
                    size,first,g,r=records[group]
                    similarity=common/(size+len(keys)-common)
                    if similarity>=.5:
                        rank=(-similarity,first)
                        if best is None or rank<best[0]:
                            best=(rank,g,r)
                if best is not None:
                    gram+=best[1];rhs+=best[2];n+=1
            if n>=12:
                histories[ids]=n
                beta=np.linalg.solve(gram+.10*n*np.eye(2),rhs)
                correction[ids]=(features[ids]@beta)*n/(n+24)
        return correction,histories
