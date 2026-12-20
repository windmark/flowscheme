"""Small DSL to write flowscheme diagrams (docs/diagram-format.md) from Python."""
import json

# Symbol sizes and ports, copied from src/symbols.ts
P = lambda i, side, at=0.5: (i, side, at)
SYM = {
    'frame': (300, 200, []),
    'box': (120, 48, [P('t', 'top'), P('r', 'right'), P('b', 'bottom'), P('l', 'left')]),
    'heat_pump': (140, 60, [P('out', 'right', .3), P('in', 'right', .7)]),
    'pump': (70, 32, [P('in', 'left'), P('out', 'right')]),
    'heater': (90, 32, [P('in', 'left'), P('out', 'right')]),
    'valve_3way': (70, 32, [P('ab', 'left'), P('a', 'right'), P('b', 'bottom')]),
    'buffer_tank': (70, 120, [P('l1', 'left', .2), P('l2', 'left', .8), P('r1', 'right', .2), P('r2', 'right', .8), P('b', 'bottom')]),
    'dhw_tank': (140, 80, [P('coil_in', 'left', .55), P('coil_out', 'left', .85), P('hot', 'right', .15), P('circ', 'right', .5), P('cold', 'right', .9)]),
    'radiator': (140, 56, [P('in', 'left'), P('out', 'bottom')]),
    'floor_heating': (140, 56, [P('in', 'left'), P('out', 'bottom')]),
    'expansion_vessel': (120, 48, [P('p', 'top')]),
    'tap': (120, 40, [P('in', 'left')]),
    'sensor': (50, 28, [P('p', 'bottom')]),
    'junction': (12, 12, [P('t', 'top'), P('r', 'right'), P('b', 'bottom'), P('l', 'left')]),
}
RESIZABLE = {'frame', 'box'}
DIR = {'top': (0, -1), 'right': (1, 0), 'bottom': (0, 1), 'left': (-1, 0)}


def T(en, de):
    return {'en': en, 'de': de}


class D:
    def __init__(self, id, title, summary, tags):
        self.id, self.title, self.summary, self.tags = id, title, summary, tags
        self.modes, self.nodes, self.edges, self.steps = [], [], [], []
        self._n = {}
        self._mk = 0

    # ---- building -------------------------------------------------------
    def mode(self, id, name, desc):
        self.modes.append({'id': id, 'name': name, 'description': desc})

    def node(self, id, symbol, x, y, label=None, expl=None, detail=None, w=None, h=None):
        n = {'id': id, 'position': {'x': x, 'y': y}, 'data': {'symbol': symbol}}
        if label: n['data']['label'] = label
        if detail: n['data']['detail'] = detail
        if expl: n['data']['explanation'] = expl
        if symbol in RESIZABLE:
            if w: n['width'] = w
            if h: n['height'] = h
        self.nodes.append(n)
        self._n[id] = n
        return id

    def marker(self, name, expl, t=0.5):
        self._mk += 1
        return {'id': f'm{self._mk}', 't': t, 'label': str(self._mk), 'name': name, 'explanation': expl}

    def pipe(self, id, src, sp, tgt, tp, kind, modes, expl=None, markers=(), points=None, label=None):
        pts = points if points is not None else route(self.port(src, sp), self.port(tgt, tp))
        e = {'id': id, 'source': src, 'sourceHandle': sp, 'target': tgt, 'targetHandle': tp,
             'data': {'kind': kind, 'modes': list(modes), 'points': [list(p) for p in pts], 'markers': list(markers)}}
        if expl: e['data']['explanation'] = expl
        if label: e['data']['label'] = label
        self.edges.append(e)
        return id

    def step(self, text, focus, mode=None):
        s = {'text': text, 'focus': list(focus)}
        if mode: s['mode'] = mode
        self.steps.append(s)

    # ---- geometry -------------------------------------------------------
    def size(self, id):
        n = self._n[id]
        w, h, _ = SYM[n['data']['symbol']]
        return n.get('width', w), n.get('height', h)

    def port(self, id, pid):
        n = self._n[id]
        sym = n['data']['symbol']
        w, h = self.size(id)
        x, y = n['position']['x'], n['position']['y']
        ports = SYM[sym][2]
        port = next((p for p in ports if p[0] == pid), None)
        if port is None:
            raise ValueError(f'{self.id}: {id} ({sym}) has no port {pid}')
        _, side, at = port
        if sym == 'junction':
            return (x + w / 2, y + h / 2), side
        pt = {'top': (x + at * w, y), 'right': (x + w, y + at * h), 'bottom': (x + at * w, y + h), 'left': (x, y + at * h)}[side]
        return pt, side

    def doc(self):
        return {'version': 1, 'title': self.title, 'modes': self.modes, 'nodes': self.nodes,
                'edges': self.edges, 'walkthrough': self.steps}

    def write(self, folder):
        with open(f'{folder}/{self.id}.json', 'w') as f:
            json.dump(self.doc(), f, ensure_ascii=False, indent=2)
            f.write('\n')


STUB = 15
snap = lambda v: round(v / 5) * 5
horiz = lambda s: s in ('left', 'right')


def simplify(pts):
    out = []
    for p in pts:
        if out and out[-1][0] == p[0] and out[-1][1] == p[1]:
            continue
        if len(out) >= 2:
            a, b = out[-2], out[-1]
            if (a[0] == b[0] == p[0]) or (a[1] == b[1] == p[1]):
                out.pop()
        out.append(p)
    return out


def route(s, t):
    """Port of route() in src/diagram/route.ts."""
    (sp, ss), (tpt, ts) = s, t
    ds, dt = DIR[ss], DIR[ts]
    s1 = [snap(sp[0] + ds[0] * STUB), snap(sp[1] + ds[1] * STUB)]
    t1 = [snap(tpt[0] + dt[0] * STUB), snap(tpt[1] + dt[1] * STUB)]
    if horiz(ss): s1[1] = sp[1]
    else: s1[0] = sp[0]
    if horiz(ts): t1[1] = tpt[1]
    else: t1[0] = tpt[0]
    ahead = (t1[0] - s1[0]) * ds[0] >= 0 if horiz(ss) else (t1[1] - s1[1]) * ds[1] >= 0
    goX = horiz(ss) == ahead
    if horiz(ss) == horiz(ts):
        m = snap((s1[0] + t1[0]) / 2) if goX else snap((s1[1] + t1[1]) / 2)
        mid = [[m, s1[1]], [m, t1[1]]] if goX else [[s1[0], m], [t1[0], m]]
    else:
        mid = [[t1[0], s1[1]] if goX else [s1[0], t1[1]]]
    return [tuple(p) for p in simplify([list(sp), s1, *mid, t1, list(tpt)])[1:-1]]
