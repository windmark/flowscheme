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
    d.steps.insert(2, {'text': T('If the radiator valves close, the overflow valve opens and keeps the water moving. It adds hardly any water volume. Some makers fit a small extra volume in the return for this.',
                                 'Wenn die Heizkörperventile schließen, öffnet das Überströmventil und hält das Wasser in Bewegung. Zusätzliches Wasservolumen bringt es kaum. Manche Hersteller setzen dafür ein kleines Zusatzvolumen in den Rücklauf.'),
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
       T('One pump only. The buffer in the flow adds water for defrost. An overflow valve secures the minimum flow.',
         'Nur eine Pumpe. Der Puffer im Vorlauf bringt Wasser für das Abtauen. Ein Überströmventil sichert den Mindestvolumenstrom.'),
       'hp-air', 'buffer-series-flow', ['rad'], 'tank-3way', ['monoblock', 'series buffer', 'Reihenpuffer'])
def b_series_flow(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    start = hp_front(d)
    part(d, 'buffer_series_flow', 'buffer', 'buffer_tank', 540, 116)
    d.node('jf', 'junction', 664, 134)
    em = emitter(d, 'rad', 750, 112)
    d.pipe('hflow', *start, 'buffer', 'l2', 'flow', HEATING, T('Warm heating water enters the buffer low on the side.', 'Warmes Heizwasser tritt unten seitlich in den Puffer ein.'))
    d.pipe('hflow2', 'buffer', 'r1', 'jf', 'l', 'flow', HEATING, T('The water leaves the buffer at the top, where it is warmest.', 'Das Wasser verlässt den Puffer oben, wo es am wärmsten ist.'))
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
    part(d, 'pc1', 'pc1', 'pump', 620, 124, expl=T('The heating pump moves water to the radiators. It draws straight from the heat pump flow at the tee. Depending on the control it rests while the heat pump makes hot water.',
                                                  'Die Heizkreispumpe fördert Wasser zu den Heizkörpern. Sie entnimmt direkt am T-Stück aus dem Wärmepumpen-Vorlauf. Je nach Regelung ruht sie, solange die Wärmepumpe Warmwasser bereitet.'))
    em = emitter(d, 'rad', 730, 112)
    part(d, 'buffer_parallel', 'buffer', 'buffer_tank', 580, 164, detail=T('In bypass', 'Im Bypass'),
         expl=T('The buffer hangs between a tee in the flow and a tee in the return. Water only flows through it when the primary pump and the heating pump move different amounts. It also keeps the heat pump flow up when the radiator valves close.',
                'Der Puffer hängt zwischen einem T-Stück im Vorlauf und einem im Rücklauf. Wasser fließt nur hindurch, wenn die Primärpumpe und die Heizkreispumpe unterschiedlich viel fördern. Er hält außerdem den Volumenstrom der Wärmepumpe, wenn die Heizkörperventile schließen.'))
    d.node('jr', 'junction', 540, 294)
    d.pipe('hflow', *start, 'jf', 'l', 'flow', HEATING, markers=[mk(d, 'check')])
    d.pipe('hflow2', 'jf', 'r', 'pc1', 'in', 'flow', HEATING)
    d.pipe('hflow3', 'pc1', 'out', em, 'in', 'flow', HEATING, markers=[mk(d, 'trv', 0.5)])
    d.pipe('hret', em, 'out', 'jr', 'r', 'return', HEATING)
    back = ret_backbone(d)
    d.pipe('hret2', 'jr', 'l', *back, 'return', HEATING)
    d.pipe('bufin', 'jf', 'b', 'buffer', 'l1', 'flow', HEATING,
           T('If the primary pump moves more water than the heating pump, the extra water flows into the buffer. If it moves less, the buffer gives water to the radiators.',
             'Fördert die Primärpumpe mehr Wasser als die Heizkreispumpe, fließt der Überschuss in den Puffer. Fördert sie weniger, gibt der Puffer Wasser an die Heizkörper ab.'))
    d.pipe('bufout', 'buffer', 'l2', 'jr', 't', 'return', HEATING)
    std_dhw(d)
    d.modes[1]['description'] = T('The heat pump heats the hot-water tank. Heating usually pauses for this time.',
                                  'Die Wärmepumpe lädt den Warmwasserspeicher. Die Heizung pausiert meist so lange.')
    std_hp_steps(d, [em], emit='rad', defrost_focus=('outdoor', 'pc0', 'buffer', 'pc1'),
                 defrost_text=T('In defrost the heat pump takes heat back from the water. The buffer only helps as far as the primary pump and the heating pump move different amounts.',
                                'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Wasser zurück. Der Puffer hilft nur so weit, wie die Primärpumpe und die Heizkreispumpe unterschiedlich viel fördern.'),
                 extra=[(T('The heating pump draws straight from the heat pump flow. Only the difference between the primary pump and the heating pump passes through the buffer.',
                                    'Die Heizkreispumpe entnimmt direkt aus dem Wärmepumpen-Vorlauf. Nur die Differenz zwischen der Primärpumpe und der Heizkreispumpe fließt durch den Puffer.'),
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
                 extra=[(T('The primary pump loads the buffer. The heating pump takes water from the buffer to the radiators. When the two flows differ, hot and cool water mix in the buffer.',
                                           'Die Primärpumpe lädt den Puffer. Die Heizkreispumpe fördert Wasser aus dem Puffer zu den Heizkörpern. Wenn die beiden Volumenströme sich unterscheiden, mischt sich warmes und kühles Wasser im Puffer.'),
                                         ['buffer', 'pc0', 'pc1'], 'heat')])
    return d


@entry('hp-air--buffer-parallel--rad-ufh--tank-3way', T('Parallel buffer, 2 circuits', 'Parallelpuffer, 2 Heizkreise'),
       T('Heat pump with parallel buffer, radiators and mixed floor heating', 'Wärmepumpe mit Parallelpuffer, Heizkörper und gemischte Fußbodenheizung'),
       T('Two heating circuits at different temperatures: radiators direct with the heating pump, floor heating through a mixing valve with the floor pump.',
         'Zwei Heizkreise mit unterschiedlicher Temperatur: Heizkörper direkt mit der Heizkreispumpe, Fußbodenheizung über einen Mischer mit der Fußbodenpumpe.'),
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
        (T('The primary pump loads the buffer. The buffer decouples the heat pump from the two heating circuits.',
           'Die Primärpumpe lädt den Puffer. Der Puffer entkoppelt die Wärmepumpe von den beiden Heizkreisen.'), ['buffer', 'pc0'], 'heat'),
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
    d._n['vw1']['data']['explanation'] = T('The 3-way valve sends the heating water to the hot-water zone or to the heating zone of the buffer.',
                                            'Das 3-Wege-Ventil schickt das Heizwasser in die Warmwasserzone oder in die Heizungszone des Puffers.')
    part(d, 'vw1', 'vw2', 'valve_3way', 500, 246, label=T('Return valve', 'Rücklaufventil'),
         expl=T('The return valve switches together with the 3-way valve. It takes the return from the zone that is being heated, so the other zone keeps its layers.',
                'Das Rücklaufventil schaltet zusammen mit dem 3-Wege-Ventil. Es holt den Rücklauf aus der Zone, die gerade geladen wird. So bleibt die Schichtung der anderen Zone erhalten.'))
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
    d.pipe('fws2', 'fws', 'a2', 'buffer', 'r2', 'return', HPM,
           T('Cooled heating water goes back to the bottom of the hot-water zone, about halfway up the buffer.',
             'Abgekühltes Heizwasser fließt unten in die Warmwasserzone zurück, etwa auf halber Höhe des Puffers.'),
           points=[(828, 90), (828, 172.4)])
    part(d, 'taps', 'taps', 'tap', 1070, 30)
    part(d, 'main', 'main', 'box', 1070, 90, w=120, h=48)
    d.pipe('hot', 'fws', 'b1', 'taps', 'in', 'dhw', HPM, T('Freshly heated drinking water to the taps.', 'Frisch erwärmtes Trinkwasser zu den Zapfstellen.'))
    d.pipe('cold', 'main', 'l', 'fws', 'b2', 'cold', HPM, T('Cold drinking water into the station.', 'Kaltes Trinkwasser in die Station.'),
           markers=[d.marker(T('Shut-off, check valve and filter', 'Absperrung, Rückflussverhinderer, Filter'),
                             T('They protect the station and the house pipes.', 'Sie schützen die Station und die Hausleitungen.'))])
    d.step(T('The heat pump warms the heating water. The 3-way valve and the return valve choose which zone of the buffer it heats.',
             'Die Wärmepumpe erwärmt das Heizwasser. Das 3-Wege-Ventil und das Rücklaufventil wählen, welche Zone des Puffers sie lädt.'), ['outdoor', 'pc0', 'vw1', 'vw2', 'buffer'], 'heat')
    d.step(T('The heating pump takes water from the lower zone to the radiators. The mixing valve sets the temperature.',
             'Die Heizkreispumpe fördert Wasser aus der unteren Zone zu den Heizkörpern. Der Mischer stellt die Temperatur ein.'), ['buffer', 'mixer', 'jby', 'pc1', em], 'heat')
    d.step(T('For hot water both valves switch. Only the top zone gets hot.', 'Für Warmwasser schalten beide Ventile um. Nur die obere Zone wird heiß.'),
           ['vw1', 'buffer', 'vw2'], 'dhw')
    d.step(T('When a tap opens, the station heats drinking water with heat from the top zone.', 'Öffnet ein Hahn, erwärmt die Station Trinkwasser mit Wärme aus der oberen Zone.'),
           ['buffer', 'fws', 'main', 'taps'], 'dhw')
    d.step(T('In defrost the heat pump takes heat back from the lower zone. The radiators keep running from the buffer.',
             'Beim Abtauen holt sich die Wärmepumpe Wärme aus der unteren Zone zurück. Die Heizkörper laufen über den Puffer weiter.'), ['outdoor', 'pc0', 'buffer'], 'defrost')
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
    d._n['vw1']['data']['explanation'] = T('This 3-way valve in the flow picks the zone. It switches together with the return valve.',
                                           'Dieses 3-Wege-Ventil im Vorlauf wählt die Zone. Es schaltet gemeinsam mit dem Rücklaufventil um.')
    d.node('combi', 'combi_tank', 600, 150, label=T('Combi tank', 'Kombispeicher'), detail=T('Tank in tank', 'Tank-in-Tank'),
           expl=T('An inner drinking water tank sits in the upper part. Heating water surrounds it. The lower part is the heating buffer.',
                  'Im oberen Teil sitzt ein Innenspeicher für Trinkwasser. Heizwasser umgibt ihn. Der untere Teil ist der Heizungspuffer.'))
    d.pipe('charge', 'vw1', 'b', 'combi', 'l1', 'flow', ['dhw'],
           T('Hot heating water flows into the top and warms the inner tank.', 'Heißes Heizwasser fließt oben ein und erwärmt den Innenspeicher.'),
           points=[(465, 171.6)])
    d.pipe('hflow', *start, 'combi', 'l3', 'flow', HEATING,
           T('Heating water from the heat pump enters the top of the lower zone.', 'Heizwasser von der Wärmepumpe tritt oben in die untere Zone ein.'),
           points=[(530, 140), (530, 261.6)])
    part(d, 'vw1', 'vw2', 'valve_3way', 450, 344, label=T('Return valve', 'Rücklaufventil'),
         expl=T('This valve in the return switches together with the 3-way valve. It stops cold water from the bottom mixing the hot zone.',
                'Dieses Ventil im Rücklauf schaltet gemeinsam mit dem 3-Wege-Ventil um. So durchmischt kein kaltes Wasser von unten die heiße Zone.'))
    back = ret_backbone(d, jv_x=344, ret2_dhw=True)
    d.pipe('chargeret', 'combi', 'l2', 'vw2', 'a', 'return', ['dhw'],
           T('During hot water heating the return leaves above the heating zone.', 'Beim Warmwasserladen verlässt der Rücklauf den Speicher oberhalb der Heizzone.'),
           points=[(575, 218.4), (575, 360)])
    d.pipe('bufret', 'combi', 'l4', 'vw2', 'b', 'return', HEATING,
           T('During heating the return leaves at the very bottom.', 'Beim Heizen verlässt der Rücklauf den Speicher ganz unten.'),
           points=[(590, 308.4), (590, 400), (485, 400)])
    d.pipe('hret', 'vw2', 'ab', *back, 'return', HPM,
           T('Water flows from the return valve back to the heat pump.', 'Das Wasser fließt vom Rücklaufventil zurück zur Wärmepumpe.'),
           points=[(420, 360), (420, 300)])
    part(d, 'pc1', 'pc1', 'pump', 780, 245.6,
         expl=T('The heating pump moves water from the lower zone to the radiators.', 'Die Heizkreispumpe fördert Wasser aus der unteren Zone zu den Heizkörpern.'))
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
        (T('The outdoor unit takes heat from the air. The primary pump moves the water through it.',
           'Die Außeneinheit nimmt Wärme aus der Luft auf. Die Primärpumpe fördert das Wasser hindurch.'), ['outdoor', 'pc0'], 'heat'),
        (T('For heating, the 3-way valve and the return valve connect the heat pump with the lower zone.',
           'Zum Heizen verbinden das 3-Wege-Ventil und das Rücklaufventil die Wärmepumpe mit der unteren Zone.'), ['vw1', 'hflow', 'bufret', 'vw2'], 'heat'),
        (T('The heating pump takes water from the lower zone to the radiators.', 'Die Heizkreispumpe fördert Wasser aus der unteren Zone zu den Heizkörpern.'), ['combi', 'pc1', em], 'heat'),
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


@entry('hp-air--mixer--rad-ufh--tank-3way', T('No buffer, floor with own mixer', 'Ohne Puffer, Fußboden mit eigenem Mischer'),
       T('Heat pump direct to radiators, floor heating with own mixer', 'Wärmepumpe direkt auf Heizkörper, Fußbodenheizung mit eigenem Mischer'),
       T('No buffer. The radiators get the water directly. The floor manifold has its own mixing valve and pump for cooler water.',
         'Kein Puffer. Die Heizkörper bekommen das Wasser direkt. Der Fußbodenverteiler hat einen eigenen Mischer und eine Pumpe für kühleres Wasser.'),
       'hp-air', 'mixer', ['rad', 'ufh'], 'tank-3way',
       ['monoblock', 'no-buffer', 'two circuits', 'zwei Heizkreise', 'mixing valve', 'Mischer', 'manifold', 'Festwertregelset', 'overflow valve', 'Überströmventil'])
def b_direct_mixed(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    start = hp_front(d)
    d.node('jf', 'junction', 534, 134)
    d.node('jh', 'junction', 594, 134)
    em = emitter(d, 'rad', 790, 112)
    part(d, 'mixer', 'mixer', 'mixing_valve', 641, -36,
         expl=T('It sits at the floor manifold. It blends in return water, so the floor gets cooler water than the radiators.',
                'Er sitzt am Fußbodenverteiler. Er mischt Rücklaufwasser bei, damit der Boden kühleres Wasser bekommt als die Heizkörper.'))
    d.node('jby', 'junction', 670, 34)
    part(d, 'pc2', 'pc2', 'pump', 745, -36, expl=T('The floor pump sits at the manifold and moves the mixed water through the floor.',
                                                   'Die Fußbodenpumpe sitzt am Verteiler und pumpt das gemischte Wasser durch den Boden.'))
    uf = emitter(d, 'ufh', 880, -48)
    d.node('jbr', 'junction', 534, 294)
    d.node('jr', 'junction', 624, 294)
    d.pipe('hflow', *start, 'jf', 'l', 'flow', HEATING)
    d.pipe('hflow2', 'jf', 'r', 'jh', 'l', 'flow', HEATING)
    d.pipe('hflow3', 'jh', 'r', em, 'in', 'flow', HEATING, T('Water straight to the radiators. A zone valve can shut this branch.', 'Wasser direkt zu den Heizkörpern. Ein Zonenventil kann diesen Zweig schließen.'),
           markers=[mk(d, 'trv', 0.6)])
    d.pipe('mix1', 'jh', 't', 'mixer', 'hot', 'flow', HEATING, T('The same warm water goes to the floor manifold.', 'Dasselbe warme Wasser fließt zum Fußbodenverteiler.'))
    d.pipe('mix2', 'mixer', 'mix', 'pc2', 'in', 'flow', HEATING)
    d.pipe('mix3', 'pc2', 'out', uf, 'in', 'flow', HEATING, markers=[mk(d, 'limiter', 0.5)])
    d.pipe('mixret', uf, 'out', 'jby', 'r', 'return', HEATING)
    d.pipe('mixby', 'jby', 't', 'mixer', 'cold', 'return', HEATING, T('Part of the cool return water goes back to the mixing valve.', 'Ein Teil des kühlen Rücklaufwassers geht zurück zum Mischer.'))
    d.pipe('mixret2', 'jby', 'l', 'jr', 't', 'return', HEATING)
    back = ret_backbone(d)
    d.pipe('hret', em, 'out', 'jr', 'r', 'return', HEATING)
    d.pipe('hret2', 'jr', 'l', 'jbr', 'r', 'return', HEATING)
    d.pipe('hret3', 'jbr', 'l', *back, 'return', HEATING)
    d.pipe('bypass', 'jf', 'b', 'jbr', 't', 'flow', [],
           T('This bypass only carries water when the room valves close and the pressure rises.', 'Dieser Bypass führt nur Wasser, wenn die Raumventile schließen und der Druck steigt.'),
           markers=[mk(d, 'overflow')])
    std_dhw(d)
    std_hp_steps(d, [em, uf], emit='both', extra=[
        (T('One part of the water flows straight to the radiators.', 'Ein Teil des Wassers fließt direkt zu den Heizkörpern.'), ['jh', em], 'heat'),
        (T('The other part goes to the floor manifold. Its mixing valve and pump make cooler water for the floor.',
           'Der andere Teil fließt zum Fußbodenverteiler. Mischer und Pumpe machen dort kühleres Wasser für den Boden.'), ['jh', 'mixer', 'jby', 'pc2', uf], 'heat')])
    return d


@entry('hp-air--heat-exchanger--rad--tank-3way', T('Glycol circuit with heat exchanger', 'Glykolkreis mit Wärmetauscher'),
       T('Heat pump with plate heat exchanger (glycol circuit)', 'Wärmepumpe mit Systemtrennung (Glykolkreis und Wärmetauscher)'),
       T('Water with antifreeze runs through outdoor unit, tank coil and a plate heat exchanger. The exchanger passes the heat to the radiators.',
         'Wasser mit Frostschutz fließt durch Außeneinheit, Speicherwendel und einen Plattenwärmetauscher. Der Wärmetauscher übergibt die Wärme an die Heizkörper.'),
       'hp-air', 'heat-exchanger', ['rad'], 'tank-3way',
       ['monoblock', 'glycol', 'Glykol', 'antifreeze', 'Frostschutz', 'system separation', 'Systemtrennung', 'Plattenwärmetauscher'])
def b_exchanger(e):
    d = new(e)
    modes(d, HP_MODES, HPM)
    d.modes[1]['description'] = T('The glycol mix heats the hot-water tank directly. Heating pauses for this time.',
                                  'Das Glykolgemisch lädt den Warmwasserspeicher direkt. Die Heizung pausiert so lange.')
    part(d, 'air_hp', 'outdoor', 'heat_pump', 0, 122,
         expl=T('The outdoor unit takes heat from the air. Its built-in pump moves the water with antifreeze.',
                'Die Außeneinheit nimmt Wärme aus der Luft auf. Ihre eingebaute Pumpe bewegt das Wasser mit Frostschutz.'))
    part(d, 'heater', 'heater', 'heater', 200, 124)
    part(d, 'vw1', 'vw1', 'valve_3way', 330, 124,
         expl=T('This 3-way valve sends the glycol mix to the heat exchanger or to the coil in the hot-water tank.',
                'Dieses 3-Wege-Ventil schickt das Glykolgemisch zum Wärmetauscher oder zur Wendel im Warmwasserspeicher.'))
    d.node('hx', 'heat_exchanger', 470, 120, label=T('Heat exchanger', 'Wärmetauscher'), detail=T('Plates', 'Platten'),
           expl=T('Heat passes through thin metal plates. The glycol mix and the heating water never mix.',
                  'Die Wärme geht durch dünne Metallplatten. Glykolgemisch und Heizwasser mischen sich nie.'))
    d.pipe('prim', 'outdoor', 'out', 'heater', 'in', 'other', HPM, T('Warm water with antifreeze flows into the house.', 'Warmes Wasser mit Frostschutz fließt ins Haus.'),
           markers=[mk(d, 'flex', 0.5)])
    d.pipe('prim2', 'heater', 'out', 'vw1', 'ab', 'other', HPM)
    d.pipe('prim3', 'vw1', 'a', 'hx', 'a1', 'other', HEATING)
    d.node('jret', 'junction', 214, 174)
    d.node('jg', 'junction', 164, 174)
    d.pipe('primret', 'hx', 'a2', 'jret', 'r', 'other', HEATING, T('The cooled mix leaves the heat exchanger.', 'Das abgekühlte Gemisch verlässt den Wärmetauscher.'))
    d.pipe('primret2', 'jret', 'l', 'jg', 'r', 'other', HPM)
    d.pipe('primret3', 'jg', 'l', 'outdoor', 'in', 'other', HPM, T('The cooled mix returns to the outdoor unit.', 'Das abgekühlte Gemisch fließt zurück zur Außeneinheit.'),
           points=[(155, 180), (155, 164)])
    part(d, 'vessel', 'vessel_glycol', 'expansion_vessel', 40, 250, label=T('Glycol vessel', 'Ausdehnungsgefäß Glykol'),
         expl=T('The glycol circuit has its own expansion vessel. It takes up the extra volume when the mix warms up.',
                'Der Glykolkreis hat ein eigenes Ausdehnungsgefäß. Es nimmt das zusätzliche Volumen beim Erwärmen auf.'))
    d.pipe('expg', 'vessel_glycol', 'p', 'jg', 'b', 'other', [], markers=[
        d.marker(T('Safety valve and catch container', 'Sicherheitsventil und Auffangbehälter'),
                 T('If the pressure gets too high, the valve lets glycol mix into a container. It must not run into the drain.',
                   'Wird der Druck zu hoch, lässt das Ventil Glykolgemisch in einen Behälter ab. Es darf nicht in den Abfluss laufen.'), 0.4)])
    part(d, 'pc1', 'pc1', 'pump', 650, 124,
         expl=T('This second pump moves the heating water. Without it nothing flows behind the heat exchanger.',
                'Diese zweite Pumpe bewegt das Heizwasser. Ohne sie fließt hinter dem Wärmetauscher nichts.'))
    d.node('jf', 'junction', 764, 134)
    em = emitter(d, 'rad', 860, 112)
    d.pipe('sec1', 'hx', 'b1', 'pc1', 'in', 'flow', HEATING, T('Warmed heating water leaves the heat exchanger.', 'Erwärmtes Heizwasser verlässt den Wärmetauscher.'),
           markers=[mk(d, 'safety_heat')])
    d.pipe('sec2', 'pc1', 'out', 'jf', 'l', 'flow', HEATING)
    d.pipe('hflow', 'jf', 'r', em, 'in', 'flow', HEATING, markers=[mk(d, 'trv', 0.5)])
    d.node('jr', 'junction', 764, 254)
    d.node('jv', 'junction', 664, 254)
    part(d, 'vessel', 'vessel', 'expansion_vessel', 610, 300)
    d.pipe('hret', em, 'out', 'jr', 'r', 'return', HEATING)
    d.pipe('hret2', 'jr', 'l', 'jv', 'r', 'return', HEATING)
    d.pipe('ret', 'jv', 'l', 'hx', 'b2', 'return', HEATING, T('Cool heating water goes back to the heat exchanger.', 'Abgekühltes Heizwasser fließt zurück zum Wärmetauscher.'),
           points=[(620, 260), (620, 180)], markers=[mk(d, 'filter', 0.75)])
    d.pipe('exp', 'vessel', 'p', 'jv', 'b', 'other', [])
    d.pipe('bypass', 'jf', 'b', 'jr', 't', 'flow', [],
           T('This bypass only carries water when radiator valves close and the pressure rises.', 'Dieser Bypass führt nur Wasser, wenn Heizkörperventile schließen und der Druck steigt.'),
           markers=[mk(d, 'overflow', expl=T('A spring-loaded valve between flow and return. It opens when too many room valves close, so water keeps moving through the heat exchanger. The heat pump needs this heat during defrost.',
                                             'Ein federbelastetes Ventil zwischen Vor- und Rücklauf. Es öffnet, wenn zu viele Raumventile schließen, damit weiter Wasser durch den Wärmetauscher fließt. Beim Abtauen braucht die Wärmepumpe diese Wärme.'))])
    dhw_tank(d, x=420, charge_from=None, ret_to=None)
    d._n['tank']['data']['explanation'] = T('The tank stores drinking water. The glycol mix flows through a coil inside and heats it. The two never mix. Only an antifreeze that the maker allows for drinking-water tanks may be used.',
                                            'Der Speicher bevorratet Trinkwasser. Das Glykolgemisch fließt durch eine Wendel im Inneren und erwärmt es. Beide mischen sich nie. Es darf nur ein Frostschutzmittel hinein, das der Hersteller für Trinkwasserspeicher zulässt.')
    d.pipe('charge', 'vw1', 'b', 'tank', 'coil_in', 'other', ['dhw'], T('Hot glycol mix to the coil in the tank.', 'Heißes Glykolgemisch zur Wendel im Speicher.'), points=[(365, 484)])
    d.pipe('chargeret', 'tank', 'coil_out', 'jret', 'b', 'other', ['dhw'], T('Cooled mix from the coil back to the outdoor unit.', 'Abgekühltes Gemisch von der Wendel zurück zur Außeneinheit.'),
           points=[(220, 508)])
    d.step(T('The outdoor unit heats a closed circuit filled with water and antifreeze.',
             'Die Außeneinheit erwärmt einen geschlossenen Kreis mit Wasser und Frostschutz.'), ['outdoor', 'prim', 'heater', 'vw1'], 'heat')
    d.step(T('The plate heat exchanger passes the heat to the heating water. The two liquids never mix.',
             'Der Plattenwärmetauscher übergibt die Wärme an das Heizwasser. Die beiden Flüssigkeiten mischen sich nie.'), ['hx', 'primret'], 'heat')
    d.step(T('The heating pump moves the heating water to the radiators.', 'Die Heizkreispumpe bewegt das Heizwasser zu den Heizkörpern.'), ['pc1', em], 'heat')
    d.step(T('For hot water the 3-way valve switches over. The glycol mix then flows through the tank coil, not through the exchanger.',
             'Für Warmwasser schaltet das 3-Wege-Ventil um. Das Glykolgemisch fließt dann durch die Speicherwendel, nicht durch den Wärmetauscher.'), ['vw1', 'tank'], 'dhw')
    d.step(T('The pipes outside hold antifreeze. With the right mix they do not freeze, even if the power fails.',
             'Die Leitungen draußen enthalten Frostschutz. Bei richtiger Mischung frieren sie auch bei Stromausfall nicht ein.'), ['outdoor', 'prim', 'primret3'], 'heat')
    d.step(T('In defrost the heat comes back through the exchanger from the heating water.',
             'Beim Abtauen kommt die Wärme über den Wärmetauscher aus dem Heizwasser zurück.'), ['outdoor', 'hx', 'pc1'], 'defrost')
    return d
