"""Portable, bounded measurements from a registered orbit. No character defaults."""
import argparse
import math
from pathlib import Path

from toolkit import digest, read, write


def validate(spec):
    if not spec['scope'].strip() or not spec['rules'] or not spec['views']:
        raise ValueError('Need a versioned reference scope, rules and contour views')
    if len(set(spec['views'])) != len(spec['views']):
        raise ValueError('Duplicate view')
    for name, rule in spec['rules'].items():
        if not name or not rule['component'].strip():
            raise ValueError('Missing measurement or component')
        kind, *args = rule['source']
        if kind not in ('pixels', 'contact', 'free'):
            raise ValueError('Unsupported measurement')
        if len(args) != (3 if kind == 'free' else 2):
            raise ValueError('Wrong source arity')
        if kind == 'pixels' and (type(args[0]) is not int or args[0] not in range(360)):
            raise ValueError('Invalid azimuth')
        low, goal, high = rule['range']
        if not all(math.isfinite(x) for x in (low, goal, high)) or not 0 <= low <= goal <= high:
            raise ValueError('Expected finite lower, target and upper bounds')
        if kind != 'pixels' and high > 1:
            raise ValueError('Expected fraction or Boolean')
        if kind == 'free' and (not 16 <= rule['samples'] <= 1024 or not 0 <= rule['gap'] < math.inf):
            raise ValueError('Missing sampling contract')


def measure(rule, frames, hands, plan):
    kind, *a = rule['source']
    if kind == 'pixels':
        return frames[a[0]]['parts'][a[1]]['visible_px']
    if kind == 'contact':
        parts = frames[0]['parts']
        if a[1] not in parts:
            raise KeyError(a[1])
        return int(a[1] in parts[a[0]]['contacts'])
    profile = plan['hands'][a[0]]
    if any(profile[k] != rule[k] for k in ('samples','gap')):
        raise ValueError('Incompatible section settings')
    pair, = [p for p in hands[a[0]]['pairs']
             if [x.casefold() for x in p['digits']] == [x.casefold() for x in a[1:]]]
    rows = pair['samples']
    if len(rows) != rule['samples'] or any(s['state'] not in ('shared','tight','free') for s in rows):
        raise ValueError('Unresolved sections')
    count = 0
    for row in reversed(rows):
        if row['state'] != 'free':
            break
        count += 1
    return count / len(rows)


def loss(rule, value):
    # A useful area can plateau. More exposed pixels need not be better.
    low, goal, high = rule['range']
    if value is None or not low <= value <= high:
        return None
    return abs(value - goal)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ('spec','reference','output'):
        cli.add_argument(arg, type=Path)
    args = cli.parse_args()
    spec = read(args.spec)
    validate(spec)
    write(args.output, dict(spec=spec, reference=digest(args.reference), source=digest(args.spec)))
