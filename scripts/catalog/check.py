"""Layout and flow checks, and with --png a picture of each diagram in <png_dir>. Usage: python3 check.py [--png <png_dir>]"""
import html
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from lib import SYM

COL = {'flow': '#d9534f', 'return': '#3a7bd5', 'dhw': '#e69a28', 'cold': '#3aa655', 'circulation': '#e69a28',
       'refrigerant': '#8e44ad', 'other': '#888888'}


def geom(doc):
    nodes = {n['id']: n for n in doc['nodes']}

    def size(n):
        w, h, _ = SYM[n['data']['symbol']]
        return n.get('width', w), n.get('height', h)

    def port(nid, pid):
        n = nodes[nid]
        sym = n['data']['symbol']
        w, h = size(n)
        x, y = n['position']['x'], n['position']['y']
        ports = SYM[sym][2]
        p = next((p for p in ports if p[0] == pid), ports[0] if ports else None)
        _, side, at = p
        if sym == 'junction':
            return (x + w / 2, y + h / 2)
        return {'top': (x + at * w, y), 'right': (x + w, y + at * h), 'bottom': (x + at * w, y + h), 'left': (x, y + at * h)}[side]

    rects = {nid: (n['position']['x'], n['position']['y'], *size(n)) for nid, n in nodes.items()}
    lines = {}
    for e in doc['edges']:
        pts = [port(e['source'], e.get('sourceHandle'))] + [tuple(p) for p in e['data'].get('points', [])] + [port(e['target'], e.get('targetHandle'))]
        lines[e['id']] = pts
    return nodes, rects, lines


def seg_hits_rect(a, b, r, pad=2):
    x, y, w, h = r
    x0, y0, x1, y1 = x + pad, y + pad, x + w - pad, y + h - pad
    if a[0] == b[0]:
        if not (x0 < a[0] < x1): return False
        lo, hi = sorted((a[1], b[1]))
        return lo < y1 and hi > y0
    if a[1] == b[1]:
        if not (y0 < a[1] < y1): return False
        lo, hi = sorted((a[0], b[0]))
        return lo < x1 and hi > x0
    return False


def overlap_seg(a, b, c, d):
    """Collinear overlap length of two axis-aligned segments."""
    if a[0] == b[0] == c[0] == d[0]:
        lo = max(min(a[1], b[1]), min(c[1], d[1])); hi = min(max(a[1], b[1]), max(c[1], d[1]))
        return hi - lo
    if a[1] == b[1] == c[1] == d[1]:
        lo = max(min(a[0], b[0]), min(c[0], d[0])); hi = min(max(a[0], b[0]), max(c[0], d[0]))
        return hi - lo
    return 0


def check(doc):
    nodes, rects, lines = geom(doc)
    issues = []
    solid = {k: r for k, r in rects.items() if nodes[k]['data']['symbol'] not in ('frame', 'junction')}
    ks = list(solid)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            ra, rb = solid[a], solid[b]
            if ra[0] < rb[0] + rb[2] and rb[0] < ra[0] + ra[2] and ra[1] < rb[1] + rb[3] and rb[1] < ra[1] + ra[3]:
                issues.append(f'nodes overlap: {a} / {b}')
    for e in doc['edges']:
        pts = lines[e['id']]
        for a, b in zip(pts, pts[1:]):
            if a[0] != b[0] and a[1] != b[1]:
                issues.append(f'{e["id"]}: diagonal segment {a}->{b}')
            for k, r in solid.items():
                if seg_hits_rect(a, b, r):
                    issues.append(f'{e["id"]}: crosses {k}')
    ids = list(lines)
    for i, p in enumerate(ids):
        for q in ids[i + 1:]:
            tot = 0
            for a, b in zip(lines[p], lines[p][1:]):
                for c, d in zip(lines[q], lines[q][1:]):
                    tot += max(0, overlap_seg(a, b, c, d))
            if tot > 20:
                issues.append(f'pipes {p} and {q} run on top of each other for {tot:.0f}px')
    return issues


THROUGH = {'junction', 'pump', 'heater', 'valve_3way', 'mixing_valve', 'radiator', 'floor_heating'}


def check_flow(doc):
    """In each mode, water that enters a part must leave it, and a 3-way valve feeds one branch only."""
    symbol = {n['id']: n['data']['symbol'] for n in doc['nodes']}
    issues = []
    for mode in (m['id'] for m in doc['modes']):
        lit = [e for e in doc['edges'] if mode in e['data'].get('modes', [])]
        for n, s in symbol.items():
            into, out = sum(e['target'] == n for e in lit), sum(e['source'] == n for e in lit)
            if s in THROUGH and (into or out) and not (into and out):
                issues.append(f'mode {mode}: water stops at {n}')
            if s == 'valve_3way' and into + out > 2:
                issues.append(f'mode {mode}: {n} opens both branches')
    return issues


def svg(doc):
    nodes, rects, lines = geom(doc)
    xs = [r[0] for r in rects.values()] + [p[0] for l in lines.values() for p in l]
    ys = [r[1] for r in rects.values()] + [p[1] for l in lines.values() for p in l]
    xs += [r[0] + r[2] for r in rects.values()]; ys += [r[1] + r[3] for r in rects.values()]
    x0, y0, x1, y1 = min(xs) - 30, min(ys) - 50, max(xs) + 30, max(ys) + 30
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1-x0} {y1-y0}" width="{(x1-x0)*1.5:.0f}" height="{(y1-y0)*1.5:.0f}" font-family="sans-serif">',
           f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="white"/>',
           f'<text x="{x0+10}" y="{y0+22}" font-size="15" font-weight="bold">{html.escape(doc["title"]["en"])}</text>']
    for k, n in nodes.items():
        if n['data']['symbol'] == 'frame':
            x, y, w, h = rects[k]
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="none" stroke="#999" stroke-dasharray="6 4"/>')
            out.append(f'<text x="{x+8}" y="{y+14}" font-size="11" fill="#666">{html.escape(n["data"].get("label",{}).get("en",""))}</text>')
    for e in doc['edges']:
        pts = lines[e['id']]
        d = ' '.join(f'{"M" if i==0 else "L"}{p[0]},{p[1]}' for i, p in enumerate(pts))
        dash = ' stroke-dasharray="6 4"' if e['data']['kind'] == 'circulation' else ''
        out.append(f'<path d="{d}" fill="none" stroke="{COL[e["data"]["kind"]]}" stroke-width="2"{dash}/>')
        a, b = pts[-2], pts[-1]
        out.append(f'<circle cx="{b[0]}" cy="{b[1]}" r="3" fill="{COL[e["data"]["kind"]]}"/>')
        for m in e['data'].get('markers', []):
            # marker position along polyline
            L = [((q[0]-p[0])**2+(q[1]-p[1])**2)**.5 for p, q in zip(pts, pts[1:])]
            dd = m['t'] * sum(L)
            for (p, q), l in zip(zip(pts, pts[1:]), L):
                if dd <= l and l > 0:
                    f = dd / l; mx, my = p[0] + f*(q[0]-p[0]), p[1] + f*(q[1]-p[1]); break
                dd -= l
            else:
                mx, my = pts[-1]
            out.append(f'<circle cx="{mx}" cy="{my}" r="8" fill="#7f77dd"/><text x="{mx}" y="{my+4}" font-size="10" fill="white" text-anchor="middle">{m["label"]}</text>')
    for k, n in nodes.items():
        sym = n['data']['symbol']
        if sym == 'frame': continue
        x, y, w, h = rects[k]
        if sym == 'junction':
            out.append(f'<circle cx="{x+w/2}" cy="{y+h/2}" r="4" fill="#333"/>'); continue
        fill = '#fff3d6' if sym == 'buffer_tank' else '#f4f4f4'
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="#555"/>')
        lab = n['data'].get('label', {}).get('en', sym)
        det = n['data'].get('detail', {}).get('en', '')
        out.append(f'<text x="{x+w/2}" y="{y+h/2 + (0 if det else 4)}" font-size="10" text-anchor="middle">{html.escape(lab)}</text>')
        if det:
            out.append(f'<text x="{x+w/2}" y="{y+h/2+13}" font-size="9" fill="#666" text-anchor="middle">{html.escape(det)}</text>')
    out.append('</svg>')
    return '\n'.join(out)


if __name__ == '__main__':
    folder = Path(__file__).resolve().parents[2] / 'collections/heating-hydraulics'
    png = Path(sys.argv[sys.argv.index('--png') + 1]) if '--png' in sys.argv else None
    bad = 0
    for f in sorted(folder.glob('*--*.json')):
        doc = json.loads(f.read_text())
        issues = check(doc) + check_flow(doc)
        if issues:
            bad += 1
            print(f.name, *issues, sep='\n    ')
        if png:
            png.mkdir(parents=True, exist_ok=True)
            subprocess.run(['rsvg-convert', '-o', str(png / f'{f.stem}.png')], input=svg(doc), text=True, check=True)
    print('files with layout or flow issues:', bad)
    sys.exit(bad > 0)
