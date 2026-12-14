"""Final release decision. Any failed, missing or regressed requirement blocks."""
import argparse
from pathlib import Path

from baseline import retain
from constraints import loss, validate
from toolkit import digest, read, write


def decide(spec, base, cp, history, review):
    validate(spec)
    failures = list(cp['errors'])
    gate = cp['gate']
    if gate['model'] != cp['model'] or cp['contract'] != base['contract']:
        raise ValueError('Incompatible candidate')
    if gate['status'] != 'pass' or any(gate.get(k) for k in ('errors','pending','failed_reviews','failures')):
        failures.append('Absolute acceptance '+gate['status'])
    if set(base['records']) - set(spec['rules']):
        raise ValueError('Protected rule removed')
    for name, rule in spec['rules'].items():
        value = cp['metrics'].get(name)
        err = loss(rule, value)
        record = base['records'].get(name)
        if err is None:
            failures.append(f'{name} missing or outside limits: {value}')
        elif record and err > record['loss'] + 1e-9:
            failures.append(f"{name} regressed from {record['value']} to {value}")
    for prior in history:
        if prior['contract'] != cp['contract'] or prior['gate']['plan'] != gate['plan']:
            raise ValueError('Different build plan in local history')
        for name, rule in spec['rules'].items():
            old = loss(rule, prior['metrics'].get(name))
            new = loss(rule, cp['metrics'].get(name))
            if old is not None and new is not None and new > old + 1e-9:
                failures.append(name+' regressed within build')
    for view in spec['views']:
        result = cp['views'].get(view)
        if not result or not result['losses'] or result['model'] != cp['model']:
            failures.append(view+' missing contour evidence')
            continue
        failures.extend(view+' '+msg for msg in result['flags'] + result['regressions'])
        compared = {prior['views'][view]['fingerprint'] for prior in history if view in prior['views']}
        if not spec.get('evaluation') and set(result['compared']) != compared:
            failures.append(view+' incomplete comparison history')
        for prior in history:
            old = prior['views'].get(view)
            if not old or old['lock'] != result['lock'] or old['fingerprint'] not in result['compared']:
                failures.append(view+' missing local checkpoint comparison')
        if not review.get('views',{}).get(view,'').strip():
            failures.append(view+' missing visual sign-off')
    for name in spec['rules']:
        if not review.get('approved',{}).get(name,'').strip():
            failures.append(name+' missing sign-off')
    return list(dict.fromkeys(failures))


def run(contract, baseline, checkpoint, output, previous, review, promote, local=None):
    spec = read(contract)['spec']
    base = read(baseline)
    if base['contract'] != digest(contract):
        raise ValueError('Changed constraints')
    cp = read(checkpoint)
    fingerprint = digest(checkpoint)
    for name, expected in cp['sources'].items():
        if digest(checkpoint.parent/'sources'/name) != expected:
            raise ValueError('Generator changed since capture')
    approval = read(review) if review else {}
    if review and (approval['checkpoint'] != fingerprint or approval['baseline'] != digest(baseline)):
        raise ValueError('Stale release review')
    history = [read(p) for p in previous]
    prev = None
    for index, (item, file) in enumerate(zip(history + [cp], previous + [checkpoint])):
        if item['revision'] != index or item['parent'] != prev:
            raise ValueError('Broken local checkpoint history')
        prev = digest(file)
    failures = decide(spec, base, cp, history, approval)
    checks = {name: view['fingerprint'] for name, view in cp['views'].items()}
    if spec.get('evaluation'):
        decision = read(local) if local else {}
        if (decision.get('model') != cp['model'] or decision.get('status') != 'pass'
                or decision.get('failures') != [] or decision.get('evaluation') is not False
                or any(decision.get('checks', {}).get(k) != v for k, v in checks.items())):
            failures.append('Missing, failed or mismatched local decision')
    result = dict(evaluation=bool(spec.get('evaluation')), checks=checks,
                  local=digest(local) if local else None, model=cp['model'], baseline=digest(baseline), checkpoint=fingerprint,
                  previous=[digest(p) for p in previous], failures=failures,
                  status='blocked' if failures else 'pass')
    write(output, result)
    if promote and not failures:
        updated = retain(spec, base, cp, approval, fingerprint)
        write(promote, dict(updated, accepted=cp['model'], parent=digest(baseline),
                            decision=digest(output)))
    print(result['status'], len(failures), 'blocking findings')
    return int(bool(failures))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ('contract','baseline','checkpoint','output'):
        parser.add_argument(k, type=Path)
    parser.add_argument('--previous', nargs='+', type=Path, default=[])
    parser.add_argument('--local', type=Path)
    parser.add_argument('--review', type=Path)
    parser.add_argument('--promote', type=Path)
    raise SystemExit(run(**vars(parser.parse_args())))
