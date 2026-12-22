"""Write all diagrams and index.json of the heating collection. Usage: python3 build.py [out_dir]"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from base import CATALOG
# The order of the imports is the order of the library.
from setups import hp_air, hp_other, hybrid, gas, other  # noqa: F401

DEFAULT = HERE.parent.parent / 'collections/heating-hydraulics'


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob('*--*.json'):
        f.unlink()
    index = []
    for e in CATALOG:
        e['build'](e).write(out)
        row = {k: v for k, v in e.items() if k != 'build'} | {'file': f"{e['id']}.json"}
        guide = DEFAULT / 'guides' / f"{e['id']}.json"
        if guide.exists():
            row['guide'] = json.loads(guide.read_text())
        index.append(row)
    (out / 'index.json').write_text(json.dumps(index, ensure_ascii=False, indent=2) + '\n')
    print(len(index), 'diagrams')


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
