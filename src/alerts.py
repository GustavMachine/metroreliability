"""Causal persistence gate; no default industrial alarm thresholds."""
import math

def persistence(samples, threshold, persistence_s, max_gap_s):
    if not all(math.isfinite(v) for v in (threshold,persistence_s,max_gap_s)) or persistence_s<0 or max_gap_s<=0: raise ValueError('Invalid policy')
    start=previous=None; segment=None; active=False; events=[]
    for t,s,score in samples:
        if not math.isfinite(t) or (previous is not None and t<=previous): raise ValueError('Timestamps must strictly increase')
        if previous is None or s!=segment or t-previous>max_gap_s or not math.isfinite(score) or score<threshold:
            start=None; active=False
        if math.isfinite(score) and score>=threshold:
            if start is None: start=t
            if not active and t-start>=persistence_s:
                events.append({'time_s':t,'segment':s,'onset_s':start,'score':score}); active=True
        previous=t; segment=s
    return events


def durations(samples, threshold, persistence_s, max_gap_s):
    """Observed active duration lower bound; no extrapolation across gaps."""
    samples=list(samples)
    alarms=persistence(samples,threshold,persistence_s,max_gap_s)
    by_time={a['time_s']:dict(a,observed_duration_s=0.,right_censored=True) for a in alarms}
    active=None; prev=None
    for t,s,v in samples:
        continuous=prev is not None and s==prev[1] and t-prev[0]<=max_gap_s
        if active is not None:
            if not continuous or not math.isfinite(v): active=None
            elif v<threshold:
                active['right_censored']=False; active=None
            else: active['observed_duration_s']+=t-prev[0]
        if t in by_time: active=by_time[t]
        prev=(t,s,v)
    return list(by_time.values())
