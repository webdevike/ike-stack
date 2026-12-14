"""Validate per-feature obligations independently of candidate geometry."""
import argparse
import math
from pathlib import Path

from toolkit import digest, read, write


def names(items):
    return (isinstance(items,list) and bool(items)
            and all(isinstance(x,str) and x.strip() for x in items)
            and len(set(items))==len(items))


def issues(plan):
    problems=[]
    step=plan.get('step')
    if type(step)!=int or not 0<step<=90 or 360%step:
        return ['step must divide 360 and be in 1..90']
    views=plan.get('views',{})
    angles=set(range(0,360,step))
    if not views or not set(views)<={str(a) for a in angles}:
        return ['Declare source views at sampled angles']
    advisory=plan.get('advisory',[])
    if (not all(type(a)==int and str(a) in views for a in advisory)
            or not set(views)-set(map(str,advisory))):
        problems.append('Need at least one governing view and valid advisory angles')
    for angle,source in views.items():
        if not isinstance(source,str) or not source.strip():
            problems.append('Missing view evidence at '+angle)
    frame=plan.get('frame',{})
    if (set(frame)!={'size','anchor','pixels_per_unit'} or len(frame['size'])!=2
            or not all(type(n)==int and n>0 for n in frame['size'])
            or len(frame['anchor'])!=2 or not all(map(math.isfinite,frame['anchor']))
            or not 0<frame['pixels_per_unit']<math.inf):
        problems.append('Invalid registered frame')
    binding=plan.get('binding',{})
    if (not binding.get('collection') or len(binding.get('origin',[]))!=3
            or not all(map(math.isfinite,binding['origin']))):
        problems.append('Missing collection or origin')
    limits=plan.get('thresholds',{})
    if not (all(type(limits.get(k))==int for k in ['hidden','partial','visible'])
            and 0<=limits['hidden']<limits['partial']<=limits['visible']
            and 0<limits.get('jump',0)<=1):
        problems.append('Invalid pixel limits or change threshold')
    if not names(plan.get('reviews')):
        problems.append('Require explicit visual review tasks')
    for kind in ['require','avoid']:
        for pair in plan.get(kind,[]):
            if not names(pair) or len(pair)!=2:
                problems.append('Invalid '+kind+' pair')
    inventory=plan.get('inventory')
    if not names(inventory):
        return problems+['Missing or duplicate reference inventory']
    features=plan.get('features',{})
    if 'hands' in plan:
        from anatomy import validate
        try:
            validate(plan['hands'])
            binding=plan['binding']
            for name,hand in plan['hands'].items():
                key=hand['mesh'].removeprefix(binding.get('prefix',''))
                key=binding.get('aliases',{}).get(key,key)
                if key not in features.get(name,{}).get('parts',[]):
                    problems.append(name+' hand must match its visible mesh binding')
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            problems.append('Invalid hand profile '+str(exc))
    for name in sorted(set(inventory)^set(features)):
        problems.append('Inventory and feature map disagree for '+name)
    for name,feature in features.items():
        if not names(feature.get('parts')):
            problems.append('Missing or duplicate part bindings for '+name)
        rules=feature.get('expect',{})
        if set(rules)!=set(views):
            problems.append(f'{name} view mismatch {sorted(set(rules)^set(views))}')
        for angle,state in rules.items():
            if state not in ('visible','partial','hidden','observe'):
                problems.append(f'{name} invalid visibility at {angle}')
        if not any(a in views and int(a) not in advisory and state!='observe'
                   for a,state in rules.items()):
            problems.append(name+' has no governing visibility rule')
        if not any(state in ('visible','partial')
                   for a,state in rules.items() if a in views):
            problems.append(name+' has no positive visibility test in any view')
    return problems


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan',type=Path)
    parser.add_argument('lock',type=Path)
    args=parser.parse_args()
    plan=read(args.plan)
    errors=issues(plan)
    if errors:
        print(*errors,sep='\n')
        return 1
    write(args.lock,dict(plan=digest(args.plan)))
    print(len(plan['inventory']),'features x',len(plan['views']),'views covered')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
