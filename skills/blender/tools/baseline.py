"""Keep reviewed per-measurement records separate from whole-model promotion."""
import argparse
from pathlib import Path

from constraints import loss, validate
from toolkit import digest, read, write


def initial(contract):
    spec = read(contract)['spec']
    validate(spec)
    return dict(contract=digest(contract), records={}, accepted=None)


def retain(spec, previous, cp, review, fingerprint):
    if cp['contract'] != previous['contract'] or review['checkpoint'] != fingerprint:
        raise ValueError('Incompatible evidence or review')
    if not review['approved']:
        raise ValueError('Empty review')
    records = dict(previous['records'])
    for key, evidence in review['approved'].items():
        value = cp['metrics'][key]
        err = loss(spec['rules'][key], value)
        if err is None or not evidence.strip():
            raise ValueError('Cannot retain unverified or failing measurement '+key)
        if key not in records or err < records[key]['loss']:
            records[key] = dict(value=value, loss=err, model=cp['model'],
                                evidence=evidence, checkpoint=fingerprint)
    return dict(previous, records=records)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ('contract','output'):
        parser.add_argument(k, type=Path)
    parser.add_argument('--retain', nargs=3, type=Path, metavar=('BASE','CHECKPOINT','REVIEW'))
    args = parser.parse_args()
    base = initial(args.contract)
    if args.retain:
        prev, cp, review = args.retain
        if read(prev)['contract'] != base['contract']:
            raise ValueError('Different contract')
        base = retain(read(args.contract)['spec'], read(prev), read(cp), read(review), digest(cp))
        base['parent'] = digest(prev)
    write(args.output, base)
