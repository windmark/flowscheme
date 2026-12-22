"""Shared by the files in setups/: the registry of setups and larger building blocks."""
from common import ret_backbone, dhw_tank
from lib import D, T
from parts import part, mk

CATALOG = []
HPM = ('heat', 'dhw', 'defrost')
HEATING = ('heat', 'defrost')


def entry(id, name, title, summary, source, hydraulics, emitters, dhw, tags=()):
    """Register a setup. `name` is the short title for lists. It must be unique for each source."""
    def wrap(fn):
        CATALOG.append(dict(id=id, name=name, title=title, summary=summary, source=source, hydraulics=hydraulics,
                            emitters=emitters, dhw=dhw, tags=list(tags), build=fn))
        return fn
    return wrap


def new(e):
    return D(e['id'], e['title'], e['summary'], e['tags'])


def std_dhw(d, vw1_x=430):
    """Tank below the indoor unit, charged from VW1.b, coil return into jret.b."""
    dhw_tank(d, charge_from=('vw1', 'b'), charge_pts=[(vw1_x + 35, 420), (280, 420), (280, 484)],
             ret_to=('jret', 'b'), ret_pts=[(170, 508)])


EMIT = {
    'rad': ('radiators', 'radiator', T('Radiators', 'Heizkörper')),
    'ufh': ('ufh', 'floor_heating', T('Floor heating', 'Fußbodenheizung')),
}


def emitter(d, kind, x, y, id=None, **kw):
    key, sym, _ = EMIT[kind]
    return part(d, key, id or key, sym, x, y, **kw)


def box(d, id, x, y, w, h, label, detail=None, expl=None):
    return d.node(id, 'box', x, y, label=label, detail=detail, expl=expl, w=w, h=h)


def gas_boiler(d, label=None, detail=None, expl=None, x=0, y=110, w=140, h=60):
    part(d, 'gas_boiler', 'boiler', 'box', x, y, w=w, h=h, **{k: v for k, v in (('label', label), ('detail', detail), ('expl', expl)) if v})


def parallel(d, front, ufh_mixed=False, separator=False, buffer_x=560, heat_modes=HEATING,
             back=None, sec_modes=('heat',), charge2_pts=None, trv='trv'):
    """Buffer or separator with PC1 to radiators and optionally a mixed floor heating circuit with PC2."""
    hub = 'separator' if separator else 'buffer'
    part(d, 'separator' if separator else 'buffer_parallel', hub, 'separator' if separator else 'buffer_tank', buffer_x, 116)
    d.pipe('charge1', *front, hub, 'l1', 'flow', heat_modes,
           T('Hot water from the heat source enters the top.', 'Heißes Wasser vom Wärmeerzeuger tritt oben ein.'))
    d.pipe('charge2', hub, 'l2', *back, 'return', heat_modes,
           T('Water from the bottom goes back to the heat source. If the heating takes less water, some hot water short-circuits here.',
             'Wasser von unten geht zurück zum Wärmeerzeuger. Nimmt die Heizung weniger Wasser ab, fließt hier ein Teil des heißen Wassers direkt zurück.'),
           points=charge2_pts)
    bx = buffer_x
    if ufh_mixed:
        d.node('jh', 'junction', bx + 100, 134)
        d.pipe('sec1', hub, 'r1', 'jh', 'l', 'flow', list(sec_modes))
        pc1_x = bx + 160
    else:
        pc1_x = bx + 100
    part(d, 'pc1', 'pc1', 'pump', pc1_x, 124,
         **({'expl': T('The heating pump moves water from the separator to the radiators.', 'Die Heizkreispumpe fördert Wasser von der Weiche zu den Heizkörpern.')} if separator else {}))
    em = emitter(d, 'rad', pc1_x + 150, 112)
    d.pipe('sec2', *(('jh', 'r') if ufh_mixed else (hub, 'r1')), 'pc1', 'in', 'flow', list(sec_modes))
    d.pipe('sec3', 'pc1', 'out', em, 'in', 'flow', list(sec_modes), markers=[mk(d, 'check', 0.25), mk(d, trv, 0.75)])
    if ufh_mixed:
        d.node('jr', 'junction', bx + 140, 294)
        d.pipe('secret', em, 'out', 'jr', 'r', 'return', list(sec_modes))
        d.pipe('secret2', 'jr', 'l', hub, 'r2', 'return', list(sec_modes))
        jx = bx + 160
        part(d, 'mixer', 'mixer', 'mixing_valve', jx - 29, -36)
        d.node('jby', 'junction', jx, 34)
        part(d, 'pc2', 'pc2', 'pump', jx + 75, -36,
             expl=T('The floor pump moves the mixed water through the floor heating.', 'Die Fußbodenpumpe fördert das gemischte Wasser durch die Fußbodenheizung.'))
        uf = emitter(d, 'ufh', jx + 225, -48)
        d.pipe('mix1', 'jh', 't', 'mixer', 'hot', 'flow', list(sec_modes),
               T('Hot water for the floor heating circuit.', 'Heißes Wasser für den Fußbodenheizkreis.'))
        d.pipe('mix2', 'mixer', 'mix', 'pc2', 'in', 'flow', list(sec_modes))
        d.pipe('mix3', 'pc2', 'out', uf, 'in', 'flow', list(sec_modes), markers=[mk(d, 'check', 0.25), mk(d, 'limiter', 0.75)])
        d.pipe('mixret', uf, 'out', 'jby', 'r', 'return', list(sec_modes))
        d.pipe('bypass', 'jby', 't', 'mixer', 'cold', 'return', list(sec_modes),
               T('Part of the cool return water goes back to the mixing valve.', 'Ein Teil des kühlen Rücklaufwassers geht zurück zum Mischer.'))
        d.pipe('mixret2', 'jby', 'l', 'jr', 't', 'return', list(sec_modes))
        return em, uf
    d.pipe('secret', em, 'out', hub, 'r2', 'return', list(sec_modes))
    return em, None
