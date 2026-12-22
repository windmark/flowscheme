"""Write all diagrams and index.json of the heating collection. Usage: python3 build.py [out_dir]"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from base import CATALOG
import setups.gas, setups.hp_air, setups.hp_other, setups.hybrid, setups.other, setups.solar  # noqa: E401, F401

DEFAULT = HERE.parent.parent / 'collections/heating-hydraulics'


def order(e):
    """The library lists setups in the order of the values in collection.json."""
    facets = {f['key']: list(f['values']) for f in json.loads((DEFAULT / 'collection.json').read_text())['facets']}
    return [facets['source'].index(e['source']), facets['hydraulics'].index(e['hydraulics']), len(e['emitters']),
            facets['emitters'].index(e['emitters'][0]), facets['dhw'].index(e['dhw'])]


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob('*--*.json'):
        f.unlink()
    index = []
    for e in sorted(CATALOG, key=order):
        e['build'](e).write(out)
        row = {k: v for k, v in e.items() if k != 'build'} | {'file': f"{e['id']}.json"}
        row['guide'] = json.loads((DEFAULT / 'guides' / f"{e['id']}.json").read_text())
        index.append(row)
    (out / 'index.json').write_text(json.dumps(index, ensure_ascii=False, indent=2) + '\n')
    print(len(index), 'diagrams')


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
