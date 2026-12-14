"""Capture immutable measurements plus per-component generator files. Restore into a fresh directory."""
import argparse
import shutil
from pathlib import Path

from acceptance import assess
from constraints import measure, validate
from toolkit import digest, read, write


def safe(name):
    if not name or name in ('.','..') or Path(name).name != name:
        raise ValueError('Expected one file name')
    return name


def restore(folder, component, destination):
    cp = read(folder/'checkpoint.json')
    saved = cp['sources'][component]
    path = folder/'sources'/safe(component)
    if digest(path) != saved:
        raise ValueError('Checkpoint source changed')
    destination.mkdir(parents=True)
    shutil.copyfile(path, destination/component)


def capture(manifest, contract, out):
    cfg = read(manifest)
    spec = read(contract)['spec']
    validate(spec)
    def path(key):
        return manifest.parent/cfg[key]
    revision = cfg['revision']
    if type(revision) is not int or revision < 0 or bool(revision) != bool(cfg.get('parent')):
        raise ValueError('Use revision 0 for the first assembly, then name the preceding checkpoint')
    parent = digest(path('parent')) if revision else None
    if revision and read(path('parent'))['revision'] != revision-1:
        raise ValueError('Skipped checkpoint')
    model, scan = path('model'), path('scan')
    plan = read(path('plan'))
    if plan['frame'] != spec['frame'] or plan['step'] != spec['step']:
        raise ValueError('Different projection or sampling interval')
    review = path('review') if cfg.get('review') else None
    gate = assess(path('plan'), path('lock'), model, scan, review)
    frames = {a:read(scan/str(a)/'metrics.json') for a in range(0,360,plan['step'])
              if (scan/str(a)/'metrics.json').exists()}
    hands = read(scan/'anatomy.json')['hands'] if 'hands' in plan and (scan/'anatomy.json').exists() else {}
    metrics, errors, views = {}, [], {}
    for name, rule in spec['rules'].items():
        try:
            metrics[name] = measure(rule, frames, hands, plan)
        except (ValueError, KeyError, TypeError) as exc:
            metrics[name] = None
            errors.append(f'{name} unavailable: {exc}')
    for name in spec['views']:
        if name not in cfg['checks']:
            errors.append('Missing contour check '+name)
            continue
        folder = manifest.parent/cfg['checks'][name]
        result = read(folder/'result.json')
        if result['model'] != gate['model'] or digest(folder/'candidate.blend') != gate['model']:
            raise ValueError('Contour evidence belongs to another model')
        views[name] = dict(result, fingerprint=digest(folder/'result.json'))
    sources = {}
    (out/'sources').mkdir(parents=True)
    for name, src in cfg['sources'].items():
        target = out/'sources'/safe(name)
        shutil.copyfile(manifest.parent/src, target)
        sources[name] = digest(target)
    if not sources:
        raise ValueError('No generator snapshot')
    if digest(model) != gate['model']:
        raise ValueError('Model changed')
    cp = dict(revision=revision, parent=parent, contract=digest(contract), model=gate['model'], gate=gate, metrics=metrics,
              errors=errors, views=views, sources=sources)
    write(out/'checkpoint.json', cp)
    return cp


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    for action, keys in [(capture,'manifest contract output'), (restore,'folder component destination')]:
        cmd = commands.add_parser(action.__name__)
        cmd.set_defaults(action=action)
        for k in keys.split():
            cmd.add_argument(k, type=str if k == 'component' else Path)
    args = vars(parser.parse_args())
    args.pop('action')(*args.values())
