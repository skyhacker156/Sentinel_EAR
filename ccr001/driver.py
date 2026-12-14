"""CCR-001-D. Offline, single invocation. Historical use requires separate authorization."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import analysis
import integrity


def display(tree, path=()):
    """Project raw bootstrap p fields without changing the frozen return or Holm values."""
    for key, value in tree.items():
        here = path + (str(key),)
        if isinstance(value, dict):
            yield from display(value, here)
        elif key == 'p':
            yield dict(path='/'.join(here), raw=value,
                       bounded=None if value is None else min(1., value))


def execute(archive, seal, out):
    archive, out = Path(archive).resolve(), Path(out).resolve()
    if archive == out or archive in out.parents or out in archive.parents:
        raise ValueError('output must be separate from archive')
    out.mkdir(exist_ok=False)
    hashes = []

    def write(name, data):
        with (out/name).open('xb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        hashes.append(f'{hashlib.sha256(data).hexdigest()}  {name}\n')

    def save(name, obj):
        write(name, (json.dumps(obj, indent=2, allow_nan=False)+'\n').encode())

    seal = seal.lower()
    run = dict(protocol='CCR-001-B-C2', candidate='8e428be0e62b65e369cb9e8d60d5cda9ffed4942',
               verification='35c766435e99c98ab07e19f9553bb5c155765991',
               python=platform.python_version(), numpy=np.__version__,
               driver_sha256=integrity.digest(Path(__file__).read_bytes()),
               activation='NONE', economic='HFX-001 STOP')
    stage = 'integrity'
    try:
        integrity.require(re.fullmatch('[0-9a-f]{64}', seal), 'invalid external digest')
        run['external_seal_sha256'] = seal
        report, prices = integrity.inspect_archive(archive, seal)
        save('integrity.json', report)
        stage = 'analysis'
        result = analysis.analyze(prices)
        if result['status'] not in ('STOP', 'COMPLETE'):
            raise ValueError('unknown analysis status')
        stage = 'reporting'
        save('results.json', result)
        save('p_display.json', list(display(result)))
        run.update(status=result['status'], stage='analysis')
        if result['status'] == 'STOP':
            run['reason'] = result['reason']
    except Exception as exc:
        # Untrusted parser errors may contain source data. Only controlled STOP text is public.
        reason = str(exc) if isinstance(exc, integrity.Stop) else type(exc).__name__
        run.update(status='STOP', stage=stage, reason=reason)
        if stage == 'integrity' and not (out/'integrity.json').exists():
            save('integrity.json', dict(status='STOP', reason=reason))
    save('run.json', run)
    write('SHA256SUMS.txt', ''.join(hashes).encode())
    print(run['status'], run['stage'], run.get('reason', ''))
    return 0 if run['status'] == 'COMPLETE' else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', required=True, type=Path)
    parser.add_argument('--seal-sha256', required=True)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    try:
        return execute(args.archive, args.seal_sha256, args.out)
    except (OSError, ValueError, RuntimeError) as exc:
        print('STOP: output unavailable or incomplete', type(exc).__name__, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
