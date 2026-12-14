"""Compare individual constraints. Missing data is never a zero error."""
from collections import defaultdict
from statistics import mean


def evaluate(cfg, m, samples):
    losses={}
    flags=list(m['checks'])
    def add(label,value,limit):
        if label in losses:
            raise ValueError('Duplicate check '+label)
        losses[label]=value
        if value is None or value>limit:
            flags.append(label+(' missing' if value is None else f' {value:.3g} > {limit:g}'))
    errors=defaultdict(list)
    for name,at,target,actual,limit in samples:
        error=None if actual is None else abs(actual-target)
        errors[name].append(error)
        add(f'point/{name}/{at}',error,limit)
    for name,vals in errors.items():
        add('curve/'+name,None if None in vals else mean(vals),cfg['curves'][name][2])
    for k,target in cfg.get('boxes',{}).items():
        box=m['parts'].get(k,{}).get('box')
        for i,goal in enumerate(target):
            add(f'box/{k}/{i}',abs(goal-box[i]) if box else None,cfg.get('tolerance',10))
    for t in m.get('landmarks',[]):
        add('landmark/'+t['label'],None if t['delta'] is None else abs(t['delta']),t.get('tolerance',cfg.get('tolerance',10)))
    for k,limit in cfg.get('minimum',{}).items():
        v=m['parts'].get(k,{}).get('visible')
        add('occlusion/'+k,None if v is None else 1-v,1-limit)
    for k in cfg.get('silhouettes',{}):
        v=m['parts'].get(k,{}).get('iou')
        add('mask/'+k,None if v is None else 1-v,1-cfg.get('min_iou',.65))
    for mode in ('require','avoid'):
        for a,b in cfg.get(mode,[]):
            valid=a in m['parts'] and b in m['parts']
            add(f'{mode}/{a}/{b}',int((b in m['parts'][a]['contacts'])!=(mode=='require')) if valid else None,0)
    probes={p['label']:p for p in m.get('probes',[])}
    for name,allowed in cfg.get('probe_parts',{}).items():
        add('surface/'+name,int(probes[name]['part'] not in allowed),0)
    for name,a,b,lo,hi in cfg.get('relief_ranges',[]):
        x,y=[probes[k]['relief_px'] for k in (a,b)]
        add('relief/'+name,None if None in (x,y) else max(0,lo-x+y,x-y-hi),0)
    for section in m.get('sections',[]):
        name=section['label']
        if name in cfg.get('minimum_peak_contours',{}):
            peak=max((r['contours'] for r in section['rows'] if r['contours'] is not None),default=None)
            add('cuts/'+name,None if peak is None else max(0,cfg['minimum_peak_contours'][name]-peak),0)
    return losses,flags


def regressions(current, history, slack):
    changes=[]
    for key in set(current).union(*[set(h) for h in history]):
        valid=[h[key] for h in history if h.get(key) is not None]
        if not valid:
            continue
        best=min(valid)
        actual=current.get(key)
        tolerance=slack.get(key.split('/')[0],0)
        if actual is None or actual>best+tolerance+1e-9:
            changes.append(f'{key} best {best:.4g} now {actual}')
    return sorted(changes)
