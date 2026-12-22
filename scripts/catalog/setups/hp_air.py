"""Air heat pumps, monoblock."""
from base import HEATING, HPM, box, emitter, entry, new, parallel, std_dhw
from common import HP_MODES, dhw_tank, hp_front, modes, ret_backbone, std_hp_steps
from lib import T
from parts import mk, part


def direct(d, kind, cool=False):
    m = HPM + (('cool',) if cool else ())
    modes(d, HP_MODES, m)
    heat_modes = HEATING + (('cool',) if cool else ())
    start = hp_front(d, modes_all=m)
    em = emitter(d, kind, 620, 112)
    d.pipe('hflow', *start, em, 'in', 'flow', heat_modes,
           T('Water from the heat pump goes straight to the heating, without a buffer.',
             'Das Wasser von der Wärmepumpe geht direkt in die Heizung, ohne Puffer.'),
           markers=[mk(d, 'trv' if kind == 'rad' else 'limiter_direct', 0.6)])
    back = ret_backbone(d, modes_all=m)
    d.pipe('hret', em, 'out', *back, 'return', heat_modes,
           T('All the water flows through the heating. Enough radiators or loops must stay open for the minimum flow of the heat pump. One small room may not be enough.',
             'Das ganze Wasser fließt durch die Heizung. Genug Heizkörper oder Kreise müssen offen bleiben, damit der Mindestvolumenstrom der Wärmepumpe reicht. Ein kleiner Raum genügt oft nicht.'))
    if cool:
        d.edges[-1]['data']['modes'] = list(heat_modes)
        d.edges[[e['id'] for e in d.edges].index('ret2')]['data']['modes'] = list(heat_modes)
    std_dhw(d)
    return em


@entry('hp-air--direct--rad--tank-3way', T('No buffer', 'Ohne Puffer'),
       T('Heat pump direct to radiators, hot-water tank', 'Wärmepumpe direkt auf Heizkörper, Warmwasserspeicher'),
       T('No buffer. The heat pump flow goes straight through the radiators. A 3-way valve switches to the hot-water tank.',
         'Kein Puffer. Das Wasser der Wärmepumpe fließt direkt durch die Heizkörper. Ein 3-Wege-Ventil schaltet auf den Warmwasserspeicher um.'),
       'hp-air', 'direct', ['rad'], 'tank-3way', ['monoblock', 'no-buffer', 'reference room'])
def b_direct_rad(e):
    d = new(e)
    em = direct(d, 'rad')
    std_hp_steps(d, [em], emit='rad', extra=[(T('Without a buffer the water flows straight to the radiators. This gives the lowest flow temperature, but the radiator valves must stay mostly open.',
                                    'Ohne Puffer fließt das Wasser direkt zu den Heizkörpern. Das ergibt die niedrigste Vorlauftemperatur, aber die Heizkörperventile müssen weitgehend offen bleiben.'),
                                  ['vw1', em], 'heat')])
    return d


@entry('hp-air--direct--ufh--tank-3way', T('No buffer, floor heating', 'Ohne Puffer, Fußbodenheizung'),
       T('Heat pump direct to floor heating, hot-water tank', 'Wärmepumpe direkt auf Fußbodenheizung, Warmwasserspeicher'),
       T('No buffer. Open floor loops hold much water and act as the buffer. Cooling through the floor is possible.',
         'Kein Puffer. Offene Fußbodenkreise enthalten viel Wasser und wirken als Puffer. Kühlen über den Boden ist möglich.'),
       'hp-air', 'direct', ['ufh'], 'tank-3way', ['monoblock', 'no-buffer', 'cooling', 'floor heating', 'Fußbodenheizung'])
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


@entry('hp-air--direct-overflow--rad--tank-3way', T('No buffer, with overflow valve', 'Ohne Puffer, mit Überströmventil'),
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
           markers=[mk(d, 'overflow')])
    std_dhw(d)
    std_hp_steps(d, [em], emit='rad')
    d.steps.insert(2, {'text': T('If the radiator valves close, the overflow valve opens and keeps the water moving. It adds hardly any water volume.',
                                 'Wenn die Heizkörperventile schließen, öffnet das Überströmventil und hält das Wasser in Bewegung. Zusätzliches Wasservolumen bringt es kaum.'),
                       'focus': ['bypass']})
    return d


OVERFLOW = T('This bypass only carries water when room valves close and the pressure rises. The buffer stays in the loop, so its water keeps moving too.',
             'Dieser Bypass führt nur Wasser, wenn Raumventile schließen und der Druck steigt. Der Puffer bleibt im Kreis, sein Wasser bewegt sich also mit.')


def series_return(d, kind):
    modes(d, HP_MODES, HPM)
    start = hp_front(d)
    d.node('jf', 'junction', 674, 134)
    em = emitter(d, kind, 760, 112)
    d.pipe('hflow', *start, 'jf', 'l', 'flow', HEATING)
    d.pipe('hflow2', 'jf', 'r', em, 'in', 'flow', HEATING, markers=[mk(d, 'trv' if kind == 'rad' else 'limiter_direct', 0.5)])
    part(d, 'buffer_series_ret', 'buffer', 'buffer_tank', 560, 204)
    d.node('jr', 'junction', 674, 222)
    d.pipe('hret', em, 'out', 'jr', 'r', 'return', HEATING)
    d.pipe('hret2', 'jr', 'l', 'buffer', 'r1', 'return', HEATING,
           T('The return water enters the buffer at the top. A series buffer adds water, but it does not secure the minimum flow. The overflow valve does that.',
             'Das Rücklaufwasser tritt oben in den Puffer ein. Ein Reihenpuffer bringt Wasser, sichert aber nicht den Mindestvolumenstrom. Das macht das Überströmventil.'))
    d.pipe('bypass', 'jf', 'b', 'jr', 't', 'flow', [], OVERFLOW, markers=[mk(d, 'overflow')])
    back = ret_backbone(d)
    d.pipe('bufret', 'buffer', 'l2', *back, 'return', HEATING,
           T('It leaves at the bottom and flows on to the heat pump.', 'Es verlässt ihn unten und fließt weiter zur Wärmepumpe.'))
    std_dhw(d)
    std_hp_steps(d, [em], emit=kind, defrost_focus=('outdoor', 'pc0', 'buffer'),
                 extra=[(T('The buffer sits in the return. All water flows through it, and there is only one pump. It adds volume for defrost and fewer starts.',
                           'Der Puffer sitzt im Rücklauf. Das ganze Wasser fließt hindurch, es gibt nur eine Pumpe. Er bringt Volumen für das Abtauen und weniger Starts.'),
                         ['buffer', em], 'heat')])
    return d


@entry('hp-air--buffer-series-return--rad--tank-3way', T('Series buffer in the return', 'Reihenpuffer im Rücklauf'),
       T('Heat pump with series buffer in the return, radiators', 'Wärmepumpe mit Reihenpuffer im Rücklauf, Heizkörper'),
       T('One pump only. The buffer in the return adds water for defrost and fewer starts. An overflow valve secures the minimum flow.',
         'Nur eine Pumpe. Der Puffer im Rücklauf bringt Wasser für das Abtauen und weniger Starts. Ein Überströmventil sichert den Mindestvolumenstrom.'),
       'hp-air', 'buffer-series-return', ['rad'], 'tank-3way', ['monoblock', 'series buffer', 'Reihenpuffer'])
def b_series_ret_rad(e):
    return series_return(new(e), 'rad')


@entry('hp-air--buffer-series-return--ufh--tank-3way', T('Series buffer in the return, floor heating', 'Reihenpuffer im Rücklauf, Fußbodenheizung'),
       T('Heat pump with series buffer in the return, floor heating', 'Wärmepumpe mit Reihenpuffer im Rücklauf, Fußbodenheizung'),
       T('One pump only. For floor heating with room thermostats that can close many loops. An overflow valve secures the minimum flow.',
         'Nur eine Pumpe. Für Fußbodenheizungen mit Raumthermostaten, die viele Kreise schließen können. Ein Überströmventil sichert den Mindestvolumenstrom.'),
       'hp-air', 'buffer-series-return', ['ufh'], 'tank-3way', ['monoblock', 'series buffer', 'Reihenpuffer', 'floor heating', 'Fußbodenheizung'])
def b_series_ret_ufh(e):
    return series_return(new(e), 'ufh')


@entry('hp-air--buffer-series-flow--rad--tank-3way', T('Series buffer in the flow', 'Reihenpuffer im Vorlauf'),
       T('Heat pump with series buffer in the flow, radiators', 'Wärmepumpe mit Reihenpuffer im Vorlauf, Heizkörper'),
       T('One pump only. The warm buffer in the flow gives water for defrost. An overflow valve secures the minimum flow.',
         'Nur eine Pumpe. Der warme Puffer im Vorlauf liefert Wasser für das Abtauen. Ein Überströmventil sichert den Mindestvolumenstrom.'),
       'hp-air', 'buffer-series-flow', ['rad'], 'tank-3way', ['monoblock', 'series buffer', 'Reihenpuffer'])
def b_series_flow(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    start = hp_front(d)
    part(d, 'buffer_series_flow', 'buffer', 'buffer_tank', 540, 116)
    d.node('jf', 'junction', 664, 134)
    em = emitter(d, 'rad', 750, 112)
    d.pipe('hflow', *start, 'buffer', 'l1', 'flow', HEATING, T('Warm heating water enters the buffer at the top.', 'Warmes Heizwasser tritt oben in den Puffer ein.'))
    d.pipe('hflow2', 'buffer', 'r2', 'jf', 'l', 'flow', HEATING, T('The water leaves the buffer at the bottom.', 'Das Wasser verlässt den Puffer unten.'))
    d.pipe('hflow3', 'jf', 'r', em, 'in', 'flow', HEATING, markers=[mk(d, 'trv', 0.5)])
    back = ret_backbone(d)
    d.node('jr', 'junction', 664, 294)
    d.pipe('hret', em, 'out', 'jr', 'r', 'return', HEATING)
    d.pipe('hret2', 'jr', 'l', *back, 'return', HEATING)
    d.pipe('bypass', 'jf', 'b', 'jr', 't', 'flow', [], OVERFLOW, markers=[mk(d, 'overflow')])
    std_dhw(d)
    std_hp_steps(d, [em], emit='rad', defrost_focus=('outdoor', 'pc0', 'buffer'),
                 extra=[(T('All water passes through the buffer in the flow. Its warm water softens the temperature drop during defrost.',
                           'Das ganze Wasser fließt durch den Puffer im Vorlauf. Sein warmes Wasser mildert beim Abtauen den Temperaturabfall.'),
                         ['buffer', em], 'heat')])
    return d


@entry('hp-air--buffer-2pipe--rad--tank-3way', T('2-pipe buffer, second pump', '2-Rohr-Puffer, zweite Pumpe'),
       T('Heat pump with 2-pipe buffer (buffer in bypass)', 'Wärmepumpe mit Parallelpuffer im Bypass (2-Rohr-Anschluss)'),
       T('The heating draws straight from the heat pump flow. The buffer hangs between two tees and only takes or gives the difference between the two pumps.',
         'Die Heizung entnimmt direkt aus dem Wärmepumpen-Vorlauf. Der Puffer hängt zwischen zwei T-Stücken und nimmt oder gibt nur die Differenz der beiden Pumpen.'),
       'hp-air', 'buffer-2pipe', ['rad'], 'tank-3way', ['monoblock', '2-pipe buffer', 'Bypasspuffer', 'Parallelpuffer', 'two pumps', 'Siegenthaler'])
def b_2pipe(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    start = hp_front(d)
    d.node('jf', 'junction', 540, 134)
    part(d, 'pc1', 'pc1', 'pump', 620, 124, expl=T('PC1 pumps water to the radiators. It draws straight from the heat pump flow at the tee. The control stops it while the heat pump makes hot water.',
                                                  'PC1 pumpt Wasser zu den Heizkörpern. Sie entnimmt direkt am T-Stück aus dem Wärmepumpen-Vorlauf. Die Regelung stoppt sie, solange die Wärmepumpe Warmwasser bereitet.'))
    em = emitter(d, 'rad', 730, 112)
    part(d, 'buffer_parallel', 'buffer', 'buffer_tank', 580, 164, detail=T('In bypass', 'Im Bypass'),
         expl=T('The buffer hangs between a tee in the flow and a tee in the return. Water only flows through it when PC0 and PC1 move different amounts. It also keeps the heat pump flow up when the radiator valves close.',
                'Der Puffer hängt zwischen einem T-Stück im Vorlauf und einem im Rücklauf. Wasser fließt nur hindurch, wenn PC0 und PC1 unterschiedlich viel fördern. Er hält außerdem den Volumenstrom der Wärmepumpe, wenn die Heizkörperventile schließen.'))
    d.node('jr', 'junction', 540, 294)
    d.pipe('hflow', *start, 'jf', 'l', 'flow', HEATING, markers=[mk(d, 'check')])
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
                 defrost_text=T('In defrost the heat pump takes heat back from the water. The buffer only helps as far as PC0 and PC1 move different amounts.',
                                'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Wasser zurück. Der Puffer hilft nur so weit, wie PC0 und PC1 unterschiedlich viel fördern.'),
                 extra=[(T('PC1 draws straight from the heat pump flow. Only the difference between PC0 and PC1 passes through the buffer.',
                                    'PC1 entnimmt direkt aus dem Wärmepumpen-Vorlauf. Nur die Differenz zwischen PC0 und PC1 fließt durch den Puffer.'),
                                  ['jf', 'jr', 'buffer', 'pc1'], 'heat')])
    return d


@entry('hp-air--buffer-parallel--rad--tank-3way', T('Parallel buffer, second pump', 'Parallelpuffer, zweite Pumpe'),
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


@entry('hp-air--buffer-parallel--rad-ufh--tank-3way', T('Parallel buffer, 2 circuits', 'Parallelpuffer, 2 Heizkreise'),
       T('Heat pump with parallel buffer, radiators and mixed floor heating', 'Wärmepumpe mit Parallelpuffer, Heizkörper und gemischte Fußbodenheizung'),
       T('Two heating circuits at different temperatures: radiators direct with PC1, floor heating through a mixing valve with PC2.',
         'Zwei Heizkreise mit unterschiedlicher Temperatur: Heizkörper direkt mit PC1, Fußbodenheizung über einen Mischer mit PC2.'),
       'hp-air', 'buffer-parallel', ['rad', 'ufh'], 'tank-3way', ['monoblock', 'parallel buffer', 'two circuits', 'mixing valve'])
def b_parallel_mixed(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    front = hp_front(d)
    back = ret_backbone(d)
    em, uf = parallel(d, front, ufh_mixed=True, back=back, sec_modes=HPM)
    std_dhw(d)
    d.modes[1]['description'] = T('The heat pump heats the hot-water tank. Radiators and floor heating keep running from the buffer.',
                                  'Die Wärmepumpe lädt den Warmwasserspeicher. Heizkörper und Fußbodenheizung laufen weiter über den Puffer.')
    std_hp_steps(d, [em, uf], emit='both', defrost_focus=('outdoor', 'pc0', 'buffer'),
                 defrost_text=T('In defrost the heat pump takes heat back from the water, mostly from the buffer, to melt ice on the outdoor unit.',
                                'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Wasser zurück, vor allem aus dem Puffer, um das Eis an der Außeneinheit zu schmelzen.'),
                 extra=[
        (T('PC0 loads the buffer. The buffer decouples the heat pump from the two heating circuits.',
           'PC0 lädt den Puffer. Der Puffer entkoppelt die Wärmepumpe von den beiden Heizkreisen.'), ['buffer', 'pc0'], 'heat'),
        (T('The mixing valve blends return water into the floor heating flow. The heat pump must still make the higher radiator temperature.',
           'Der Mischer mischt Rücklaufwasser in den Vorlauf der Fußbodenheizung. Die Wärmepumpe muss trotzdem die höhere Heizkörpertemperatur erzeugen.'),
         ['mixer', 'jby', 'pc2', uf], 'heat')])
    return d


@entry('hp-air--separator--rad-ufh--tank-3way', T('Separator, 2 circuits', 'Hydraulische Weiche, 2 Heizkreise'),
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
    std_hp_steps(d, [em, uf], emit='both', defrost_focus=('outdoor', 'pc0', 'separator'),
                 defrost_text=T('In defrost the heat pump takes heat back from the water. The separator holds almost no water, so the heat comes from the circuits and the rooms may cool briefly.',
                                'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Wasser zurück. Die Weiche speichert fast kein Wasser, die Wärme kommt also aus den Heizkreisen. Die Räume können kurz auskühlen.'),
                 extra=[
        (T('The separator connects the heat pump loop and the heating circuits with almost no pressure loss. Each side has its own pump.',
           'Die Weiche verbindet Wärmepumpenkreis und Heizkreise fast ohne Druckverlust. Jede Seite hat eine eigene Pumpe.'), ['separator', 'pc0', 'pc1', 'pc2'], 'heat')])
    return d


@entry('hp-air--buffer-parallel--rad--fresh-water-station', T('Buffer with fresh-water station', 'Puffer mit Frischwasserstation'),
       T('Heat pump with buffer and fresh-water station', 'Wärmepumpe mit Puffer und Frischwasserstation'),
       T('No hot-water tank. A station heats drinking water on demand with heat from the hot top of the buffer. The cooler lower zone feeds the radiators.',
         'Kein Warmwasserspeicher. Eine Station erwärmt Trinkwasser bei Bedarf mit Wärme aus dem heißen oberen Teil des Puffers. Die kühlere untere Zone versorgt die Heizkörper.'),
       'hp-air', 'buffer-parallel', ['rad'], 'fresh-water-station', ['monoblock', 'parallel buffer', 'Pufferspeicher', 'Frischwasserstation', 'fresh water station', 'hygienic'])
def b_fws(e):
    d = new(e)
    d.mode('heat', *HP_MODES['heat'])
    d.mode('dhw', T('Hot water', 'Warmwasser'), T('The heat pump loads the top of the buffer. When a tap opens, the station heats the drinking water with it.',
                                                   'Die Wärmepumpe lädt den oberen Teil des Puffers. Öffnet ein Hahn, erwärmt die Station damit das Trinkwasser.'))
    d.mode('defrost', *HP_MODES['defrost'])
    front = hp_front(d)
    d._n['heater']['data']['explanation'] = T('An electric heater in the flow pipe. It helps on very cold days. Its heat costs three to four times as much as heat pump heat.',
                                              'Ein Elektro-Heizstab im Vorlauf. Er hilft an sehr kalten Tagen. Seine Wärme kostet drei- bis viermal so viel wie Wärmepumpenwärme.')
    back = ret_backbone(d, ret2_dhw=True)
    d.node('buffer', 'combi_tank', 640, 104, label=T('Buffer', 'Puffer'), detail=T('2 zones', '2 Zonen'),
           expl=T('The top zone stores heat for hot water, usually at 50 °C or more. The lower zone serves the heating at a lower temperature.',
                  'Die obere Zone speichert Wärme für Warmwasser, meist mit 50 °C oder mehr. Die untere Zone versorgt die Heizung mit niedrigerer Temperatur.'))
    d._n['vw1']['data']['explanation'] = T('VW1 sends the heating water to the hot-water zone or to the heating zone of the buffer.',
                                            'VW1 schickt das Heizwasser in die Warmwasserzone oder in die Heizungszone des Puffers.')
    part(d, 'vw1', 'vw2', 'valve_3way', 500, 246, label=T('VW2', 'VW2'),
         expl=T('VW2 switches together with VW1. It takes the return from the zone that is being heated, so the other zone keeps its layers.',
                'VW2 schaltet zusammen mit VW1. Es holt den Rücklauf aus der Zone, die gerade geladen wird. So bleibt die Schichtung der anderen Zone erhalten.'))
    d.pipe('charge1', *front, 'buffer', 'l1', 'flow', ['dhw'], T('Hot heating water into the top zone.', 'Heißes Heizwasser in die obere Zone.'))
    d.pipe('charge2', 'buffer', 'l2', 'vw2', 'a', 'return', ['dhw'], T('Return from just below the hot-water zone.', 'Rücklauf direkt unter der Warmwasserzone.'),
           points=[(590, 172.4), (590, 262)])
    d.pipe('hcharge1', 'vw1', 'b', 'buffer', 'l3', 'flow', HEATING, T('Warm heating water into the heating zone.', 'Warmes Heizwasser in die Heizungszone.'))
    d.pipe('hcharge2', 'buffer', 'l4', 'vw2', 'b', 'return', HEATING, T('Return from the bottom of the buffer.', 'Rücklauf unten aus dem Puffer.'),
           points=[(615, 262.4), (615, 300), (535, 300)])
    d.pipe('hret2', 'vw2', 'ab', *back, 'return', HPM)
    part(d, 'mixer', 'mixer', 'mixing_valve', 840, 200,
         expl=T('The mixing valve blends in return water, so the radiators never get the hot temperature meant for tap water.',
                'Der Mischer mischt Rücklaufwasser bei. So bekommen die Heizkörper nie die hohe Temperatur, die für das Trinkwasser gedacht ist.'))
    d.node('jby', 'junction', 869, 256)
    part(d, 'pc1', 'pc1', 'pump', 950, 200)
    em = emitter(d, 'rad', 1070, 188)
    d.pipe('sec1', 'buffer', 'r3', 'mixer', 'hot', 'flow', HPM)
    d.pipe('sec2', 'mixer', 'mix', 'pc1', 'in', 'flow', HPM)
    d.pipe('sec3', 'pc1', 'out', em, 'in', 'flow', HPM, markers=[mk(d, 'trv', 0.5)])
    d.pipe('secret', em, 'out', 'jby', 'r', 'return', HPM)
    d.pipe('secret2', 'jby', 'l', 'buffer', 'r4', 'return', HPM)
    d.pipe('bypass', 'jby', 't', 'mixer', 'cold', 'return', HPM, T('Return water for the mixing valve.', 'Rücklaufwasser für den Mischer.'))
    d.node('fws', 'heat_exchanger', 870, 30, label=T('Fresh-water station', 'Frischwasserstation'), detail=T('Plate heat exchanger', 'Plattenwärmetauscher'),
           expl=T('It heats drinking water only when a tap is open. It has its own small pump. No warm drinking water is stored, which helps against legionella.',
                  'Sie erwärmt Trinkwasser nur, wenn ein Hahn offen ist. Sie hat eine eigene kleine Pumpe. Es wird kein warmes Trinkwasser gespeichert, das hilft gegen Legionellen.'))
    d.pipe('fws1', 'buffer', 'r1', 'fws', 'a1', 'flow', HPM, T('Hot heating water to the station. It flows only while a tap is open.', 'Heißes Heizwasser zur Station. Es fließt nur, solange ein Hahn offen ist.'),
           points=[(810, 125.6), (810, 50)])
    d.pipe('fws2', 'fws', 'a2', 'buffer', 'b2', 'return', HPM,
           T('Cooled heating water goes to the bottom of the buffer. A cold return keeps the layers in the buffer.',
             'Abgekühltes Heizwasser geht unten in den Puffer. Ein kalter Rücklauf erhält die Schichtung im Puffer.'),
           points=[(828, 90), (828, 320), (738, 320)])
    part(d, 'taps', 'taps', 'tap', 1070, 30)
    part(d, 'main', 'main', 'box', 1070, 90, w=120, h=48)
    d.pipe('hot', 'fws', 'b1', 'taps', 'in', 'dhw', HPM, T('Freshly heated drinking water to the taps.', 'Frisch erwärmtes Trinkwasser zu den Zapfstellen.'))
    d.pipe('cold', 'main', 'l', 'fws', 'b2', 'cold', HPM, T('Cold drinking water into the station.', 'Kaltes Trinkwasser in die Station.'),
           markers=[d.marker(T('Shut-off, check valve and filter', 'Absperrung, Rückflussverhinderer, Filter'),
                             T('They protect the station and the house pipes.', 'Sie schützen die Station und die Hausleitungen.'))])
    d.step(T('The heat pump warms the heating water. VW1 and VW2 choose which zone of the buffer it heats.',
             'Die Wärmepumpe erwärmt das Heizwasser. VW1 und VW2 wählen, welche Zone des Puffers sie lädt.'), ['outdoor', 'pc0', 'vw1', 'vw2', 'buffer'], 'heat')
    d.step(T('PC1 takes water from the lower zone to the radiators. The mixing valve sets the temperature.',
             'PC1 holt Wasser aus der unteren Zone zu den Heizkörpern. Der Mischer stellt die Temperatur ein.'), ['buffer', 'mixer', 'jby', 'pc1', em], 'heat')
    d.step(T('For hot water both valves switch. Only the top zone gets hot.', 'Für Warmwasser schalten beide Ventile um. Nur die obere Zone wird heiß.'),
           ['vw1', 'buffer', 'vw2'], 'dhw')
    d.step(T('When a tap opens, the station heats drinking water with heat from the top zone.', 'Öffnet ein Hahn, erwärmt die Station Trinkwasser mit Wärme aus der oberen Zone.'),
           ['buffer', 'fws', 'main', 'taps'], 'dhw')
    d.step(T('In defrost the heat pump takes heat back from the lower zone. The radiators keep running from the buffer.',
             'Beim Abtauen holt sich die Wärmepumpe Wärme aus der unteren Zone zurück. Die Heizkörper laufen über den Puffer weiter.'), ['outdoor', 'pc0', 'buffer'], 'defrost')
    return d


@entry('hp-air--direct--rad--dhw-heat-pump', T('Heating only, own hot-water heat pump', 'Nur Heizung, eigene Warmwasser-Wärmepumpe'),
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
        T('A small heat pump on the tank. It takes heat from the air of the room it stands in and cools that room. It needs a condensate drain. Many models also have a heating rod.',
          'Eine kleine Wärmepumpe am Speicher. Sie nimmt Wärme aus der Luft des Aufstellraums, oft dem Keller, und kühlt diesen Raum etwas ab. Sie braucht einen Kondensatablauf. Viele Geräte haben zusätzlich einen Heizstab.'))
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


@entry('hp-air--direct--rad-ufh--tank-3way', T('No buffer, radiators and floor heating', 'Ohne Puffer, Heizkörper und Fußbodenheizung'),
       T('Heat pump direct to radiators and floor heating, one temperature', 'Wärmepumpe direkt auf Heizkörper und Fußbodenheizung, eine Temperatur'),
       T('Radiators and floor loops share one circuit and one flow temperature. There is no mixing valve and no second pump.',
         'Heizkörper und Fußbodenkreise teilen sich einen Kreis und eine Vorlauftemperatur. Es gibt keinen Mischer und keine zweite Pumpe.'),
       'hp-air', 'direct', ['rad', 'ufh'], 'tank-3way',
       ['monoblock', 'no-buffer', 'one heating circuit', 'ein Heizkreis', 'floor heating', 'Fußbodenheizung', 'radiators', 'Heizkörper'])
def b_direct_both(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    start = hp_front(d)
    d.node('jh', 'junction', 560, 134)
    em = emitter(d, 'rad', 640, 112)
    uf = emitter(d, 'ufh', 830, 112)
    d.pipe('hflow', *start, 'jh', 'l', 'flow', HEATING,
           T('One flow pipe feeds radiators and floor heating. Both get the same temperature.',
             'Ein Vorlauf versorgt Heizkörper und Fußbodenheizung. Beide bekommen dieselbe Temperatur.'))
    d.pipe('hflowrad', 'jh', 'r', em, 'in', 'flow', HEATING,
           T('Branch to the radiators, in parallel to the floor heating.', 'Abzweig zu den Heizkörpern, parallel zur Fußbodenheizung.'),
           markers=[mk(d, 'trv', 0.5)])
    d.pipe('hflowufh', 'jh', 't', uf, 'in', 'flow', HEATING,
           T('Branch to the floor manifold. Flow limiters set the water amount for each loop.',
             'Abzweig zum Fußbodenverteiler. Durchflussbegrenzer stellen die Wassermenge je Kreis ein.'),
           points=[(566, 75), (800, 75), (800, 140)],
           markers=[d.marker(T('Flow limiters', 'Durchflussmengenbegrenzer'),
                             T('Each loop gets its set amount of water. Some loops stay always open, so the heat pump keeps enough flow.',
                               'Jeder Kreis bekommt seine eingestellte Wassermenge. Einige Kreise bleiben immer offen, damit die Wärmepumpe genug Durchfluss hat.'), 0.55), mk(d, 'limiter_direct', 0.75)])
    back = ret_backbone(d)
    d.node('jr', 'junction', 704, 294)
    d.pipe('radret', em, 'out', 'jr', 't', 'return', HEATING,
           T('Cooled water from the radiators.', 'Abgekühltes Wasser aus den Heizkörpern.'))
    d.pipe('ufhret', uf, 'out', 'jr', 'r', 'return', HEATING,
           T('Cooled water from the floor loops.', 'Abgekühltes Wasser aus den Fußbodenkreisen.'), points=[(900, 300)],
           markers=[d.marker(T('Return temperature limiter', 'Rücklauftemperaturbegrenzer'),
                             T('Only needed if a floor loop would get too warm. Never fit one on every loop.',
                               'Nur nötig, wenn ein Fußbodenkreis zu warm würde. Nie an jedem Kreis einbauen.'), 0.2)])
    d.pipe('hret', 'jr', 'l', *back, 'return', HEATING,
           T('Both returns join and flow back to the heat pump.', 'Beide Rückläufe vereinen sich und fließen zurück zur Wärmepumpe.'))
    std_dhw(d)
    std_hp_steps(d, [em, uf], emit='both', extra=[
        (T('The water splits at a tee. Radiators and floor loops get the same flow temperature.',
           'Das Wasser teilt sich an einem T-Stück. Heizkörper und Fußbodenkreise bekommen dieselbe Vorlauftemperatur.'), ['jh', em, uf], 'heat'),
        (T('Balancing sets the water amount for each radiator and loop. Without it some rooms stay cold.',
           'Der hydraulische Abgleich stellt die Wassermenge je Heizkörper und Kreis ein. Ohne ihn bleiben manche Räume kalt.'), ['hflowrad', 'hflowufh'], 'heat')])
    return d


@entry('hp-air--combi-tank--rad--combi-tank', T('Combi tank for heating and hot water', 'Kombispeicher für Heizung und Warmwasser'),
       T('Heat pump with combi tank for heating and hot water', 'Wärmepumpe mit Kombispeicher für Heizung und Warmwasser'),
       T('One tall tank does both jobs. An inner tank at the top holds drinking water. Heating water around the bottom works as buffer.',
         'Ein hoher Speicher erfüllt beide Aufgaben. Oben sitzt ein Innenspeicher mit Trinkwasser. Unten dient Heizwasser als Puffer.'),
       'hp-air', 'combi-tank', ['rad'], 'combi-tank',
       ['monoblock', 'combi tank', 'tank-in-tank', 'Kombispeicher', 'Tank-in-Tank', 'Kombipuffer', 'two valves', 'zwei Umschaltventile'])
def b_combi(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    d.modes[1]['description'] = T('The heat pump heats only the upper zone of the combi tank. The radiators can keep drawing from below.',
                                  'Die Wärmepumpe lädt nur die obere Zone im Kombispeicher. Die Heizkörper können unten weiter Wärme entnehmen.')
    start = hp_front(d)
    d._n['vw1']['data']['explanation'] = T('This 3-way valve in the flow picks the zone. It switches together with VW2.',
                                           'Dieses 3-Wege-Ventil im Vorlauf wählt die Zone. Es schaltet gemeinsam mit VW2 um.')
    d.node('combi', 'combi_tank', 600, 150, label=T('Combi tank', 'Kombispeicher'), detail=T('Tank in tank', 'Tank-in-Tank'),
           expl=T('An inner drinking water tank sits in the upper part. Heating water surrounds it. The lower part is the heating buffer.',
                  'Im oberen Teil sitzt ein Innenspeicher für Trinkwasser. Heizwasser umgibt ihn. Der untere Teil ist der Heizungspuffer.'))
    d.pipe('charge', 'vw1', 'b', 'combi', 'l1', 'flow', ['dhw'],
           T('Hot heating water flows into the top and warms the inner tank.', 'Heißes Heizwasser fließt oben ein und erwärmt den Innenspeicher.'),
           points=[(465, 171.6)])
    d.pipe('hflow', *start, 'combi', 'l3', 'flow', HEATING,
           T('Heating water from the heat pump enters the top of the lower zone.', 'Heizwasser von der Wärmepumpe tritt oben in die untere Zone ein.'),
           points=[(530, 140), (530, 261.6)])
    part(d, 'vw1', 'vw2', 'valve_3way', 450, 344, label=T('VW2', 'VW2'),
         expl=T('This valve in the return switches together with VW1. It stops cold water from the bottom mixing the hot zone.',
                'Dieses Ventil im Rücklauf schaltet gemeinsam mit VW1 um. So durchmischt kein kaltes Wasser von unten die heiße Zone.'))
    back = ret_backbone(d, jv_x=344, ret2_dhw=True)
    d.pipe('chargeret', 'combi', 'l2', 'vw2', 'a', 'return', ['dhw'],
           T('During hot water heating the return leaves above the heating zone.', 'Beim Warmwasserladen verlässt der Rücklauf den Speicher oberhalb der Heizzone.'),
           points=[(575, 218.4), (575, 360)])
    d.pipe('bufret', 'combi', 'l4', 'vw2', 'b', 'return', HEATING,
           T('During heating the return leaves at the very bottom.', 'Beim Heizen verlässt der Rücklauf den Speicher ganz unten.'),
           points=[(590, 308.4), (590, 400), (485, 400)])
    d.pipe('hret', 'vw2', 'ab', *back, 'return', HPM,
           T('Water flows from VW2 back to the heat pump.', 'Das Wasser fließt von VW2 zurück zur Wärmepumpe.'),
           points=[(420, 360), (420, 300)])
    part(d, 'pc1', 'pc1', 'pump', 780, 245.6,
         expl=T('PC1 pumps water from the lower zone to the radiators.', 'PC1 pumpt Wasser aus der unteren Zone zu den Heizkörpern.'))
    em = emitter(d, 'rad', 890, 233.6)
    d.pipe('sec1', 'combi', 'r3', 'pc1', 'in', 'flow', HPM,
           T('The heating takes water from the top of the lower zone, never from the hot top.',
             'Die Heizung entnimmt oben aus der unteren Zone, nie aus der heißen Zone.'))
    d.pipe('sec2', 'pc1', 'out', em, 'in', 'flow', HPM, markers=[mk(d, 'trv', 0.5)])
    d.pipe('secret', em, 'out', 'combi', 'r4', 'return', HPM,
           T('Cooled radiator water returns into the bottom of the tank.', 'Abgekühltes Heizkörperwasser fließt unten in den Speicher zurück.'),
           points=[(960, 308.4)])
    part(d, 'taps', 'taps', 'tap', 890, 151.6)
    part(d, 'main', 'main', 'box', 760, 390, w=120, h=48)
    all_modes = list(HPM)
    d.pipe('hot', 'combi', 'r1', 'taps', 'in', 'dhw', all_modes,
           T('Warm drinking water leaves the top of the inner tank.', 'Warmes Trinkwasser verlässt den Innenspeicher oben.'))
    d.pipe('cold', 'main', 'l', 'combi', 'b1', 'cold', all_modes,
           T('Cold water flows into the bottom of the inner tank.', 'Kaltwasser fließt unten in den Innenspeicher.'),
           points=[(642, 414)], markers=[mk(d, 'safety_dhw')])
    std_hp = [
        (T('The outdoor unit takes heat from the air. PC0 pumps the water through it.',
           'Die Außeneinheit nimmt Wärme aus der Luft auf. PC0 pumpt das Wasser hindurch.'), ['outdoor', 'pc0'], 'heat'),
        (T('For heating, VW1 and VW2 connect the heat pump with the lower zone.',
           'Zum Heizen verbinden VW1 und VW2 die Wärmepumpe mit der unteren Zone.'), ['vw1', 'hflow', 'bufret', 'vw2'], 'heat'),
        (T('PC1 takes water from the lower zone to the radiators.', 'PC1 holt Wasser aus der unteren Zone zu den Heizkörpern.'), ['combi', 'pc1', em], 'heat'),
        (T('When the upper zone gets too cold, both valves switch over to it.',
           'Wird die obere Zone zu kalt, schalten beide Ventile auf sie um.'), ['vw1', 'vw2', 'charge', 'chargeret'], 'dhw'),
        (T('Drinking water warms up in the inner tank and flows to the taps.',
           'Das Trinkwasser erwärmt sich im Innenspeicher und fließt zu den Zapfstellen.'), ['combi', 'hot', 'taps'], 'dhw'),
        (T('For defrost the heat pump takes heat from the lower zone. The water keeps its direction.',
           'Zum Abtauen nimmt die Wärmepumpe Wärme aus der unteren Zone. Die Fließrichtung bleibt gleich.'), ['outdoor', 'combi'], 'defrost'),
    ]
    for s in std_hp:
        d.step(*s)
    return d


@entry('hp-air--heat-exchanger--rad--tank-3way', T('Glycol circuit with heat exchanger', 'Glykolkreis mit Wärmetauscher'),
       T('Heat pump with plate heat exchanger (glycol circuit)', 'Wärmepumpe mit Systemtrennung (Glykolkreis und Wärmetauscher)'),
       T('Water with antifreeze runs between outdoor unit and house. A plate heat exchanger passes the heat to the heating water.',
         'Zwischen Außeneinheit und Haus fließt Wasser mit Frostschutz. Ein Plattenwärmetauscher übergibt die Wärme an das Heizwasser.'),
       'hp-air', 'heat-exchanger', ['rad'], 'tank-3way',
       ['monoblock', 'glycol', 'Glykol', 'antifreeze', 'Frostschutz', 'system separation', 'Systemtrennung', 'Plattenwärmetauscher'])
def b_exchanger(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    part(d, 'air_hp', 'outdoor', 'heat_pump', 0, 122,
         expl=T('The outdoor unit takes heat from the air. Its built-in pump moves the water with antifreeze.',
                'Die Außeneinheit nimmt Wärme aus der Luft auf. Ihre eingebaute Pumpe bewegt das Wasser mit Frostschutz.'))
    d.node('indoor', 'frame', 225, 80, label=T('Indoor module', 'Innenmodul'), w=465, h=140)
    d.node('hx', 'heat_exchanger', 240, 120, label=T('Heat exchanger', 'Wärmetauscher'), detail=T('Plates', 'Platten'),
           expl=T('Heat passes through thin metal plates. The glycol mix and the heating water never mix.',
                  'Die Wärme geht durch dünne Metallplatten. Glykolgemisch und Heizwasser mischen sich nie.'))
    d.pipe('prim', 'outdoor', 'out', 'hx', 'a1', 'other', HPM,
           T('Warm water with antifreeze flows into the house.', 'Warmes Wasser mit Frostschutz fließt ins Haus.'),
           markers=[mk(d, 'flex', 0.25), d.marker(T('Safety valve and air vent (glycol)', 'Sicherheitsventil und Entlüfter (Glykol)'),
                             T('The glycol circuit is closed and needs its own safety parts. Check the maker manual.',
                               'Der Glykolkreis ist geschlossen und braucht eigene Sicherheitsteile. Die Herstelleranleitung zeigt welche.'), 0.7)])
    d.node('jg', 'junction', 184, 174)
    d.pipe('primret', 'hx', 'a2', 'jg', 'r', 'other', HPM,
           T('Cooled mix leaves the heat exchanger.', 'Das abgekühlte Gemisch verlässt den Wärmetauscher.'))
    d.pipe('primret2', 'jg', 'l', 'outdoor', 'in', 'other', HPM,
           T('The cooled mix returns to the outdoor unit.', 'Das abgekühlte Gemisch fließt zurück zur Außeneinheit.'),
           points=[(165, 180), (165, 164)],
           markers=[d.marker(T('Fill and drain taps', 'Füll- und Entleerhähne'),
                             T('The installer fills the glycol mix here. The mix needs a check from time to time.',
                               'Hier füllt der Fachbetrieb das Glykolgemisch ein. Das Gemisch muss man ab und zu prüfen.'), 0.5)])
    part(d, 'vessel', 'vessel_glycol', 'expansion_vessel', 130, 240, label=T('Glycol vessel', 'Gefäß Glykol'),
         expl=T('The glycol circuit has its own expansion vessel. It takes up the extra volume when the mix warms up.',
                'Der Glykolkreis hat ein eigenes Ausdehnungsgefäß. Es nimmt das zusätzliche Volumen beim Erwärmen auf.'))
    d.pipe('expg', 'vessel_glycol', 'p', 'jg', 'b', 'other', [])
    part(d, 'pc1', 'pc1', 'pump', 390, 124,
         expl=T('This second pump moves the heating water. Without it nothing flows behind the heat exchanger.',
                'Diese zweite Pumpe bewegt das Heizwasser. Ohne sie fließt hinter dem Wärmetauscher nichts.'))
    part(d, 'heater', 'heater', 'heater', 490, 124)
    part(d, 'vw1', 'vw1', 'valve_3way', 610, 124)
    d.pipe('sec1', 'hx', 'b1', 'pc1', 'in', 'flow', HPM, T('Warmed heating water leaves the heat exchanger.', 'Erwärmtes Heizwasser verlässt den Wärmetauscher.'),
           markers=[mk(d, 'safety_heat')])
    d.pipe('sec2', 'pc1', 'out', 'heater', 'in', 'flow', HPM)
    d.pipe('sec3', 'heater', 'out', 'vw1', 'ab', 'flow', HPM)
    em = emitter(d, 'rad', 730, 112)
    d.pipe('hflow', 'vw1', 'a', em, 'in', 'flow', HEATING, markers=[mk(d, 'trv', 0.5)])
    back = ret_backbone(d, gen=('hx', 'b2'), jret_x=374, jv_x=524)
    d.pipe('hret', em, 'out', *back, 'return', HEATING)
    dhw_tank(d, x=500, charge_from=('vw1', 'b'), charge_pts=[(645, 420), (480, 420), (480, 484)], ret_to=('jret', 'b'), ret_pts=[(380, 508)])
    d.step(T('The outdoor unit heats a closed circuit filled with water and antifreeze.',
             'Die Außeneinheit erwärmt einen geschlossenen Kreis mit Wasser und Frostschutz.'), ['outdoor', 'prim'], 'heat')
    d.step(T('The plate heat exchanger passes the heat to the heating water. The two liquids never mix.',
             'Der Plattenwärmetauscher übergibt die Wärme an das Heizwasser. Die beiden Flüssigkeiten mischen sich nie.'), ['hx', 'primret', 'primret2'], 'heat')
    d.step(T('The second pump PC1 moves the heating water to the radiators.', 'Die zweite Pumpe PC1 bewegt das Heizwasser zu den Heizkörpern.'),
           ['pc1', 'vw1', em], 'heat')
    d.step(T('For hot water the valve VW1 switches over to the tank coil.', 'Für Warmwasser schaltet das Ventil VW1 auf die Speicherwendel um.'),
           ['vw1', 'tank'], 'dhw')
    d.step(T('The pipes outside hold antifreeze. With the right mix they do not freeze, even if the power fails.',
             'Die Leitungen draußen enthalten Frostschutz. Bei richtiger Mischung frieren sie auch bei Stromausfall nicht ein.'), ['outdoor', 'prim', 'primret2'], 'heat')
    d.step(T('In defrost the heat comes back through the exchanger from the heating water.',
             'Beim Abtauen kommt die Wärme über den Wärmetauscher aus dem Heizwasser zurück.'), ['outdoor', 'hx'], 'defrost')
    return d


@entry('hp-air--direct--ufh--electric', T('Heating only, electric water heaters', 'Nur Heizung, Durchlauferhitzer'),
       T('Heat pump for heating only, electric instant water heaters', 'Wärmepumpe nur für Heizung, Warmwasser mit elektrischen Durchlauferhitzern'),
       T('The heat pump only heats the rooms. Electric heaters near the taps warm the drinking water. There is no hot water tank.',
         'Die Wärmepumpe heizt nur die Räume. Elektrogeräte nahe den Zapfstellen erwärmen das Trinkwasser. Es gibt keinen Warmwasserspeicher.'),
       'hp-air', 'direct', ['ufh'], 'electric',
       ['monoblock', 'no-buffer', 'instant water heater', 'Durchlauferhitzer', 'no tank', 'ohne Warmwasserspeicher', 'Fußbodenheizung'])
def b_electric(e):
    d = new(e)
    d.mode('heat', *HP_MODES['heat'])
    d.mode('dhw', T('Hot water', 'Warmwasser'), T('An open tap starts the electric heater. Heating keeps running.',
                                                   'Ein offener Hahn startet den Durchlauferhitzer. Die Heizung läuft weiter.'))
    d.mode('defrost', *HP_MODES['defrost'])
    start = hp_front(d, dhw=False, modes_all=HPM)
    d._n['heater']['data']['explanation'] = T('An electric heater in the flow pipe. It helps on very cold days.',
                                              'Ein Elektro-Heizstab im Vorlauf. Er hilft an sehr kalten Tagen.')
    em = emitter(d, 'ufh', 520, 112)
    d.pipe('hflow', *start, em, 'in', 'flow', HPM,
           T('Water from the heat pump goes straight to the floor loops.', 'Das Wasser der Wärmepumpe fließt direkt in die Fußbodenkreise.'),
           markers=[mk(d, 'limiter_direct', 0.6)])
    back = ret_backbone(d, modes_all=HPM, ret2_dhw=True)
    d.pipe('hret', em, 'out', *back, 'return', HPM,
           T('Enough loops must stay open for the minimum flow of the heat pump. One loop is often not enough.', 'Genug Kreise müssen für den Mindestvolumenstrom der Wärmepumpe offen bleiben. Ein Kreis genügt oft nicht.'))
    part(d, 'main', 'main', 'box', 120, 420, w=120, h=48)
    d.node('jc', 'junction', 304, 438)
    d.node('dwh1', 'heater', 400, 428, label=T('Bath heater', 'DLE Bad'),
           expl=T('A large electric instant heater near the shower. It needs its own strong power supply.',
                  'Ein großer Durchlauferhitzer nahe der Dusche. Er braucht einen eigenen starken Stromanschluss.'))
    d.node('dwh2', 'heater', 400, 508, label=T('Sink heater', 'DLE Küche'),
           expl=T('A small electric heater at the kitchen or WC sink.', 'Ein kleines Elektrogerät am Küchen- oder WC-Becken.'))
    d.node('taps', 'tap', 580, 424, label=T('Shower', 'Dusche'), expl=T('Shower and bath.', 'Dusche und Bad.'))
    d.node('taps2', 'tap', 580, 504, label=T('Kitchen tap', 'Küchenhahn'), expl=T('Kitchen or WC tap.', 'Hahn in Küche oder WC.'))
    am = list(HPM)
    d.pipe('cold', 'main', 'r', 'jc', 'l', 'cold', am, T('Cold water from the house supply.', 'Kaltwasser aus dem Hausanschluss.'))
    d.pipe('cold1', 'jc', 'r', 'dwh1', 'in', 'cold', am, T('Cold water into the bathroom heater.', 'Kaltwasser zum Gerät im Bad.'))
    d.pipe('cold2', 'jc', 'b', 'dwh2', 'in', 'cold', am, T('Cold water into the small heater.', 'Kaltwasser zum kleinen Gerät.'))
    d.pipe('hot', 'dwh1', 'out', 'taps', 'in', 'dhw', am, T('Warm drinking water on a short way to the shower.', 'Warmes Trinkwasser auf kurzem Weg zur Dusche.'))
    d.pipe('hot2', 'dwh2', 'out', 'taps2', 'in', 'dhw', am, T('Warm drinking water to the kitchen tap.', 'Warmes Trinkwasser zum Küchenhahn.'))
    d.step(T('The outdoor unit takes heat from the air. PC0 pumps the water through it.',
             'Die Außeneinheit nimmt Wärme aus der Luft auf. PC0 pumpt das Wasser hindurch.'), ['outdoor', 'pc0'], 'heat')
    d.step(T('The floor gives the heat to the rooms. The heat pump does nothing else.', 'Der Boden gibt die Wärme an die Räume ab. Mehr macht die Wärmepumpe nicht.'),
           [em, 'hflow'], 'heat')
    d.step(T('When a tap opens, the heater next to it starts.', 'Geht ein Hahn auf, startet das Gerät daneben.'), ['main', 'jc', 'dwh1', 'dwh2'], 'dhw')
    d.step(T('It warms the water while it flows. Heating and tap water share no pipes.',
             'Es erwärmt das Wasser im Durchfluss. Heizung und Trinkwasser teilen keine Leitung.'), ['dwh1', 'taps', 'dwh2', 'taps2'], 'dhw')
    d.step(T('In defrost the heat pump takes heat from the floor water.', 'Beim Abtauen nimmt die Wärmepumpe Wärme aus dem Bodenwasser.'),
           ['outdoor', 'pc0'], 'defrost')
    return d
