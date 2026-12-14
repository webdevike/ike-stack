"""Gate a complete orbit independently of relative checkpoint improvements."""
import argparse
from pathlib import Path

from coverage import issues
from toolkit import digest, read, write
from visibility import evaluate, profile


def decide(plan, frames, decisions=None, anatomy=None):
    errors=issues(plan)
    if errors:
        return dict(status='incomplete',errors=errors)
    required=set(range(0,360,plan['step']))
    if set(frames)!=required:
        return dict(status='incomplete',errors=['Missing or unexpected angles '+str(sorted(required^set(frames)))])
    rows=evaluate(plan,frames)
    failures=[]
    incomplete=[]
    tasks=set(plan['reviews'])
    if 'hands' in plan:
        for name,hand in plan['hands'].items():
            evidence=(anatomy or {}).get('hands',{}).get(name)
            if not evidence:
                incomplete.append(name+' missing anatomy evidence')
                continue
            failures.extend(name+' '+msg for msg in evidence['failures'])
            incomplete.extend(name+' '+msg for msg in evidence['errors'])
            pairs=list(zip(hand['order'],hand['order'][1:]))
            measured=evidence.get('pairs',[])
            if ([tuple(p['digits']) for p in measured]!=pairs or
                    any(len(p['samples'])!=hand['samples'] for p in measured)):
                incomplete.append(name+' incomplete digit coverage')
            tasks.add('Inspect webbing, thumb placement and joints on '+name)
    for row in rows:
        tag=f"{row['feature']} at {row['angle']}°"
        if row['status']=='incomplete':
            incomplete.append(f"{tag} missing {row['missing']}")
        if row['status']=='fail':
            failures.append(f"{tag} expected {row['expected']}, measured {row['pixels']} px")
        if row['status']=='advisory':
            tasks.add('Check inferred view '+tag)
        if 'jump' in row:
            tasks.add('Check abrupt visibility change '+tag)
    for angle,metrics in frames.items():
        if not metrics['parts']:
            incomplete.append(f'{angle}° empty assembly')
        for flag in metrics['checks']:
            if flag.startswith(('Clipped frame','Skipped hidden or non-mesh')):
                incomplete.append(f'{angle}° {flag}')
            else:
                tasks.add(flag)
    parts=frames[0]['parts']
    for mode in ('require','avoid'):
        for a,b in plan.get(mode,[]):
            if a not in parts or b not in parts:
                incomplete.append(f'Unmapped contact {a} / {b}')
            elif (b in parts[a]['contacts'])!=(mode=='require'):
                failures.append(f'{mode} crossing {a} / {b}')
    decisions=decisions or {}
    if set(decisions)-tasks:
        raise ValueError('Unexpected review task')
    pending=[]
    failed_reviews=[]
    for task in sorted(tasks):
        answer=decisions.get(task,{})
        if not answer.get('evidence','').strip() or answer.get('verdict') not in ('pass','fail'):
            pending.append(task)
        elif answer['verdict']=='fail':
            failed_reviews.append(task)
    status='fail' if failures or failed_reviews else 'incomplete' if incomplete else 'review' if pending else 'pass'
    return dict(status=status,failures=failures,errors=incomplete,pending=pending,
                decisions=decisions,failed_reviews=failed_reviews,observations=rows)


def assess(plan_path,lock,model,scan,review=None):
    fingerprint=dict(plan=digest(plan_path),model=digest(model))
    if read(lock)['plan']!=fingerprint['plan'] or read(scan/'run.json')!=fingerprint:
        raise ValueError('Plan lock or candidate mismatch')
    plan=read(plan_path)
    errors=issues(plan)
    if errors:
        return dict(**fingerprint,status='incomplete',errors=errors)
    frames={}
    for angle in range(0,360,plan['step']):
        folder=scan/str(angle)
        if not (folder/'metrics.json').exists():
            continue
        m=read(folder/'metrics.json')
        f=plan['frame']
        if (m['source_sha256']!=fingerprint['model'] or m.get('azimuth')!=angle
                or m['projection']!='orbit' or m['version']!='candidate'
                or m['frame']!=[*f['size'],*f['anchor'],f['pixels_per_unit']]
                or read(folder/'profile.json')!=profile(plan,angle)):
            raise ValueError(f'Mismatched evidence at {angle} degrees')
        frames[angle]=m
    decisions={}
    if review:
        answers=read(review)
        if any(answers[k]!=v for k,v in fingerprint.items()):
            raise ValueError('Review belongs to another model or plan')
        decisions=answers['decisions']
    anatomy=None
    if 'hands' in plan and (scan/'anatomy.json').is_file():
        anatomy=read(scan/'anatomy.json')
        if any(anatomy[k]!=v for k,v in fingerprint.items()):
            raise ValueError('Anatomy evidence belongs to another model or plan')
    return dict(**fingerprint,**decide(plan,frames,decisions,anatomy))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('plan','lock','model','scan','output'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--review',type=Path)
    args=parser.parse_args()
    result=assess(args.plan,args.lock,args.model,args.scan,args.review)
    write(args.output,result)
    print(result['status'])
    for key in ('errors','failures','failed_reviews','pending'):
        print(key,len(result.get(key,[])))
        for item in result.get(key,[])[:15]:
            print('-',item)
    return int(result['status']!='pass')


if __name__=='__main__':
    raise SystemExit(main())
