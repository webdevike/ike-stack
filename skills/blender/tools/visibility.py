"""Sample a frozen opaque mesh assembly through a complete horizontal orbit."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess

from coverage import issues
from toolkit import digest, read, write


def profile(plan, angle):
    return dict(**plan['frame'], projection='orbit', azimuth=angle,
                versions={'candidate':plan['binding']})


def scan(plan_path, model, out, jobs=1):
    plan=read(plan_path)
    errors=issues(plan)
    if errors:
        raise ValueError(errors)
    fingerprint=digest(model)
    out.mkdir(parents=True)
    write(out/'run.json',dict(model=fingerprint, plan=digest(plan_path)))
    script=Path(__file__).resolve().parents[1]/'audit/scripts/audit.py'

    if 'hands' in plan:
        # A defect is evidence, not a reason to stop collecting other views.
        with (out/'anatomy.log').open('x') as log:
            subprocess.run([os.environ.get('BLENDER','blender'),'--factory-startup','-b',
                            '--disable-autoexec',model,'--python-exit-code','1','-P',
                            Path(__file__).resolve().with_name('anatomy.py'),'--',
                            plan_path,out/'anatomy.json'],stdout=log,stderr=subprocess.STDOUT,check=True)

    def sample(angle):
        directory=out/str(angle)
        cfg=out/f'{angle}.json'
        write(cfg,profile(plan,angle))
        with (out/f'{angle}.log').open('x') as log:
            subprocess.run([os.environ.get('BLENDER','blender'),'--factory-startup','-b',
                            '--disable-autoexec','-t','4','--python-exit-code','1','-P',script,
                            '--','--model',model,'--profile',cfg,'--version','candidate',
                            '--out',directory],stdout=log,stderr=subprocess.STDOUT,check=True)
        metrics=read(directory/'metrics.json')
        if metrics['source_sha256']!=fingerprint or metrics['azimuth']!=angle:
            raise ValueError('Mismatched model or view')
        print('Measured',angle,flush=True)

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        list(pool.map(sample,range(0,360,plan['step'])))
    if digest(model)!=fingerprint or digest(plan_path)!=read(out/'run.json')['plan']:
        raise ValueError('Inputs changed during scan')


def sample_feature(parts, members):
    """Count disjoint visible pixels. The denominator is summed isolated area."""
    missing=[k for k in members if k not in parts or not parts[k].get('px')]
    if missing:
        return dict(missing=missing)
    total=visible=0
    blockers=Counter()
    for key in members:
        p=parts[key]
        n,v=p['px'],p['visible_px']
        if type(v)!=int or type(n)!=int or not 0<=v<=n:
            raise ValueError('Invalid pixel evidence for '+key)
        total+=n
        visible+=v
        blockers.update({k:c for k,c in p.get('blocked_by',{}).items() if k not in members})
    return dict(pixels=visible,area=total,share=visible/total,blockers=dict(blockers.most_common(4)))


def evaluate(plan, measurements):
    limits=plan['thresholds']
    rows=[]
    for name,feature in plan['features'].items():
        series=[]
        for angle,m in sorted(measurements.items()):
            state=feature['expect'].get(str(angle),'observe')
            result=sample_feature(m['parts'],feature['parts'])
            row=dict(feature=name,angle=angle,expected=state,**result)
            if 'missing' in result:
                row['status']='incomplete'
            elif state=='observe':
                row['status']='observed'
            else:
                pixels=result['pixels']
                # Partial means at least a readable sliver. Fullness is reviewed visually.
                bad=pixels>limits[state] if state=='hidden' else pixels<limits[state]
                row['status']=('advisory' if angle in plan.get('advisory',[]) else 'fail') if bad else 'pass'
            series.append(row)
        for prev,now in zip(series[-1:]+series[:-1],series):
            if 'share' not in prev or 'share' not in now:
                continue
            change=now['share']-prev['share']
            if abs(change)>=limits['jump']:
                now['jump']=dict(start=prev['angle'],delta=change)
        rows.extend(series)
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('plan','model','out'):
        parser.add_argument(name,type=Path)
    parser.add_argument('--jobs',type=int,default=1)
    args=parser.parse_args()
    scan(args.plan,args.model,args.out,args.jobs)


if __name__=='__main__':
    main()
