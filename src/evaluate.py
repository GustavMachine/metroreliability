"""Episode-level evaluation on a common, explicitly observed time axis (seconds).
No assumption that unreported failures are absent. Intervals are half-open.
"""
import math
from src.alerts import persistence


def evaluate(samples, events, threshold, persistence_s, max_gap_s, lead_s):
    samples=list(samples); events=sorted(events,key=lambda e:e['start'])
    if not math.isfinite(lead_s) or lead_s<0: raise ValueError('Invalid lead window')
    ids=set(); previous_end=-math.inf
    for e in events:
        a,b=e['start'],e['end']
        if not all(map(math.isfinite,(a,b))) or a>=b or a-lead_s<previous_end or e['id'] in ids:
            raise ValueError('Invalid or overlapping episode windows')
        ids.add(e['id']); previous_end=b
    alarms=persistence(samples,threshold,persistence_s,max_gap_s)
    intervals=[(a[0],b[0]) for a,b in zip(samples,samples[1:]) if a[1]==b[1] and 0<b[0]-a[0]<=max_gap_s and math.isfinite(a[2]) and math.isfinite(b[2])]
    def overlap(a,b,c,d): return max(0,min(b,d)-max(a,c))
    def coverage(c,d): return sum(overlap(a,b,c,d) for a,b in intervals)
    exposure=sum(b-a for a,b in intervals)
    results=[]; matched=set()
    for e in events:
        a,b=e['start'],e['end']; hits=[(i,x) for i,x in enumerate(alarms) if a-lead_s<=x['time_s']<b]
        matched.update(i for i,x in hits)
        first=hits[0][1]['time_s'] if hits else None
        cov=coverage(a-lead_s,b); full=math.isclose(cov,b-a+lead_s,rel_tol=0,abs_tol=1e-6)
        results.append(dict(id=e['id'],first_alert_s=first,lead_s=None if first is None else a-first,coverage_fraction=cov/(b-a+lead_s),status=('detected' if hits else 'missed' if full else 'insufficient_coverage')))
    outside=exposure-sum(coverage(e['start']-lead_s,e['end']) for e in events)
    unmatched=len(alarms)-len(matched)
    return dict(episodes=results,alerts=alarms,observed_hours=exposure/3600,outside_hours=max(0,outside)/3600,unmatched_alerts=unmatched,unmatched_per_hour=unmatched*3600/outside if outside>0 else None)


def hypothetical_cost(report, inspection_cost, missed_event_cost):
    if any(not math.isfinite(x) or x<0 for x in (inspection_cost,missed_event_cost)): raise ValueError('Invalid hypothetical costs')
    if any(e['status']=='insufficient_coverage' for e in report['episodes']): return None
    return len(report['alerts'])*inspection_cost+sum(e['status']=='missed' for e in report['episodes'])*missed_event_cost
