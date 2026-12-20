"""Build the hydraulic catalog. Usage: python3 build.py <out_dir>"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from lib import D, T
from parts import part, mk, M
M_FILTER_BOILER = (M['filter'][0], M['filter'][1])
from common import HP_MODES, GAS_MODES, modes, hp_front, ret_backbone, dhw_tank, std_hp_steps

CATALOG = []
HPM = ('heat', 'dhw', 'defrost')
HEATING = ('heat', 'defrost')


def entry(id, title, summary, source, hydraulics, emitters, dhw, tags=()):
    def wrap(fn):
        CATALOG.append(dict(id=id, title=title, summary=summary, source=source, hydraulics=hydraulics,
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


# ---------------------------------------------------------------- heat pump, air, monoblock

def direct(d, kind, cool=False):
    m = HPM + (('cool',) if cool else ())
    modes(d, HP_MODES, m)
    heat_modes = HEATING + (('cool',) if cool else ())
    start = hp_front(d, modes_all=m)
    em = emitter(d, kind, 620, 112)
    d.pipe('hflow', *start, em, 'in', 'flow', heat_modes,
           T('Water from the heat pump goes straight to the heating, without a buffer.',
             'Das Wasser von der Wärmepumpe geht direkt in die Heizung, ohne Puffer.'),
           markers=[mk(d, 'trv' if kind == 'rad' else 'limiter', 0.6)])
    back = ret_backbone(d, modes_all=m)
    d.pipe('hret', em, 'out', *back, 'return', heat_modes,
           T('All the heat pump flow passes through the heating. At least one room or loop must always stay fully open, so enough water flows.',
             'Der ganze Volumenstrom der Wärmepumpe fließt durch die Heizung. Mindestens ein Raum oder Kreis muss immer voll offen bleiben, damit genug Wasser fließt.'))
    if cool:
        d.edges[-1]['data']['modes'] = list(heat_modes)
        d.edges[[e['id'] for e in d.edges].index('ret2')]['data']['modes'] = list(heat_modes)
    std_dhw(d)
    return em


@entry('hp-air--direct--rad--tank-3way',
       T('Heat pump direct to radiators, hot-water tank', 'Wärmepumpe direkt auf Heizkörper, Warmwasserspeicher'),
       T('No buffer. The heat pump flow goes straight through the radiators. A 3-way valve switches to the hot-water tank.',
         'Kein Puffer. Das Wasser der Wärmepumpe fließt direkt durch die Heizkörper. Ein 3-Wege-Ventil schaltet auf den Warmwasserspeicher um.'),
       'hp-air', 'direct', ['rad'], 'tank-3way', ['monoblock', 'no-buffer', 'reference room', 'BWP Leitfaden Hydraulik, Schema 1'])
def b_direct_rad(e):
    d = new(e)
    em = direct(d, 'rad')
    std_hp_steps(d, [em], emit='rad', extra=[(T('Without a buffer the water flows straight to the radiators. This gives the lowest flow temperature, but the radiator valves must stay mostly open.',
                                    'Ohne Puffer fließt das Wasser direkt zu den Heizkörpern. Das ergibt die niedrigste Vorlauftemperatur, aber die Heizkörperventile müssen weitgehend offen bleiben.'),
                                  ['vw1', em], 'heat')])
    return d


@entry('hp-air--direct--ufh--tank-3way',
       T('Heat pump direct to floor heating, hot-water tank', 'Wärmepumpe direkt auf Fußbodenheizung, Warmwasserspeicher'),
       T('No buffer. The floor heating has a large water volume and works as the buffer. Cooling through the floor is possible.',
         'Kein Puffer. Die Fußbodenheizung hat viel Wasserinhalt und wirkt selbst als Puffer. Kühlen über den Boden ist möglich.'),
       'hp-air', 'direct', ['ufh'], 'tank-3way', ['monoblock', 'no-buffer', 'cooling', 'floor heating', 'Fußbodenheizung', 'BWP Leitfaden Hydraulik, Schema 1'])
def b_direct_ufh(e):
    d = new(e)
    em = direct(d, 'ufh', cool=True)
    std_hp_steps(d, [em], emit='ufh', extra=[(T('The floor loops hold much water. They give the heat pump long, steady run times without a buffer.',
                                    'Die Fußbodenkreise enthalten viel Wasser. Sie geben der Wärmepumpe lange, gleichmäßige Laufzeiten ohne Puffer.'),
                                  [em], 'heat')])
    d.step(T('In summer the heat pump can cool. The water stays above the dew point so no condensation forms on the floor.',
             'Im Sommer kann die Wärmepumpe kühlen. Das Wasser bleibt über dem Taupunkt, damit sich kein Kondensat am Boden bildet.'),
           ['outdoor', em], 'cool')
    return d


@entry('hp-air--direct-overflow--rad--tank-3way',
       T('Heat pump direct with overflow valve', 'Wärmepumpe direkt mit Überströmventil'),
       T('No buffer. An overflow valve between flow and return keeps a minimum flow through the heat pump when radiator valves close.',
         'Kein Puffer. Ein Überströmventil zwischen Vor- und Rücklauf sichert den Mindestvolumenstrom der Wärmepumpe, wenn Heizkörperventile schließen.'),
       'hp-air', 'direct-overflow', ['rad'], 'tank-3way', ['monoblock', 'no-buffer', 'bypass', 'overflow valve', 'Überströmventil'])
def b_direct_overflow(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    start = hp_front(d)
    d.node('jf', 'junction', 560, 134)
    em = emitter(d, 'rad', 660, 112)
    d.pipe('hflow', *start, 'jf', 'l', 'flow', HEATING)
    d.pipe('hflow2', 'jf', 'r', em, 'in', 'flow', HEATING, markers=[mk(d, 'trv', 0.5)])
    back = ret_backbone(d)
    d.node('jr', 'junction', 560, 294)
    d.pipe('hret', em, 'out', 'jr', 'r', 'return', HEATING)
    d.pipe('hret2', 'jr', 'l', *back, 'return', HEATING)
    d.pipe('bypass', 'jf', 'b', 'jr', 't', 'flow', [],
           T('The bypass only carries water when the radiator valves close and the pressure rises.',
             'Der Bypass führt nur Wasser, wenn die Heizkörperventile schließen und der Druck steigt.'),
           markers=[d.marker(T('Overflow valve', 'Überströmventil'),
                             T('A spring-loaded valve. It opens at a set pressure difference and lets water bypass the radiators. Set it so it stays closed in normal operation. When it opens, warm water returns to the heat pump and lowers its efficiency.',
                               'Ein federbelastetes Ventil. Es öffnet bei einem eingestellten Differenzdruck und lässt Wasser an den Heizkörpern vorbei. Es sollte im Normalbetrieb geschlossen bleiben. Wenn es öffnet, kommt warmes Wasser zurück zur Wärmepumpe und senkt die Effizienz.'))])
    std_dhw(d)
    std_hp_steps(d, [em], emit='rad')
    d.steps.insert(2, {'text': T('If the radiator valves close, the overflow valve opens. The heat pump keeps its minimum flow.',
                                 'Wenn die Heizkörperventile schließen, öffnet das Überströmventil. Die Wärmepumpe behält ihren Mindestvolumenstrom.'),
                       'focus': ['bypass']})
    return d


def series_return(d, kind):
    modes(d, HP_MODES, HPM)
    start = hp_front(d)
    em = emitter(d, kind, 620, 112)
    d.pipe('hflow', *start, em, 'in', 'flow', HEATING, markers=[mk(d, 'trv' if kind == 'rad' else 'limiter', 0.6)])
    part(d, 'buffer_series_ret', 'buffer', 'buffer_tank', 560, 204)
    d.pipe('hret', em, 'out', 'buffer', 'r1', 'return', HEATING,
           T('The return water enters the buffer at the top. A series buffer does not secure the minimum flow: keep one room fully open or fit an overflow valve.',
             'Das Rücklaufwasser tritt oben in den Puffer ein. Ein Reihenpuffer sichert nicht den Mindestvolumenstrom: einen Raum voll offen lassen oder ein Überströmventil einbauen.'))
    back = ret_backbone(d)
    d.pipe('bufret', 'buffer', 'l2', *back, 'return', HEATING,
           T('It leaves at the bottom and flows on to the heat pump.', 'Es verlässt ihn unten und fließt weiter zur Wärmepumpe.'))
    std_dhw(d)
    std_hp_steps(d, [em], emit=kind, defrost_focus=('outdoor', 'pc0', 'buffer'),
                 extra=[(T('The buffer sits in the return. All water flows through it, and there is only one pump. It adds volume for defrost and fewer starts.',
                           'Der Puffer sitzt im Rücklauf. Das ganze Wasser fließt hindurch, es gibt nur eine Pumpe. Er bringt Volumen für das Abtauen und weniger Starts.'),
                         ['buffer', em], 'heat')])
    return d


@entry('hp-air--buffer-series-return--rad--tank-3way',
       T('Heat pump with series buffer in the return, radiators', 'Wärmepumpe mit Reihenpuffer im Rücklauf, Heizkörper'),
       T('One pump, no second circuit. The buffer in the return adds water volume for defrost and fewer starts. Popular in forums for radiator systems.',
         'Eine Pumpe, kein zweiter Kreis. Der Puffer im Rücklauf bringt Wasservolumen für das Abtauen und weniger Starts. In Foren beliebt für Heizkörperanlagen.'),
       'hp-air', 'buffer-series-return', ['rad'], 'tank-3way', ['monoblock', 'series buffer', 'Reihenpuffer', 'BWP Leitfaden Hydraulik, Schema 2'])
def b_series_ret_rad(e):
    return series_return(new(e), 'rad')


@entry('hp-air--buffer-series-return--ufh--tank-3way',
       T('Heat pump with series buffer in the return, floor heating', 'Wärmepumpe mit Reihenpuffer im Rücklauf, Fußbodenheizung'),
       T('One pump, no second circuit. Used when the floor heating has room thermostats that can close many loops.',
         'Eine Pumpe, kein zweiter Kreis. Für Fußbodenheizungen mit Raumthermostaten, die viele Kreise schließen können.'),
       'hp-air', 'buffer-series-return', ['ufh'], 'tank-3way', ['monoblock', 'series buffer', 'Reihenpuffer', 'floor heating', 'Fußbodenheizung'])
def b_series_ret_ufh(e):
    return series_return(new(e), 'ufh')


@entry('hp-air--buffer-series-flow--rad--tank-3way',
       T('Heat pump with series buffer in the flow, radiators', 'Wärmepumpe mit Reihenpuffer im Vorlauf, Heizkörper'),
       T('One pump, no second circuit. The warm buffer in the flow softens the temperature drop during defrost.',
         'Eine Pumpe, kein zweiter Kreis. Der warme Puffer im Vorlauf mildert beim Abtauen den Temperaturabfall.'),
       'hp-air', 'buffer-series-flow', ['rad'], 'tank-3way', ['monoblock', 'series buffer', 'Reihenpuffer'])
def b_series_flow(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    start = hp_front(d)
    part(d, 'buffer_series_flow', 'buffer', 'buffer_tank', 540, 116)
    em = emitter(d, 'rad', 680, 112)
    d.pipe('hflow', *start, 'buffer', 'l1', 'flow', HEATING, T('Hot water enters the buffer at the top.', 'Heißes Wasser tritt oben in den Puffer ein.'))
    d.pipe('hflow2', 'buffer', 'r2', em, 'in', 'flow', HEATING, T('Water leaves the buffer at the bottom.', 'Das Wasser verlässt den Puffer unten.'),
           markers=[mk(d, 'trv', 0.7)])
    back = ret_backbone(d)
    d.pipe('hret', em, 'out', *back, 'return', HEATING)
    std_dhw(d)
    std_hp_steps(d, [em], emit='rad', defrost_focus=('outdoor', 'pc0', 'buffer'),
                 extra=[(T('All water passes through the buffer in the flow. Its warm water softens the temperature drop during defrost.',
                           'Das ganze Wasser fließt durch den Puffer im Vorlauf. Sein warmes Wasser mildert beim Abtauen den Temperaturabfall.'),
                         ['buffer', em], 'heat')])
    return d


@entry('hp-air--buffer-2pipe--rad--tank-3way',
       T('Heat pump with 2-pipe buffer (buffer in bypass)', 'Wärmepumpe mit Parallelpuffer im Bypass (2-Rohr-Anschluss)'),
       T('The heating draws straight from the heat pump flow. The buffer hangs between two tees and only takes or gives the difference between the two pumps.',
         'Die Heizung entnimmt direkt aus dem Wärmepumpen-Vorlauf. Der Puffer hängt zwischen zwei T-Stücken und nimmt oder gibt nur die Differenz der beiden Pumpen.'),
       'hp-air', 'buffer-2pipe', ['rad'], 'tank-3way', ['monoblock', '2-pipe buffer', 'Bypasspuffer', 'Parallelpuffer', 'two pumps', 'Siegenthaler'])
def b_2pipe(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    start = hp_front(d)
    d.node('jf', 'junction', 540, 134)
    part(d, 'pc1', 'pc1', 'pump', 620, 124, expl=T('PC1 pumps water to the radiators. It draws straight from the heat pump flow at the tee.',
                                                  'PC1 pumpt Wasser zu den Heizkörpern. Sie entnimmt direkt am T-Stück aus dem Wärmepumpen-Vorlauf.'))
    em = emitter(d, 'rad', 730, 112)
    part(d, 'buffer_parallel', 'buffer', 'buffer_tank', 580, 180, detail=T('In bypass', 'Im Bypass'),
         expl=T('The buffer hangs between a tee in the flow and a tee in the return. Water only flows through it when PC0 and PC1 move different amounts. It also keeps the heat pump flow up when the radiator valves close.',
                'Der Puffer hängt zwischen einem T-Stück im Vorlauf und einem im Rücklauf. Wasser fließt nur hindurch, wenn PC0 und PC1 unterschiedlich viel fördern. Er hält außerdem den Volumenstrom der Wärmepumpe, wenn die Heizkörperventile schließen.'))
    d.node('jr', 'junction', 540, 294)
    d.pipe('hflow', *start, 'jf', 'l', 'flow', HEATING)
    d.pipe('hflow2', 'jf', 'r', 'pc1', 'in', 'flow', HEATING)
    d.pipe('hflow3', 'pc1', 'out', em, 'in', 'flow', HEATING, markers=[mk(d, 'trv', 0.5)])
    d.pipe('hret', em, 'out', 'jr', 'r', 'return', HEATING)
    back = ret_backbone(d)
    d.pipe('hret2', 'jr', 'l', *back, 'return', HEATING)
    d.pipe('bufin', 'jf', 'b', 'buffer', 'l1', 'flow', HEATING,
           T('If PC0 moves more water than PC1, the extra water flows into the buffer. If it moves less, the buffer gives water to the radiators.',
             'Fördert PC0 mehr Wasser als PC1, fließt der Überschuss in den Puffer. Fördert sie weniger, gibt der Puffer Wasser an die Heizkörper ab.'))
    d.pipe('bufout', 'buffer', 'l2', 'jr', 't', 'return', HEATING)
    std_dhw(d)
    std_hp_steps(d, [em], emit='rad', defrost_focus=('outdoor', 'pc0', 'buffer', 'pc1'),
                 defrost_text=T('In defrost the heat pump takes heat back from the water. The buffer gives warm water to the radiators meanwhile.',
                                'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Wasser zurück. Der Puffer gibt solange warmes Wasser an die Heizkörper.'),
                 extra=[(T('PC1 draws straight from the heat pump flow. Only the difference between PC0 and PC1 passes through the buffer.',
                                    'PC1 entnimmt direkt aus dem Wärmepumpen-Vorlauf. Nur die Differenz zwischen PC0 und PC1 fließt durch den Puffer.'),
                                  ['jf', 'jr', 'buffer', 'pc1'], 'heat')])
    return d


def parallel(d, front, ufh_mixed=False, separator=False, buffer_x=560, front_modes=HPM, heat_modes=HEATING,
             back=None, sec_modes=('heat',), charge2_pts=None):
    """Buffer or separator with PC1 to radiators and optionally a mixed floor heating circuit with PC2."""
    key = 'separator' if separator else 'buffer_parallel'
    part(d, key, 'buffer', 'buffer_tank', buffer_x, 116)
    d.pipe('charge1', *front, 'buffer', 'l1', 'flow', heat_modes,
           T('Hot water from the heat source enters the top.', 'Heißes Wasser vom Wärmeerzeuger tritt oben ein.'))
    d.pipe('charge2', 'buffer', 'l2', *back, 'return', heat_modes,
           T('Water from the bottom goes back to the heat source. If the heating takes less water, some hot water short-circuits here.',
             'Wasser von unten geht zurück zum Wärmeerzeuger. Nimmt die Heizung weniger Wasser ab, fließt hier ein Teil des heißen Wassers direkt zurück.'),
           points=charge2_pts)
    bx = buffer_x
    if ufh_mixed:
        d.node('jh', 'junction', bx + 100, 134)
        d.pipe('sec1', 'buffer', 'r1', 'jh', 'l', 'flow', list(sec_modes))
        pc1_x = bx + 160
    else:
        pc1_x = bx + 100
    part(d, 'pc1', 'pc1', 'pump', pc1_x, 124,
         **({'expl': T('PC1 pumps water from the separator to the radiators.', 'PC1 pumpt Wasser von der Weiche zu den Heizkörpern.')} if separator else {}))
    em = emitter(d, 'rad', pc1_x + 110, 112)
    d.pipe('sec2', *(('jh', 'r') if ufh_mixed else ('buffer', 'r1')), 'pc1', 'in', 'flow', list(sec_modes))
    d.pipe('sec3', 'pc1', 'out', em, 'in', 'flow', list(sec_modes), markers=[mk(d, 'trv', 0.5)])
    if ufh_mixed:
        d.node('jr', 'junction', bx + 140, 294)
        d.pipe('secret', em, 'out', 'jr', 'r', 'return', list(sec_modes))
        d.pipe('secret2', 'jr', 'l', 'buffer', 'r2', 'return', list(sec_modes))
        jx = bx + 160
        d.node('jmix', 'junction', jx, -26)
        d.node('jby', 'junction', jx, 34)
        part(d, 'pc2', 'pc2', 'pump', jx + 40, -36,
             expl=T('PC2 pumps the mixed water through the floor heating.', 'PC2 pumpt das gemischte Wasser durch die Fußbodenheizung.'))
        uf = emitter(d, 'ufh', jx + 150, -48)
        d.pipe('mix1', 'jh', 't', 'jmix', 'l', 'flow', list(sec_modes),
               T('Hot water for the floor heating circuit.', 'Heißes Wasser für den Fußbodenheizkreis.'),
               markers=[d.marker(T('Mixing valve', 'Mischer'),
                                 T('The 3-way mixing valve blends hot water with cool return water from the bypass. It keeps the floor at a lower, safe temperature.',
                                   'Der 3-Wege-Mischer mischt heißes Wasser mit kühlem Rücklaufwasser aus dem Bypass. So bleibt der Boden auf einer niedrigeren, sicheren Temperatur.'), 0.92)])
        d.pipe('mix2', 'jmix', 'r', 'pc2', 'in', 'flow', list(sec_modes))
        d.pipe('mix3', 'pc2', 'out', uf, 'in', 'flow', list(sec_modes), markers=[mk(d, 'limiter', 0.5)])
        d.pipe('mixret', uf, 'out', 'jby', 'r', 'return', list(sec_modes))
        d.pipe('bypass', 'jby', 't', 'jmix', 'b', 'return', list(sec_modes),
               T('Part of the cool return water goes back to the mixing valve.', 'Ein Teil des kühlen Rücklaufwassers geht zurück zum Mischer.'))
        d.pipe('mixret2', 'jby', 'l', 'jr', 't', 'return', list(sec_modes))
        return em, uf
    d.pipe('secret', em, 'out', 'buffer', 'r2', 'return', list(sec_modes))
    return em, None


@entry('hp-air--buffer-parallel--rad--tank-3way',
       T('Heat pump with parallel buffer, radiators', 'Wärmepumpe mit Parallelpuffer (Trennpuffer), Heizkörper'),
       T('A 4-pipe buffer separates the heat pump loop and the heating loop. Each has its own pump. Robust, but mixing in the buffer can force the heat pump to run hotter.',
         'Ein 4-Rohr-Puffer trennt Wärmepumpenkreis und Heizkreis. Jeder hat eine eigene Pumpe. Robust, aber Mischung im Puffer kann die Wärmepumpe zu höheren Vorlauftemperaturen zwingen.'),
       'hp-air', 'buffer-parallel', ['rad'], 'tank-3way', ['monoblock', 'parallel buffer', 'Trennpuffer', '4-pipe', 'two pumps'])
def b_parallel_rad(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    front = hp_front(d)
    back = ret_backbone(d)
    em, _ = parallel(d, front, back=back, sec_modes=HPM)
    std_dhw(d)
    d.modes[1]['description'] = T('The heat pump heats the hot-water tank. The radiators keep running from the buffer.',
                                  'Die Wärmepumpe lädt den Warmwasserspeicher. Die Heizkörper laufen weiter über den Puffer.')
    std_hp_steps(d, [em, 'pc1'], emit='rad', defrost_focus=('outdoor', 'pc0', 'buffer'),
                 defrost_text=T('In defrost the heat pump takes heat back from the water, mostly from the buffer, to melt ice on the outdoor unit.',
                                'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Wasser zurück, vor allem aus dem Puffer, um das Eis an der Außeneinheit zu schmelzen.'),
                 extra=[(T('PC0 loads the buffer. PC1 takes water from the buffer to the radiators. When the two flows differ, hot and cool water mix in the buffer.',
                                           'PC0 lädt den Puffer. PC1 holt Wasser aus dem Puffer zu den Heizkörpern. Wenn die beiden Volumenströme sich unterscheiden, mischt sich warmes und kühles Wasser im Puffer.'),
                                         ['buffer', 'pc0', 'pc1'], 'heat')])
    return d


@entry('hp-air--buffer-parallel--rad-ufh--tank-3way',
       T('Heat pump with parallel buffer, radiators and mixed floor heating', 'Wärmepumpe mit Parallelpuffer, Heizkörper und gemischte Fußbodenheizung'),
       T('Two heating circuits at different temperatures: radiators direct with PC1, floor heating through a mixing valve with PC2.',
         'Zwei Heizkreise mit unterschiedlicher Temperatur: Heizkörper direkt mit PC1, Fußbodenheizung über einen Mischer mit PC2.'),
       'hp-air', 'buffer-parallel', ['rad', 'ufh'], 'tank-3way', ['monoblock', 'parallel buffer', 'two circuits', 'mixing valve', 'BWP schema 3'])
def b_parallel_mixed(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    front = hp_front(d)
    back = ret_backbone(d)
    em, uf = parallel(d, front, ufh_mixed=True, back=back, sec_modes=HPM)
    std_dhw(d)
    d.modes[1]['description'] = T('The heat pump heats the hot-water tank. The radiators keep running from the buffer.',
                                  'Die Wärmepumpe lädt den Warmwasserspeicher. Die Heizkörper laufen weiter über den Puffer.')
    std_hp_steps(d, [em, uf], emit='both', defrost_focus=('outdoor', 'pc0', 'buffer'),
                 defrost_text=T('In defrost the heat pump takes heat back from the water, mostly from the buffer, to melt ice on the outdoor unit.',
                                'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Wasser zurück, vor allem aus dem Puffer, um das Eis an der Außeneinheit zu schmelzen.'),
                 extra=[
        (T('PC0 loads the buffer. The buffer decouples the heat pump from the two heating circuits.',
           'PC0 lädt den Puffer. Der Puffer entkoppelt die Wärmepumpe von den beiden Heizkreisen.'), ['buffer', 'pc0'], 'heat'),
        (T('The mixing valve blends return water into the floor heating flow. The heat pump must still make the higher radiator temperature.',
           'Der Mischer mischt Rücklaufwasser in den Vorlauf der Fußbodenheizung. Die Wärmepumpe muss trotzdem die höhere Heizkörpertemperatur erzeugen.'),
         ['jmix', 'jby', 'pc2', uf], 'heat')])
    return d


@entry('hp-air--separator--rad-ufh--tank-3way',
       T('Heat pump with hydraulic separator, two circuits', 'Wärmepumpe mit hydraulischer Weiche, zwei Heizkreise'),
       T('A low-loss header decouples the heat pump from two heating circuits. It adds no useful water volume for defrost.',
         'Eine hydraulische Weiche entkoppelt die Wärmepumpe von zwei Heizkreisen. Sie bringt kein nutzbares Wasservolumen für das Abtauen.'),
       'hp-air', 'separator', ['rad', 'ufh'], 'tank-3way', ['monoblock', 'low-loss header', 'hydraulische Weiche', 'two circuits'])
def b_separator(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    front = hp_front(d)
    back = ret_backbone(d)
    em, uf = parallel(d, front, ufh_mixed=True, separator=True, back=back, sec_modes=HEATING)
    std_dhw(d)
    std_hp_steps(d, [em, uf], emit='both', defrost_focus=('outdoor', 'pc0', 'buffer'),
                 defrost_text=T('In defrost the heat pump takes heat back from the water. The separator holds almost no water, so the heat comes from the circuits and the rooms may cool briefly.',
                                'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Wasser zurück. Die Weiche speichert fast kein Wasser, die Wärme kommt also aus den Heizkreisen. Die Räume können kurz auskühlen.'),
                 extra=[
        (T('The separator connects the heat pump loop and the heating circuits with almost no pressure loss. Each side has its own pump.',
           'Die Weiche verbindet Wärmepumpenkreis und Heizkreise fast ohne Druckverlust. Jede Seite hat eine eigene Pumpe.'), ['buffer', 'pc0', 'pc1', 'pc2'], 'heat')])
    return d


# ---------------------------------------------------------------- heat pump, other hot-water and source variants

def box(d, id, x, y, w, h, label, detail=None, expl=None):
    return d.node(id, 'box', x, y, label=label, detail=detail, expl=expl, w=w, h=h)


@entry('hp-air--buffer-parallel--rad--fresh-water-station',
       T('Heat pump with buffer and fresh-water station', 'Wärmepumpe mit Puffer und Frischwasserstation'),
       T('No hot-water tank. Drinking water is heated on demand in a plate heat exchanger, with heat from the top of the buffer.',
         'Kein Warmwasserspeicher. Trinkwasser wird bei Bedarf in einem Plattenwärmetauscher erwärmt, mit Wärme aus dem oberen Teil des Puffers.'),
       'hp-air', 'buffer-parallel', ['rad'], 'fresh-water-station', ['monoblock', 'parallel buffer', 'Pufferspeicher', 'Frischwasserstation', 'fresh water station', 'hygienic'])
def b_fws(e):
    d = new(e)
    d.mode('heat', *HP_MODES['heat'])
    d.mode('dhw', T('Hot water', 'Warmwasser'), T('Someone opens a hot tap. The station heats the drinking water on the fly with buffer water.',
                                                   'Jemand öffnet einen Warmwasserhahn. Die Station erwärmt das Trinkwasser im Durchlauf mit Pufferwasser.'))
    d.mode('defrost', *HP_MODES['defrost'])
    front = hp_front(d, dhw=False)
    back = ret_backbone(d, ret2_dhw=True)
    part(d, 'buffer_parallel', 'buffer', 'buffer_tank', 480, 116, detail=T('Heating buffer', 'Heizungspuffer'),
         expl=T('The buffer stores heating water for the radiators and for hot water. The top must stay hot enough for showers, usually 50 °C or more.',
                'Der Puffer speichert Heizwasser für die Heizkörper und für Warmwasser. Oben muss er heiß genug zum Duschen bleiben, meist 50 °C oder mehr.'))
    hm = ('heat', 'dhw', 'defrost')
    d.pipe('charge1', *front, 'buffer', 'l1', 'flow', hm, T('The heat pump loads the buffer from the top.', 'Die Wärmepumpe lädt den Puffer von oben.'))
    d.pipe('charge2', 'buffer', 'l2', *back, 'return', hm)
    d.node('jh', 'junction', 580, 134)
    part(d, 'pc1', 'pc1', 'pump', 640, 124)
    em = emitter(d, 'rad', 750, 112)
    d.pipe('sec1', 'buffer', 'r1', 'jh', 'l', 'flow', hm)
    d.pipe('sec2', 'jh', 'r', 'pc1', 'in', 'flow', hm)
    d.pipe('sec3', 'pc1', 'out', em, 'in', 'flow', hm, markers=[mk(d, 'trv', 0.5)])
    d.pipe('secret', em, 'out', 'buffer', 'r2', 'return', hm)
    box(d, 'fws', 620, 300, 140, 60, T('Fresh-water station', 'Frischwasserstation'), T('Plate heat exchanger', 'Plattenwärmetauscher'),
        T('A plate heat exchanger with its own small pump. It heats drinking water only when a tap is open, so no warm drinking water is stored. This is good against legionella.',
          'Ein Plattenwärmetauscher mit eigener kleiner Pumpe. Er erwärmt Trinkwasser nur, wenn ein Hahn offen ist. So wird kein warmes Trinkwasser gespeichert, das ist gut gegen Legionellen.'))
    d.pipe('fws1', 'jh', 'b', 'fws', 'l', 'flow', ['dhw'], T('Hot buffer water to the station.', 'Heißes Pufferwasser zur Station.'))
    d.pipe('fws2', 'fws', 'b', 'buffer', 'b', 'return', ['dhw'],
           T('Cooled water goes back into the bottom of the buffer. A cold return keeps the buffer well layered.',
             'Abgekühltes Wasser geht unten in den Puffer zurück. Ein kalter Rücklauf hält die Schichtung im Puffer gut.'),
           points=[(690, 390), (515, 390)])
    part(d, 'taps', 'taps', 'tap', 820, 310)
    part(d, 'main', 'main', 'box', 820, 232, w=120, h=48)
    d.pipe('hot', 'fws', 'r', 'taps', 'in', 'dhw', ['dhw'], T('Freshly heated drinking water to the taps.', 'Frisch erwärmtes Trinkwasser zu den Zapfstellen.'))
    d.pipe('cold', 'main', 'l', 'fws', 't', 'cold', ['dhw'], T('Cold drinking water into the station.', 'Kaltes Trinkwasser in die Station.'),
           points=[(690, 256)],
           markers=[d.marker(T('Shut-off, check valve and filter', 'Absperrung, Rückflussverhinderer, Filter'),
                             T('Protects the station and the house pipes. No safety group is needed, because no drinking water is stored.',
                               'Schützt Station und Hausleitungen. Eine Sicherheitsgruppe ist nicht nötig, weil kein Trinkwasser gespeichert wird.'))])
    d.step(T('The heat pump loads the buffer. There is no 3-way valve. The buffer stores heat for both heating and hot water.',
             'Die Wärmepumpe lädt den Puffer. Es gibt kein 3-Wege-Ventil. Der Puffer speichert Wärme für Heizung und Warmwasser.'), ['outdoor', 'pc0', 'buffer'], 'heat')
    d.step(T('PC1 takes water from the buffer to the radiators.', 'PC1 holt Wasser aus dem Puffer zu den Heizkörpern.'), ['buffer', 'pc1', em], 'heat')
    d.step(T('When a tap opens, the station heats drinking water with hot buffer water. Nothing warm is stored in the drinking water.',
             'Wenn ein Hahn aufgeht, erwärmt die Station das Trinkwasser mit heißem Pufferwasser. Es wird kein warmes Trinkwasser gespeichert.'),
           ['fws', 'taps', 'main', 'buffer'], 'dhw')
    d.step(T('The upper part of the buffer must stay hot enough for showers. That makes the heat pump run hotter than for heating alone.',
             'Der obere Teil des Puffers muss heiß genug zum Duschen bleiben. Dadurch läuft die Wärmepumpe heißer als für die Heizung allein.'), ['buffer', 'outdoor'], 'dhw')
    return d


@entry('hp-air--direct--rad--dhw-heat-pump',
       T('Heat pump for heating only, separate hot-water heat pump', 'Wärmepumpe nur für Heizung, separate Warmwasser-Wärmepumpe'),
       T('The main heat pump only heats the rooms. A small heat pump on the hot-water tank heats the water with air from the room it stands in.',
         'Die große Wärmepumpe heizt nur die Räume. Eine kleine Wärmepumpe auf dem Speicher erwärmt das Wasser mit Luft aus dem Aufstellraum.'),
       'hp-air', 'direct', ['rad'], 'dhw-heat-pump', ['monoblock', 'no-buffer', 'Brauchwasserwärmepumpe', 'Warmwasser-Wärmepumpe', 'heat pump water heater'])
def b_hpwh(e):
    d = new(e)
    d.mode('heat', *HP_MODES['heat'])
    d.mode('dhw', T('Hot water', 'Warmwasser'), T('The small hot-water heat pump heats the tank. The main heat pump keeps heating.',
                                                   'Die kleine Warmwasser-Wärmepumpe lädt den Speicher. Die große Wärmepumpe heizt weiter.'))
    d.mode('defrost', *HP_MODES['defrost'])
    start = hp_front(d, dhw=False, modes_all=HPM)
    d._n['heater']['data']['explanation'] = T('An electric heater in the flow pipe. It helps on very cold days. Its heat costs three to four times as much as heat pump heat.',
                                              'Ein Elektro-Heizstab im Vorlauf. Er hilft an sehr kalten Tagen. Seine Wärme kostet drei- bis viermal so viel wie Wärmepumpenwärme.')
    em = emitter(d, 'rad', 500, 112)
    d.pipe('hflow', *start, em, 'in', 'flow', HPM, markers=[mk(d, 'trv', 0.5)])
    back = ret_backbone(d, modes_all=HPM, ret2_dhw=True)
    d.pipe('hret', em, 'out', *back, 'return', HPM)
    dhw_tank(d, charge_from=None, ret_to=None)
    d._n['tank']['data']['detail'] = T('Heated by its heat pump', 'Mit eigener Wärmepumpe')
    d._n['tank']['data']['explanation'] = T('The tank stores drinking water. The hot-water heat pump heats it through a condenser. Drinking water and refrigerant never mix.',
                                            'Der Speicher bevorratet Trinkwasser. Die Warmwasser-Wärmepumpe erwärmt es über einen Verflüssiger. Trinkwasser und Kältemittel mischen sich nie.')
    box(d, 'hpwh', 100, 440, 140, 60, T('Hot-water heat pump', 'Warmwasser-Wärmepumpe'), T('Uses room air', 'Nutzt Raumluft'),
        T('A small heat pump on the tank. It takes heat from the air of the room it stands in, often the basement, and cools that room a little. It has its own heating rod for legionella protection and needs a condensate drain.',
          'Eine kleine Wärmepumpe am Speicher. Sie nimmt Wärme aus der Luft des Aufstellraums, oft dem Keller, und kühlt diesen Raum etwas ab. Sie hat einen eigenen Heizstab gegen Legionellen und braucht einen Kondensatablauf.'))
    d.pipe('wwhp1', 'hpwh', 'r', 'tank', 'coil_in', 'refrigerant', ['dhw'],
           T('Hot refrigerant to the condenser around or inside the tank.', 'Heißes Kältemittel zum Verflüssiger am oder im Speicher.'))
    d.pipe('wwhp2', 'tank', 'coil_out', 'hpwh', 'b', 'refrigerant', ['dhw'], points=[(270, 508), (270, 520), (170, 520)])
    d.step(T('The outdoor unit and PC0 heat the radiators directly. There is no 3-way valve.', 'Außeneinheit und PC0 heizen die Heizkörper direkt. Es gibt kein 3-Wege-Ventil.'),
           ['outdoor', 'pc0', em], 'heat')
    d.step(T('The hot-water heat pump heats the tank on its own, for example at midday with solar power.',
             'Die Warmwasser-Wärmepumpe lädt den Speicher selbstständig, zum Beispiel mittags mit Solarstrom.'), ['hpwh', 'tank'], 'dhw')
    d.step(T('The main heat pump never has to make hot-water temperatures. It can always run at the low heating temperature.',
             'Die große Wärmepumpe muss nie Warmwassertemperaturen erzeugen. Sie läuft immer mit der niedrigen Heiztemperatur.'), ['outdoor', em], 'heat')
    d.step(T('In defrost the heat pump takes heat from the radiator water.', 'Beim Abtauen nimmt die Wärmepumpe Wärme aus dem Heizkörperwasser.'), ['outdoor'], 'defrost')
    return d


@entry('hp-air-split--direct--rad--tank-3way',
       T('Split heat pump with hydrobox, radiators', 'Split-Wärmepumpe mit Hydrobox, Heizkörper'),
       T('Refrigerant pipes run from the outdoor unit into the house. The water is heated in a heat exchanger in the indoor unit, so no water pipes freeze outside.',
         'Kältemittelleitungen führen von der Außeneinheit ins Haus. Das Wasser wird im Wärmetauscher der Inneneinheit erwärmt, draußen kann kein Wasser einfrieren.'),
       'hp-air-split', 'direct', ['rad'], 'tank-3way', ['split', 'no-buffer', 'refrigerant lines', 'hydrobox'])
def b_split(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    d.node('outdoor', 'heat_pump', 0, 122, label=T('Outdoor unit', 'Außeneinheit'), detail=T('Split', 'Split'),
           expl=T('The outdoor unit holds the compressor and the evaporator. It sends hot refrigerant into the house, not water.',
                  'Die Außeneinheit enthält Verdichter und Verdampfer. Sie schickt heißes Kältemittel ins Haus, kein Wasser.'))
    d.node('indoor', 'frame', 210, 70, label=T('Indoor unit (hydrobox)', 'Inneneinheit (Hydrobox)'), w=440, h=130)
    box(d, 'cond', 230, 110, 100, 60, T('Condenser', 'Verflüssiger'), None,
        T('A plate heat exchanger. The refrigerant condenses here and gives its heat to the heating water.',
          'Ein Plattenwärmetauscher. Das Kältemittel verflüssigt sich hier und gibt seine Wärme an das Heizwasser ab.'))
    part(d, 'pc0', 'pc0', 'pump', 360, 124)
    part(d, 'heater', 'heater', 'heater', 450, 124)
    part(d, 'vw1', 'vw1', 'valve_3way', 560, 124)
    d.pipe('gas', 'outdoor', 'out', 'cond', 't', 'refrigerant', HPM,
           T('Refrigerant pipe between outdoor unit and house, hot gas when heating. A certified installer must fill and test these pipes.',
             'Kältemittelleitung zwischen Außeneinheit und Haus, beim Heizen heißes Gas. Ein zertifizierter Fachbetrieb muss diese Leitungen befüllen und prüfen.'),
           points=[(155, 140), (155, 95), (280, 95)])
    d.pipe('liquid', 'cond', 'l', 'outdoor', 'in', 'refrigerant', HPM,
           T('Refrigerant pipe back to the outdoor unit, liquid when heating.', 'Kältemittelleitung zurück zur Außeneinheit, beim Heizen flüssig.'), points=[(195, 140), (195, 164)])
    d.pipe('prim', 'cond', 'r', 'pc0', 'in', 'flow', HPM)
    d.pipe('prim2', 'pc0', 'out', 'heater', 'in', 'flow', HPM)
    d.pipe('prim3', 'heater', 'out', 'vw1', 'ab', 'flow', HPM)
    em = emitter(d, 'rad', 720, 112)
    d.pipe('hflow', 'vw1', 'a', em, 'in', 'flow', HEATING, markers=[mk(d, 'trv', 0.5)])
    back = ret_backbone(d, gen=('cond', 'b'), jret_x=274)
    d.pipe('hret', em, 'out', *back, 'return', HEATING)
    dhw_tank(d, x=360, charge_from=('vw1', 'b'), charge_pts=[(595, 420), (340, 420), (340, 484)], ret_to=('jret', 'b'), ret_pts=[(280, 508)])
    d.step(T('The outdoor unit sends hot refrigerant through two copper pipes into the house.', 'Die Außeneinheit schickt heißes Kältemittel durch zwei Kupferleitungen ins Haus.'),
           ['outdoor', 'cond'], 'heat')
    d.step(T('In the condenser the refrigerant gives its heat to the water. PC0 moves the water on.', 'Im Verflüssiger gibt das Kältemittel seine Wärme an das Wasser ab. PC0 fördert das Wasser weiter.'),
           ['cond', 'pc0'], 'heat')
    d.step(T('The radiators give the heat to the rooms.', 'Die Heizkörper geben die Wärme an die Räume ab.'), [em], 'heat')
    d.step(T('For hot water the valve VW1 switches to the tank.', 'Für Warmwasser schaltet VW1 auf den Speicher um.'), ['vw1', 'tank'], 'dhw')
    d.step(T('No water runs outside, so frost cannot burst a pipe. The refrigerant pipes need an F-gas certified installer.',
             'Draußen fließt kein Wasser, Frost kann also kein Rohr sprengen. Für die Kältemittelleitungen braucht es einen Fachbetrieb mit Kältetechnik-Zertifikat.'),
           ['gas', 'liquid'], 'heat')
    d.step(T('In defrost the refrigerant flow reverses for a few minutes and takes heat from the heating water. The water keeps flowing the same way.',
             'Beim Abtauen kehrt sich der Kältemittelfluss einige Minuten um und entzieht dem Heizwasser Wärme. Das Wasser fließt dabei in dieselbe Richtung.'),
           ['outdoor', 'cond', 'pc0'], 'defrost')
    return d


@entry('hp-ground--direct--ufh--tank-3way',
       T('Ground source heat pump, floor heating', 'Sole-Wärmepumpe (Erdwärme), Fußbodenheizung'),
       T('A brine loop in the ground delivers heat at a steady temperature all year. The heat pump stands inside and needs no defrost.',
         'Ein Solekreis im Erdreich liefert das ganze Jahr Wärme mit gleichmäßiger Temperatur. Die Wärmepumpe steht im Haus und muss nicht abtauen.'),
       'hp-ground', 'direct', ['ufh'], 'tank-3way', ['brine', 'geothermal', 'Erdwärme', 'Sole', 'no-buffer'])
def b_ground(e):
    d = new(e)
    d.mode('heat', *HP_MODES['heat'])
    d.mode('dhw', *HP_MODES['dhw'])
    gm = ('heat', 'dhw')
    box(d, 'ground', 0, 90, 140, 60, T('Ground loop', 'Erdsonde / Kollektor'), T('Borehole or collector', 'Bohrung oder Fläche'),
        T('Pipes in a borehole or in loops under the lawn. A frost-proof brine flows through them and picks up heat from the ground, at about −5 to 10 °C.',
          'Rohre in einer Bohrung oder als Flächenkollektor unter dem Rasen. Darin fließt frostfeste Sole und nimmt Wärme aus dem Erdreich auf, bei etwa −5 bis 10 °C.'))
    d.node('indoor', 'frame', 165, 50, label=T('Brine heat pump (indoor)', 'Sole-Wärmepumpe (innen)'), w=500, h=135)
    d.node('pb', 'pump', 180, 104, label=T('Brine pump', 'Solepumpe'),
           expl=T('The brine pump moves the brine through the ground loop.', 'Die Solepumpe bewegt die Sole durch den Erdkreis.'))
    box(d, 'hp', 290, 80, 140, 80, T('Heat pump', 'Wärmepumpe'), T('Compressor inside', 'Verdichter innen'),
        T('The heat pump takes heat from the brine and lifts it to heating temperature.', 'Die Wärmepumpe nimmt Wärme aus der Sole und hebt sie auf Heiztemperatur.'))
    d.pipe('brine1', 'ground', 'r', 'pb', 'in', 'other', gm, T('Brine from the ground, a few degrees warmer than on the way out.', 'Sole aus dem Erdreich, einige Grad wärmer als auf dem Hinweg.'),
           markers=[d.marker(T('Brine safety group', 'Sole-Sicherheitsgruppe'),
                             T('A brine expansion vessel, safety valve, pressure gauge and strainer protect the ground loop.',
                               'Sole-Ausdehnungsgefäß, Sicherheitsventil, Manometer und Schmutzfänger schützen den Erdkreis.'), 0.5)])
    d.pipe('brine2', 'pb', 'out', 'hp', 'l', 'other', gm)
    d.pipe('brine3', 'hp', 't', 'ground', 't', 'other', gm, T('Cooled brine back into the ground.', 'Abgekühlte Sole zurück ins Erdreich.'),
           points=[(360, 36), (70, 36)])
    part(d, 'pc0', 'pc0', 'pump', 460, 104, expl=T('PC0 moves water through the heat pump. It must keep a minimum flow.',
                                                   'PC0 bewegt das Wasser durch die Wärmepumpe. Sie muss einen Mindestvolumenstrom halten.'))
    part(d, 'vw1', 'vw1', 'valve_3way', 560, 104)
    d.pipe('prim', 'hp', 'r', 'pc0', 'in', 'flow', gm)
    d.pipe('prim2', 'pc0', 'out', 'vw1', 'ab', 'flow', gm)
    em = emitter(d, 'ufh', 700, 92)
    d.pipe('hflow', 'vw1', 'a', em, 'in', 'flow', ['heat'], markers=[mk(d, 'limiter', 0.6)])
    back = ret_backbone(d, gen=('hp', 'b'), modes_all=gm, jret_x=354, jv_x=494)
    d.pipe('hret', em, 'out', *back, 'return', ['heat'])
    dhw_tank(d, x=420, charge_from=('vw1', 'b'), charge_pts=[(595, 420), (400, 420), (400, 484)], ret_to=('jret', 'b'), ret_pts=[(360, 508)])
    d.step(T('Brine flows through pipes in the ground and picks up heat. The ground stays much warmer than the air in winter.',
             'Sole fließt durch Rohre im Erdreich und nimmt Wärme auf. Das Erdreich bleibt auch im Winter deutlich wärmer als die Luft.'), ['ground', 'pb'], 'heat')
    d.step(T('The heat pump lifts the heat to heating temperature. PC0 pumps the warm water on.', 'Die Wärmepumpe hebt die Wärme auf Heiztemperatur. PC0 pumpt das warme Wasser weiter.'),
           ['hp', 'pc0'], 'heat')
    d.step(T('The floor heating gives the heat to the rooms at low temperature.', 'Die Fußbodenheizung gibt die Wärme mit niedriger Temperatur an die Räume ab.'), [em], 'heat')
    d.step(T('For hot water VW1 switches to the tank.', 'Für Warmwasser schaltet VW1 auf den Speicher um.'), ['vw1', 'tank'], 'dhw')
    return d


# ---------------------------------------------------------------- hybrid

HYB = ('heat', 'gas', 'dhw', 'defrost')


@entry('hybrid--separator--rad--tank-3way',
       T('Hybrid: heat pump and gas boiler on a separator', 'Hybrid: Wärmepumpe und Gaskessel an einer hydraulischen Weiche'),
       T('Heat pump and gas boiler both feed a hydraulic separator. The boiler helps on cold days or takes over when the heat pump is not efficient.',
         'Wärmepumpe und Gaskessel speisen beide eine hydraulische Weiche. Der Kessel hilft an kalten Tagen oder übernimmt, wenn die Wärmepumpe nicht effizient ist.'),
       'hybrid', 'separator', ['rad'], 'tank-3way', ['hybrid', 'bivalent parallel', 'gas boiler', 'low-loss header'])
def b_hybrid_sep(e):
    d = new(e)
    modes(d, HP_MODES, HYB)
    hm = ('heat', 'gas', 'defrost')
    front = hp_front(d, modes_all=HYB, heater=False)
    back = ret_backbone(d, modes_all=HYB, jv_x=294)
    d.node('jbf', 'junction', 524, 134)
    d.node('jbr', 'junction', 444, 294)
    d.pipe('hpflow', *front, 'jbf', 'l', 'flow', hm, markers=[mk(d, 'check', 0.5)])
    d.pipe('hpret', 'jbr', 'l', *back, 'return', hm)
    em, _ = parallel(d, ('jbf', 'r'), separator=True, back=('jbr', 'r'), heat_modes=hm, sec_modes=hm,
                     charge2_pts=[(545, 212), (545, 300)])
    part(d, 'gas_boiler', 'boiler', 'box', 470, 330, w=120, h=60, detail=T('With own pump', 'Mit eigener Pumpe'))
    d.pipe('bflow', 'boiler', 't', 'jbf', 'b', 'flow', ['gas'], T('Hot water from the boiler.', 'Heißes Wasser vom Kessel.'),
           markers=[mk(d, 'check', 0.4)])
    d.pipe('bret', 'jbr', 'b', 'boiler', 'l', 'return', ['gas'], markers=[mk(d, 'filter', 0.5)])
    std_dhw(d)
    d.step(T('On most days the heat pump heats alone. It feeds the separator.', 'An den meisten Tagen heizt die Wärmepumpe allein. Sie speist die Weiche.'),
           ['outdoor', 'pc0', 'buffer'], 'heat')
    d.step(T('PC1 takes water from the separator to the radiators.', 'PC1 holt Wasser von der Weiche zu den Heizkörpern.'), ['buffer', 'pc1', em], 'heat')
    d.step(T('On very cold days the boiler starts and feeds the separator too. Check valves stop water from flowing back through the idle source.',
             'An sehr kalten Tagen startet der Kessel und speist ebenfalls die Weiche. Rückschlagventile verhindern, dass Wasser rückwärts durch den stillstehenden Erzeuger fließt.'),
           ['boiler', 'jbf', 'jbr', 'buffer'], 'gas')
    d.step(T('The heat pump heats the hot water through VW1.', 'Die Wärmepumpe bereitet das Warmwasser über VW1.'), ['vw1', 'tank'], 'dhw')
    d.step(T('In defrost the heat pump takes heat back from the water. The radiators keep running from the separator.',
             'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Wasser zurück. Die Heizkörper laufen über die Weiche weiter.'), ['outdoor', 'pc0', 'buffer', 'pc1'], 'defrost')
    return d


@entry('hybrid--boiler-series--rad--tank-3way',
       T('Hybrid: gas boiler in series after the heat pump', 'Hybrid: Gaskessel in Reihe nach der Wärmepumpe'),
       T('The heat pump preheats the water, the boiler adds the rest. Simple piping with one pump, but the boiler gets a warm return and condenses less.',
         'Die Wärmepumpe heizt vor, der Kessel heizt nach. Einfache Verrohrung mit einer Pumpe, aber der Kessel bekommt einen warmen Rücklauf und kondensiert weniger.'),
       'hybrid', 'boiler-series', ['rad'], 'tank-3way', ['hybrid', 'bivalent', 'gas boiler', 'series'])
def b_hybrid_series(e):
    d = new(e)
    modes(d, HP_MODES, HYB)
    part(d, 'air_hp', 'outdoor', 'heat_pump', 0, 122)
    d.node('indoor', 'frame', 210, 90, label=T('Indoor', 'Innen'), w=310, h=100)
    part(d, 'pc0', 'pc0', 'pump', 230, 124)
    part(d, 'gas_boiler', 'boiler', 'box', 320, 116, w=90, h=48, label=T('Gas boiler', 'Gaskessel'), detail=T('In series', 'In Reihe'),
         expl=T('The boiler sits in the flow after the heat pump. When the heat pump cannot reach the needed temperature, the boiler heats the rest. Otherwise water just passes through, which costs some pump pressure.',
                'Der Kessel sitzt im Vorlauf nach der Wärmepumpe. Erreicht die Wärmepumpe die nötige Temperatur nicht, heizt der Kessel nach. Sonst fließt das Wasser nur hindurch, was etwas Pumpendruck kostet.'))
    part(d, 'vw1', 'vw1', 'valve_3way', 430, 124)
    d.pipe('prim', 'outdoor', 'out', 'pc0', 'in', 'flow', HYB, markers=[mk(d, 'flex', 0.4)])
    d.pipe('prim2', 'pc0', 'out', 'boiler', 'l', 'flow', HYB)
    d.pipe('prim3', 'boiler', 'r', 'vw1', 'ab', 'flow', HYB)
    em = emitter(d, 'rad', 620, 112)
    hm = ('heat', 'gas', 'defrost')
    d.pipe('hflow', 'vw1', 'a', em, 'in', 'flow', hm, markers=[mk(d, 'trv', 0.6)])
    back = ret_backbone(d, modes_all=HYB)
    d.pipe('hret', em, 'out', *back, 'return', hm)
    std_dhw(d)
    d.step(T('The heat pump heats the water. PC0 moves all water in one loop.', 'Die Wärmepumpe erwärmt das Wasser. PC0 bewegt das ganze Wasser in einem Kreis.'),
           ['outdoor', 'pc0'], 'heat')
    d.step(T('The radiators give the heat to the rooms.', 'Die Heizkörper geben die Wärme an die Räume ab.'), [em], 'heat')
    d.step(T('On cold days the heat pump preheats and the boiler adds the last degrees.',
             'An kalten Tagen heizt die Wärmepumpe vor und der Kessel heizt die letzten Grad nach.'), ['pc0', 'boiler'], 'gas')
    d.step(T('For hot water VW1 switches to the tank.', 'Für Warmwasser schaltet VW1 auf den Speicher um.'), ['vw1', 'tank'], 'dhw')
    return d


# ---------------------------------------------------------------- gas boilers

def gas_boiler(d, label=None, detail=None, expl=None, x=0, y=110, w=140, h=60):
    part(d, 'gas_boiler', 'boiler', 'box', x, y, w=w, h=h, **{k: v for k, v in (('label', label), ('detail', detail), ('expl', expl)) if v})


@entry('gas-combi--direct--rad--instant',
       T('Gas combi boiler, radiators, instant hot water', 'Gas-Kombitherme, Heizkörper, Warmwasser im Durchlauf'),
       T('One wall-hung unit heats the radiators and the hot water on demand. No hot-water tank.',
         'Ein Wandgerät heizt die Heizkörper und bereitet Warmwasser bei Bedarf. Kein Warmwasserspeicher.'),
       'gas-combi', 'direct', ['rad'], 'instant', ['gas', 'combi', 'Kombitherme', 'Therme', 'Durchlauferhitzer', 'instant hot water'])
def b_combi(e):
    d = new(e)
    modes(d, GAS_MODES, ('heat', 'dhw'))
    d.modes[1]['description'] = T('The combi boiler heats drinking water on demand. Heating pauses for this time.',
                                  'Die Kombitherme erwärmt das Trinkwasser bei Bedarf. Die Heizung pausiert so lange.')
    gas_boiler(d, label=T('Combi boiler', 'Kombitherme'), detail=T('Gas', 'Gas'), h=80,
               expl=T('A gas boiler with a built-in pump, expansion vessel, diverter valve and a plate heat exchanger for hot water. When a tap opens, it stops heating and heats the drinking water.',
                      'Ein Gaskessel mit eingebauter Pumpe, Ausdehnungsgefäß, Umschaltventil und Plattenwärmetauscher für Warmwasser. Wenn ein Warmwasserhahn geöffnet wird, unterbricht er die Heizung und erwärmt das Trinkwasser.'))
    em = emitter(d, 'rad', 300, 122)
    d.pipe('hflow', 'boiler', 'r', em, 'in', 'flow', ['heat'], T('Hot water to the radiators.', 'Heißes Wasser zu den Heizkörpern.'),
           markers=[mk(d, 'trv_gen', 0.6)])
    d.node('jret', 'junction', 64, 294)
    d.pipe('hret', em, 'out', 'jret', 'r', 'return', ['heat'])
    d.pipe('ret', 'jret', 't', 'boiler', 'b', 'return', ['heat'], T('Cool water back to the boiler. A cool return lets the boiler condense and saves gas.',
                                                                    'Kühles Wasser zurück zum Kessel. Ein kühler Rücklauf lässt den Kessel kondensieren und spart Gas.'),
           markers=[mk(d, 'filter', 0.5)])
    part(d, 'main', 'main', 'box', -220, 126, w=120, h=48)
    part(d, 'taps', 'taps', 'tap', 200, 20)
    d.pipe('cold', 'main', 'r', 'boiler', 'l', 'cold', ['dhw'], T('Cold drinking water into the boiler.', 'Kaltes Trinkwasser in den Kessel.'))
    d.pipe('hot', 'boiler', 't', 'taps', 'in', 'dhw', ['dhw'], T("Hot water straight to the taps. The boiler's output limits how many taps can run at once.",
                                                                  'Warmwasser direkt zu den Zapfstellen. Die Leistung des Geräts begrenzt, wie viele Hähne gleichzeitig laufen können.'))
    d.step(T('The combi boiler heats the heating water with gas. Its internal pump moves it to the radiators.',
             'Die Kombitherme erwärmt das Heizwasser mit Gas. Ihre interne Pumpe fördert es zu den Heizkörpern.'), ['boiler', em], 'heat')
    d.step(T('The water cools in the radiators and flows back. The cooler the return, the more the boiler condenses.',
             'Das Wasser kühlt in den Heizkörpern ab und fließt zurück. Je kühler der Rücklauf, desto mehr kondensiert der Kessel.'), [em, 'jret', 'boiler'], 'heat')
    d.step(T('When a hot tap opens, the boiler switches to hot water and heats the drinking water on the fly.',
             'Wenn ein Warmwasserhahn geöffnet wird, schaltet die Kombitherme auf Warmwasser und erwärmt das Trinkwasser im Durchlauf.'), ['main', 'boiler', 'taps'], 'dhw')
    return d


def gas_system_front(d, heat_x=390):
    """Boiler, boiler pump and diverter valve along y = 140. Returns ('vw1', 'a')."""
    gas_boiler(d)
    d.node('pb', 'pump', 230, 124, label=T('Pump', 'Pumpe'),
           expl=T('The boiler pump moves water through the boiler and the system. In wall-hung boilers it is built in.',
                  'Die Kesselpumpe bewegt das Wasser durch Kessel und Anlage. In Wandkesseln ist sie eingebaut.'))
    part(d, 'vw1', 'vw1', 'valve_3way', 320, 124)
    d.pipe('prim', 'boiler', 'r', 'pb', 'in', 'flow', ['heat', 'dhw'], T('Hot water from the boiler.', 'Heißes Wasser vom Kessel.'))
    d.pipe('prim2', 'pb', 'out', 'vw1', 'ab', 'flow', ['heat', 'dhw'])
    return ('vw1', 'a')


@entry('gas-boiler--direct--rad--tank-3way',
       T('Gas boiler with diverter valve and hot-water tank', 'Gas-Brennwertkessel mit Umschaltventil und Warmwasserspeicher'),
       T('A system boiler heats the radiators directly. A 3-way valve switches to the coil of a hot-water tank.',
         'Ein Gaskessel heizt die Heizkörper direkt. Ein 3-Wege-Ventil schaltet auf die Wendel eines Warmwasserspeichers um.'),
       'gas-boiler', 'direct', ['rad'], 'tank-3way', ['gas', 'condensing', 'Brennwert', 'Umschaltventil', 'oil (same piping)'])
def b_gas_3way(e):
    d = new(e)
    modes(d, GAS_MODES, ('heat', 'dhw'))
    front = gas_system_front(d)
    em = emitter(d, 'rad', 460, 112)
    d.pipe('hflow', *front, em, 'in', 'flow', ['heat'], markers=[mk(d, 'trv_gen', 0.6)])
    back = ret_backbone(d, gen=('boiler', 'b'), modes_all=('heat', 'dhw'), jret_x=64, jv_x=194)
    d.pipe('hret', em, 'out', *back, 'return', ['heat'])
    dhw_tank(d, charge_from=('vw1', 'b'), charge_pts=[(355, 420), (280, 420), (280, 484)], ret_to=('jret', 'b'), ret_pts=[(70, 508)])
    d.step(T('The boiler heats the water with gas. The pump moves it on.', 'Der Kessel erwärmt das Wasser mit Gas. Die Pumpe fördert es weiter.'), ['boiler', 'pb'], 'heat')
    d.step(T('VW1 sends the water to the radiators.', 'VW1 schickt das Wasser zu den Heizkörpern.'), ['vw1', em], 'heat')
    d.step(T('A cool return lets the condensing boiler use the heat in its flue gas.', 'Ein kühler Rücklauf lässt den Brennwertkessel die Wärme im Abgas nutzen.'), [em, 'jv', 'jret', 'boiler'], 'heat')
    d.step(T('For hot water VW1 switches to the tank coil. Heating pauses for this time.', 'Für Warmwasser schaltet VW1 auf die Speicherwendel. Die Heizung pausiert so lange.'),
           ['vw1', 'tank'], 'dhw')
    return d


@entry('gas-boiler--direct--rad--tank-pump',
       T('Gas boiler with heating pump and tank charging pump', 'Gaskessel mit Heizkreispumpe und Speicherladepumpe'),
       T('Two pumps instead of a 3-way valve: one for the radiators and one that loads the hot-water tank. Common with floor-standing boilers.',
         'Zwei Pumpen statt 3-Wege-Ventil: eine für die Heizkörper und eine, die den Warmwasserspeicher lädt. Häufig bei Standkesseln.'),
       'gas-boiler', 'direct', ['rad'], 'tank-pump', ['gas', 'oil (same piping)', 'Speicherladepumpe', 'charging pump', 'Standkessel'])
def b_gas_pump(e):
    d = new(e)
    modes(d, GAS_MODES, ('heat', 'dhw'))
    gas_boiler(d)
    d.node('js', 'junction', 194, 134)
    d.node('pch', 'pump', 240, 124, label=T('Heating pump', 'Heizkreispumpe'),
           expl=T('The heating pump moves water to the radiators.', 'Die Heizkreispumpe fördert Wasser zu den Heizkörpern.'))
    d.node('pcl', 'pump', 240, 404, label=T('Tank pump', 'Speicherladepumpe'),
           expl=T('The tank charging pump runs only when the tank needs heat. The controller usually gives hot water priority.',
                  'Die Speicherladepumpe läuft nur, wenn der Speicher Wärme braucht. Die Regelung gibt meist dem Warmwasser Vorrang.'))
    em = emitter(d, 'rad', 400, 112)
    d.pipe('prim', 'boiler', 'r', 'js', 'l', 'flow', ['heat', 'dhw'], T('Hot water from the boiler.', 'Heißes Wasser vom Kessel.'))
    d.pipe('hflow', 'js', 'r', 'pch', 'in', 'flow', ['heat'])
    d.pipe('hflow2', 'pch', 'out', em, 'in', 'flow', ['heat'], markers=[mk(d, 'check', 0.3), mk(d, 'trv_gen', 0.8)])
    d.pipe('lflow', 'js', 'b', 'pcl', 'in', 'flow', ['dhw'])
    back = ret_backbone(d, gen=('boiler', 'b'), modes_all=('heat', 'dhw'), jret_x=64, jv_x=294)
    d.pipe('hret', em, 'out', *back, 'return', ['heat'])
    dhw_tank(d, x=360, charge_from=('pcl', 'out'), ret_to=('jret', 'b'), ret_pts=[(70, 508)],
             charge_markers=[mk(d, 'check', 0.3)])
    d.step(T('The boiler heats the water. The flow splits into two branches: one to the radiators, one to the tank.',
             'Der Kessel erwärmt das Wasser. Der Vorlauf teilt sich: ein Zweig zu den Heizkörpern, einer zum Speicher.'), ['boiler', 'js'], 'heat')
    d.step(T('The heating pump sends water to the radiators. A check valve stops water flowing backwards through the idle branch.',
             'Die Heizkreispumpe schickt Wasser zu den Heizkörpern. Ein Rückschlagventil verhindert, dass Wasser rückwärts durch den stillstehenden Zweig fließt.'), ['pch', em], 'heat')
    d.step(T('When the tank needs heat, the charging pump runs and the heating pump stops.', 'Braucht der Speicher Wärme, läuft die Speicherladepumpe und die Heizkreispumpe steht.'),
           ['js', 'pcl', 'tank', 'jret', 'boiler'], 'dhw')
    return d


@entry('gas-boiler--separator--rad-ufh--tank-3way',
       T('Gas boiler with separator, radiators and mixed floor heating', 'Gaskessel mit Weiche, Heizkörper und gemischte Fußbodenheizung'),
       T('A hydraulic separator decouples the boiler from two heating circuits. The floor heating gets a lower temperature through a mixing valve. A diverter valve loads the hot-water tank.',
         'Eine hydraulische Weiche entkoppelt den Kessel von zwei Heizkreisen. Die Fußbodenheizung bekommt über einen Mischer eine niedrigere Temperatur. Ein Umschaltventil lädt den Warmwasserspeicher.'),
       'gas-boiler', 'separator', ['rad', 'ufh'], 'tank-3way', ['gas', 'low-loss header', 'hydraulische Weiche', 'two circuits', 'mixing valve'])
def b_gas_sep(e):
    d = new(e)
    modes(d, GAS_MODES, ('heat', 'dhw'))
    front = gas_system_front(d)
    back = ret_backbone(d, gen=('boiler', 'b'), modes_all=('heat', 'dhw'), jret_x=64, jv_x=194)
    em, uf = parallel(d, front, ufh_mixed=True, separator=True, buffer_x=450, back=back, heat_modes=('heat',))
    dhw_tank(d, charge_from=('vw1', 'b'), charge_pts=[(355, 420), (280, 420), (280, 484)], ret_to=('jret', 'b'), ret_pts=[(70, 508)])
    d.step(T('The boiler and its pump feed the separator.', 'Der Kessel und seine Pumpe speisen die Weiche.'), ['boiler', 'pb', 'vw1', 'buffer'], 'heat')
    d.step(T('PC1 takes hot water to the radiators.', 'PC1 holt heißes Wasser zu den Heizkörpern.'), ['buffer', 'pc1', em], 'heat')
    d.step(T('PC2 and the mixing valve give the floor heating a lower temperature.', 'PC2 und der Mischer geben der Fußbodenheizung eine niedrigere Temperatur.'),
           ['buffer', 'jh', 'jmix', 'jby', 'pc2', uf], 'heat')
    d.step(T('For hot water VW1 switches to the tank. Heating pauses for this time.', 'Für Warmwasser schaltet VW1 auf den Speicher um. Die Heizung pausiert so lange.'),
           ['boiler', 'pb', 'vw1', 'tank'], 'dhw')
    return d


# ---------------------------------------------------------------- other sources

@entry('biomass--buffer-parallel--rad--tank-pump',
       T('Pellet or log boiler with buffer', 'Pellet- oder Scheitholzkessel mit Pufferspeicher'),
       T('The boiler burns in long cycles and loads a large buffer. A return temperature valve protects the boiler from condensation and tar.',
         'Der Kessel brennt in langen Zyklen und lädt einen großen Puffer. Eine Rücklaufanhebung schützt den Kessel vor Kondensat und Teer.'),
       'biomass', 'buffer-parallel', ['rad'], 'tank-pump', ['pellet', 'wood', 'Holz', 'Rücklaufanhebung', 'return temperature raise'])
def b_biomass(e):
    d = new(e)
    d.mode('heat', T('Heating', 'Heizen'), T('The boiler loads the buffer. The radiators draw from the buffer.', 'Der Kessel lädt den Puffer. Die Heizkörper entnehmen aus dem Puffer.'))
    d.mode('dhw', T('Hot water', 'Warmwasser'), T('The tank pump loads the hot-water tank from the buffer.', 'Die Speicherladepumpe lädt den Warmwasserspeicher aus dem Puffer.'))
    bm = ['heat', 'dhw']
    gas_boiler(d, label=T('Pellet boiler', 'Pelletkessel'), detail=T('or log boiler', 'oder Scheitholzkessel'),
               expl=T('The boiler burns pellets or logs. It works best at full power in long cycles, so it loads a buffer. Log boilers also need a thermal discharge safety valve that cools the boiler with mains water if it overheats.',
                      'Der Kessel verbrennt Pellets oder Holzscheite. Er arbeitet am besten mit voller Leistung in langen Zyklen und lädt deshalb einen Puffer. Scheitholzkessel brauchen außerdem eine thermische Ablaufsicherung, die den Kessel bei Überhitzung mit Leitungswasser kühlt.'))
    d.node('pk', 'pump', 170, 124, label=T('Boiler pump', 'Kesselpumpe'),
           expl=T('Moves water through the boiler loop and into the buffer.', 'Fördert Wasser durch den Kesselkreis und in den Puffer.'))
    d.node('jf', 'junction', 264, 134)
    part(d, 'buffer_parallel', 'buffer', 'buffer_tank', 360, 116, label=T('Buffer', 'Pufferspeicher'), detail=T('Large', 'Groß'),
         expl=T('Pellet boilers need about 20 to 30 litres per kW, log boilers 50 litres or more. The buffer stores the heat of a whole burn and gives it to the house over hours.',
                'Pelletkessel brauchen etwa 20 bis 30 Liter pro kW, Scheitholzkessel 50 Liter oder mehr. Der Puffer speichert die Wärme eines ganzen Abbrands und gibt sie über Stunden an das Haus ab.'))
    d.node('jrr', 'junction', 264, 206)
    d.pipe('bflow', 'boiler', 'r', 'pk', 'in', 'flow', bm, markers=[mk(d, 'safety_heat', 0.5)])
    d.pipe('bflow2', 'pk', 'out', 'jf', 'l', 'flow', bm)
    d.pipe('bflow3', 'jf', 'r', 'buffer', 'l1', 'flow', bm)
    d.pipe('bret', 'buffer', 'l2', 'jrr', 'r', 'return', bm)
    d.pipe('bret2', 'jrr', 'l', 'boiler', 'b', 'return', bm,
           markers=[d.marker(T('Return temperature raise', 'Rücklaufanhebung'),
                             T('A thermostatic 3-way valve where the bypass joins. It keeps the boiler return above about 55 °C. This prevents condensation and tar in the boiler.',
                               'Ein thermostatisches 3-Wege-Ventil an der Einmündung des Bypasses. Es hält den Kesselrücklauf über etwa 55 °C. Das verhindert Kondensat und Teer im Kessel.'), 0.1),
                    d.marker(*M_FILTER_BOILER, 0.7)])
    d.pipe('raise', 'jf', 'b', 'jrr', 't', 'flow', bm,
           T('While the buffer return is cold, hot flow water is mixed into the boiler return through this bypass.',
             'Solange der Pufferrücklauf kalt ist, wird über diesen Bypass heißes Vorlaufwasser in den Kesselrücklauf gemischt.'))
    part(d, 'vessel', 'vessel', 'expansion_vessel', 210, 250)
    d.pipe('exp', 'vessel', 'p', 'jrr', 'b', 'other', [])
    d.node('jh', 'junction', 460, 134)
    d.node('jmix', 'junction', 494, 134)
    d.node('jby', 'junction', 494, 206)
    part(d, 'pc1', 'pc1', 'pump', 530, 124, label=T('PC1', 'PC1'),
         expl=T('The heating pump moves mixed water from the buffer to the radiators.', 'Die Heizkreispumpe fördert gemischtes Wasser aus dem Puffer zu den Heizkörpern.'))
    em = emitter(d, 'rad', 650, 112, expl=T('The radiators give heat to the rooms. The mixing valve sets their flow temperature.',
                                             'Die Heizkörper geben Wärme an die Räume ab. Der Mischer regelt ihre Vorlauftemperatur.'))
    d.pipe('sec1', 'buffer', 'r1', 'jh', 'l', 'flow', bm)
    d.pipe('sec2', 'jh', 'r', 'jmix', 'l', 'flow', ['heat'],
           markers=[d.marker(T('Mixing valve', 'Mischer'),
                             T('The buffer top can be 70 to 90 °C. The 3-way mixing valve blends in return water, so the radiators get only the temperature they need.',
                               'Oben im Puffer können 70 bis 90 °C sein. Der 3-Wege-Mischer mischt Rücklaufwasser bei, so bekommen die Heizkörper nur die nötige Temperatur.'), 0.8)])
    d.pipe('sec3', 'jmix', 'r', 'pc1', 'in', 'flow', ['heat'])
    d.pipe('sec4', 'pc1', 'out', em, 'in', 'flow', ['heat'], markers=[mk(d, 'trv_gen', 0.5)])
    d.pipe('secret', em, 'out', 'jby', 'r', 'return', ['heat'])
    d.pipe('secret2', 'jby', 'l', 'buffer', 'r2', 'return', ['heat'])
    d.pipe('bypass', 'jby', 't', 'jmix', 'b', 'return', ['heat'], T('Return water for the mixing valve.', 'Rücklaufwasser für den Mischer.'))
    d.node('pcl', 'pump', 500, 284, label=T('Tank pump', 'Ladepumpe'),
           expl=T('The tank charging pump loads the hot-water tank with hot water from the top of the buffer.', 'Die Speicherladepumpe lädt den Warmwasserspeicher mit heißem Wasser aus dem oberen Teil des Puffers.'))
    d.pipe('lflow', 'jh', 'b', 'pcl', 'in', 'flow', ['dhw'])
    dhw_tank(d, x=600, charge_from=('pcl', 'out'), ret_to=('buffer', 'b'), ret_pts=[(395, 508)], charge_markers=[mk(d, 'check', 0.3)])
    d.edges[-1]['data']['explanation'] = T('Cooled water from the coil back into the bottom of the buffer.', 'Abgekühltes Wasser von der Wendel zurück unten in den Puffer.')
    d.step(T('The boiler burns at full power. The boiler pump loads the buffer.', 'Der Kessel brennt mit voller Leistung. Die Kesselpumpe lädt den Puffer.'), ['boiler', 'pk', 'buffer'], 'heat')
    d.step(T('While the return is cold, the return temperature raise mixes hot water into it.', 'Solange der Rücklauf kalt ist, mischt die Rücklaufanhebung heißes Wasser bei.'),
           ['boiler', 'pk', 'jf', 'jrr', 'raise'], 'heat')
    d.step(T('PC1 takes water from the buffer to the radiators, also when the fire is out. The mixing valve sets the temperature.',
             'PC1 holt Wasser aus dem Puffer zu den Heizkörpern, auch wenn das Feuer aus ist. Der Mischer regelt die Temperatur.'),
           ['buffer', 'jh', 'jmix', 'jby', 'pc1', em], 'heat')
    d.step(T('The tank pump loads the hot-water tank from the top of the buffer.', 'Die Ladepumpe lädt den Warmwasserspeicher aus dem oberen Teil des Puffers.'),
           ['jh', 'pcl', 'tank', 'buffer'], 'dhw')
    return d


@entry('district--indirect--rad--tank-3way',
       T('District heating substation, radiators', 'Fernwärme-Übergabestation, Heizkörper'),
       T('A plate heat exchanger separates the district heating network from the house. The house side works like a boiler system. Many stations heat the hot water with a second exchanger instead.',
         'Ein Plattenwärmetauscher trennt das Fernwärmenetz vom Haus. Die Hausseite funktioniert wie eine Kesselanlage. Viele Stationen bereiten das Warmwasser stattdessen über einen zweiten Wärmetauscher.'),
       'district', 'indirect', ['rad'], 'tank-3way', ['district heating', 'Fernwärme', 'substation', 'Übergabestation', 'indirect connection'])
def b_district(e):
    d = new(e)
    d.mode('heat', T('Heating', 'Heizen'), T('District heat heats the rooms.', 'Die Fernwärme heizt die Räume.'))
    d.mode('dhw', T('Hot water', 'Warmwasser'), T('District heat loads the hot-water tank. The diverter valve sends the heating water to the tank, so heating pauses.',
                                                   'Die Fernwärme lädt den Warmwasserspeicher. Das Umschaltventil leitet das Heizwasser zum Speicher, die Heizung pausiert.'))
    dm = ('heat', 'dhw')
    box(d, 'network', 0, 110, 140, 60, T('District heating', 'Fernwärme'), T('Network', 'Netz'),
        T('Hot water from the district heating network, often 70 to 110 °C. The utility owns the network.',
          'Heißes Wasser aus dem Fernwärmenetz, oft 70 bis 110 °C. Das Netz gehört dem Versorger.'))
    box(d, 'hx', 230, 110, 120, 60, T('Heat exchanger', 'Wärmetauscher'), T('Plate type', 'Plattenwärmetauscher'),
        T('Network water and house water flow on two sides of thin plates. Heat passes, water does not.',
          'Netzwasser und Hauswasser fließen auf zwei Seiten dünner Platten. Die Wärme geht hindurch, das Wasser nicht.'))
    d.pipe('nflow', 'network', 'r', 'hx', 'l', 'flow', dm, T('Network supply.', 'Netzvorlauf.'),
           markers=[d.marker(T('Shut-off and strainer', 'Absperrung und Schmutzfänger'),
                             T('Shut-off valves and a strainer at the house entry. They belong to the utility.',
                               'Absperrarmaturen und Schmutzfänger am Hauseintritt. Sie gehören dem Versorger.'), 0.2),
                    d.marker(T('Differential pressure controller', 'Differenzdruckregler'),
                             T('Keeps the pressure difference across the station constant, whatever the network pressure does.',
                               'Hält den Differenzdruck über der Station konstant, egal wie sich der Netzdruck ändert.'), 0.5),
                    d.marker(T('Control valve and heat meter', 'Regelventil und Wärmezähler'),
                             T('The motorised control valve sets how much network water flows, based on the outdoor temperature. A safety temperature limiter closes it if the house water gets too hot. The heat meter measures the heat for the bill.',
                               'Das motorische Regelventil bestimmt je nach Außentemperatur, wie viel Netzwasser fließt. Ein Sicherheitstemperaturbegrenzer schließt es, wenn das Hauswasser zu heiß wird. Der Wärmezähler misst die Wärme für die Abrechnung.'), 0.8)])
    d.pipe('nret', 'hx', 't', 'network', 't', 'return', dm,
           T('Cooled network water goes back. Utilities want a low return temperature.', 'Abgekühltes Netzwasser geht zurück. Versorger wollen eine niedrige Rücklauftemperatur.'),
           points=[(290, 90), (70, 90)])
    d.node('pb', 'pump', 380, 124, label=T('Pump', 'Pumpe'), expl=T('The heating pump moves the house heating water.', 'Die Heizungspumpe fördert das Heizungswasser im Haus.'))
    d.node('vw1', 'valve_3way', 470, 124, label=T('VW1', 'VW1'), expl=T('The diverter valve switches between heating and the hot-water tank.', 'Das Umschaltventil schaltet zwischen Heizung und Warmwasserspeicher um.'))
    d.pipe('prim', 'hx', 'r', 'pb', 'in', 'flow', dm)
    d.pipe('prim2', 'pb', 'out', 'vw1', 'ab', 'flow', dm)
    em = emitter(d, 'rad', 620, 112)
    d.pipe('hflow', 'vw1', 'a', em, 'in', 'flow', ['heat'], markers=[mk(d, 'trv_gen', 0.6)])
    back = ret_backbone(d, gen=('hx', 'b'), modes_all=dm, jret_x=284)
    d.pipe('hret', em, 'out', *back, 'return', ['heat'])
    dhw_tank(d, x=360, charge_from=('vw1', 'b'), charge_pts=[(505, 420), (340, 420), (340, 484)], ret_to=('jret', 'b'), ret_pts=[(290, 508)])
    d.step(T('Hot network water flows through the heat exchanger and back to the network.', 'Heißes Netzwasser fließt durch den Wärmetauscher und zurück ins Netz.'),
           ['network', 'hx'], 'heat')
    d.step(T('On the house side a pump moves the heated water to the radiators.', 'Auf der Hausseite fördert eine Pumpe das erwärmte Wasser zu den Heizkörpern.'), ['hx', 'pb', 'vw1', em], 'heat')
    d.step(T('For hot water VW1 switches to the tank.', 'Für Warmwasser schaltet VW1 auf den Speicher um.'), ['hx', 'pb', 'vw1', 'tank'], 'dhw')
    d.step(T('A cool house return keeps the network return cool. Some utilities charge more for a warm return.',
             'Ein kühler Hausrücklauf hält den Netzrücklauf kühl. Manche Versorger berechnen mehr für einen warmen Rücklauf.'), ['jret', 'hx', 'network'], 'heat')
    return d


def main(out):
    os.makedirs(out, exist_ok=True)
    index = []
    for e in CATALOG:
        d = e['build'](e)
        d.write(out)
        index.append({k: v for k, v in e.items() if k != 'build'} | {'file': f"{e['id']}.json"})
    with open(f'{out}/index.json', 'w') as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(len(index), 'diagrams')


if __name__ == '__main__':
    main(sys.argv[1])
