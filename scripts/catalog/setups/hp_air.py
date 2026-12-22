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


@entry('hp-air--direct--rad--tank-3way', T('No buffer', 'Ohne Puffer'),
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


@entry('hp-air--direct--ufh--tank-3way', T('No buffer, floor heating', 'Ohne Puffer, Fußbodenheizung'),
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


@entry('hp-air--buffer-series-return--rad--tank-3way', T('Series buffer in the return', 'Reihenpuffer im Rücklauf'),
       T('Heat pump with series buffer in the return, radiators', 'Wärmepumpe mit Reihenpuffer im Rücklauf, Heizkörper'),
       T('One pump, no second circuit. The buffer in the return adds water volume for defrost and fewer starts. Popular in forums for radiator systems.',
         'Eine Pumpe, kein zweiter Kreis. Der Puffer im Rücklauf bringt Wasservolumen für das Abtauen und weniger Starts. In Foren beliebt für Heizkörperanlagen.'),
       'hp-air', 'buffer-series-return', ['rad'], 'tank-3way', ['monoblock', 'series buffer', 'Reihenpuffer', 'BWP Leitfaden Hydraulik, Schema 2'])
def b_series_ret_rad(e):
    return series_return(new(e), 'rad')


@entry('hp-air--buffer-series-return--ufh--tank-3way', T('Series buffer in the return, floor heating', 'Reihenpuffer im Rücklauf, Fußbodenheizung'),
       T('Heat pump with series buffer in the return, floor heating', 'Wärmepumpe mit Reihenpuffer im Rücklauf, Fußbodenheizung'),
       T('One pump, no second circuit. Used when the floor heating has room thermostats that can close many loops.',
         'Eine Pumpe, kein zweiter Kreis. Für Fußbodenheizungen mit Raumthermostaten, die viele Kreise schließen können.'),
       'hp-air', 'buffer-series-return', ['ufh'], 'tank-3way', ['monoblock', 'series buffer', 'Reihenpuffer', 'floor heating', 'Fußbodenheizung'])
def b_series_ret_ufh(e):
    return series_return(new(e), 'ufh')


@entry('hp-air--buffer-series-flow--rad--tank-3way', T('Series buffer in the flow', 'Reihenpuffer im Vorlauf'),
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
