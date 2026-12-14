"""CLI for the four Blender skills. Run outside Blender with Python 3.10+."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys

from contours import validate, measure, overlay
from regression import evaluate, regressions

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reference/scripts'))
from check_views import compare


def read(p):
    return json.loads(Path(p).read_text(),parse_constant=lambda s:fail(s))


def fail(reason):
    raise ValueError(reason)


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write(p,data):
    with p.open('x') as stream:
        json.dump(data,stream,indent=2,allow_nan=False)


def register(args):
    data=read(args.views)
    review=compare(data)
    ref=None
    result={}
    for name,points in data['views'].items():
        height=points['floor']-points['top']
        widths={k:v/height for k,v in data.get('spans',{}).get(name,{}).items()}
        if ref is None:
            ref=widths
        delta={k:v-ref[k] for k,v in widths.items() if k in ref}
        conflicts=[k for k,v in delta.items() if abs(v)>data['tolerance']]
        review |= bool(conflicts)
        result[name]=dict(height=height,normalized_spans=widths,span_delta=delta,conflicts=conflicts)
        print(name,'span conflicts',conflicts)
    write(args.output,dict(source=digest(args.views),review=bool(review),views=result))
    return review


def lock(args):
    cfg=read(args.profile)
    validate(cfg['curves'],cfg['size'])
    for k,v in cfg.get('slack',{}).items():
        if not 0<=v<float('inf'):
            fail(k)
    if cfg['pixels_per_unit']<=0 or len(cfg['anchor'])!=2:
        fail("Invalid registration")
    out=args.output
    out.mkdir(parents=True)
    shutil.copyfile(args.profile,out/'profile.json')
    shutil.copyfile(args.image,out/'reference')
    (out/'targets.svg').write_text(overlay(args.image.read_bytes(),cfg['size'],cfg['curves']))
    write(out/'lock.json',{k:digest(out/k) for k in ['reference','profile.json']})
    return 0


def check(args):
    folder=args.lock
    for k,v in read(folder/'lock.json').items():
        if digest(folder/k)!=v:
            fail('Changed '+k)
    cfg=read(folder/'profile.json')
    m=read(args.audit/'metrics.json')
    if cfg!=read(args.audit/'profile.json') or m['frame']!=[*cfg['size'],*cfg['anchor'],cfg['pixels_per_unit']]:
        fail('Profile mismatch')
    if m['source_sha256']!=digest(args.model):
        fail('Wrong candidate')
    fingerprint=digest(folder/'lock.json')
    history=[]
    for d in args.previous:
        prev=read(d/'result.json')
        if prev['lock']!=fingerprint or digest(d/'candidate.blend')!=prev['model']:
            fail('Incompatible checkpoint')
        history.append(prev['losses'])
    rows=list(measure(cfg['curves'],cfg['size'],sorted(m['parts']),(args.audit/'owners.i16').read_bytes()))
    losses,flags=evaluate(cfg,m,rows)
    changes=regressions(losses,history,cfg.get('slack',{}))
    out=args.output
    out.mkdir(parents=True)
    shutil.copyfile(args.model,out/'candidate.blend')
    if digest(out/'candidate.blend')!=m['source_sha256']:
        fail('Model changed')
    (out/'overlay.svg').write_text(overlay((folder/'reference').read_bytes(),cfg['size'],cfg['curves'],rows))
    write(out/'result.json',dict(lock=fingerprint,model=m['source_sha256'],losses=losses,
        samples=rows,flags=flags,regressions=changes,visual_review=m.get('visual_cues',[]),
        compared=[digest(d/'result.json') for d in args.previous]))
    print({k:v for k,v in losses.items() if k.startswith('curve/')})
    print(len(flags),'flags,',len(changes),'regressions. Inspect result.json and overlay.svg before accepting.')
    return int(bool(flags or changes))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(required=True)
    for action,fields in [(register,'views output'),(lock,'profile image output'),(check,'lock audit model output')]:
        cmd=commands.add_parser(action.__name__)
        cmd.set_defaults(run=action)
        for field in fields.split():
            cmd.add_argument(field,type=Path)
        if action==check:
            cmd.add_argument('previous',nargs='*',type=Path)
    args=parser.parse_args()
    sys.exit(args.run(args))
