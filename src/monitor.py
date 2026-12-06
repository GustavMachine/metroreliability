"""Candidate state-conditioned monitoring; fit only on reviewed historical baseline."""
import numpy as np
import pandas as pd

class Monitor:
    def __init__(self, features, min_samples=30, ridge=.1):
        if not features or len(set(features))!=len(features) or min_samples<2 or not 0<ridge<=1: raise ValueError('Invalid configuration')
        self.features=list(features); self.min_samples=min_samples; self.ridge=ridge; self.models={}
    def fit(self, frame, cutoff):
        t=pd.to_datetime(frame.timestamp); cutoff=pd.Timestamp(cutoff)
        if t.isna().any() or (t>=cutoff).any(): raise ValueError('Baseline must strictly precede cutoff')
        self.models={}; self.cutoff=cutoff
        for state,g in frame.groupby('state'):
            if state not in ('OFF','LOADED','UNLOADED'): continue
            x=g[self.features].to_numpy(float); x=x[np.isfinite(x).all(axis=1)]
            if len(x)<max(self.min_samples,len(self.features)+1): continue
            center=np.median(x,axis=0); scale=1.4826*np.median(abs(x-center),axis=0)
            keep=scale>0
            if not keep.any(): continue
            z=(x[:,keep]-center[keep])/scale[keep]; cov=np.atleast_2d(np.cov(np.clip(z,-8,8),rowvar=False)); cov=(1-self.ridge)*cov+self.ridge*np.eye(keep.sum())
            self.models[state]=(center[keep],scale[keep],keep,np.linalg.inv(cov))
        return self
    def score(self, frame):
        if not hasattr(self,'cutoff'): raise ValueError('Fit first')
        t=pd.to_datetime(frame.timestamp)
        if t.isna().any() or (t<self.cutoff).any(): raise ValueError('Scoring must follow baseline')
        out=pd.DataFrame(index=frame.index,columns=['robust_max','distance','top_feature','status']); out['status']='UNSCORABLE'
        for state,(center,scale,keep,precision) in self.models.items():
            mask=frame.state.eq(state); x=frame.loc[mask,self.features].to_numpy(float)[:,keep]; valid=np.isfinite(x).all(axis=1); idx=frame.index[mask][valid]; z=(x[valid]-center)/scale
            if not len(z): continue
            out.loc[idx,'robust_max']=abs(z).max(axis=1); out.loc[idx,'distance']=np.sqrt(np.maximum(0,np.einsum('ij,jk,ik->i',z,precision,z))); out.loc[idx,'top_feature']=np.array(self.features)[keep][abs(z).argmax(axis=1)]; out.loc[idx,'status']='SCORED'
        return out

def chronological_masks(frame, train_end, calibration_end):
    t=pd.to_datetime(frame.timestamp); a,b=pd.Timestamp(train_end),pd.Timestamp(calibration_end)
    if a>=b or t.isna().any(): raise ValueError('Invalid split')
    return t<a,(t>=a)&(t<b),t>=b
