"""Heat pump together with a gas boiler."""
from base import box, emitter, entry, gas_boiler, new, std_dhw
from common import HP_MODES, hp_front, modes, ret_backbone
from lib import T
from parts import mk, part

HYB = ('heat', 'gas', 'dhw', 'defrost')


@entry('hybrid--buffer-parallel--rad--tank-3way', T('Buffer, boiler reheats', 'Puffer, Kessel heizt nach'),
       T('Hybrid: heat pump with buffer, gas boiler reheats', 'Hybrid: Wärmepumpe mit Puffer, Gaskessel heizt nach'),
       T('The heat pump loads a buffer. On cold days a gas or oil boiler heats part of the buffer water further, and a valve mixes both.',
         'Die Wärmepumpe lädt einen Puffer. An kalten Tagen heizt ein Gas- oder Ölkessel einen Teil des Pufferwassers nach, und ein Ventil mischt beides.'),
       'hybrid', 'buffer-parallel', ['rad'], 'tank-3way',
       ['hybrid', 'bivalent', 'gas boiler', 'oil boiler', 'Gaskessel', 'Ölkessel', 'parallel buffer', 'Parallelpuffer', 'Spitzenlastkessel'])
def b_hybrid_buffer(e):
    d = new(e)
    modes(d, HP_MODES, HYB)
    d.modes[1]['description'] = T('On very cold days the boiler heats part of the buffer water further. The valve mixes it into the flow.',
                                  'An sehr kalten Tagen heizt der Kessel einen Teil des Pufferwassers nach. Das Ventil mischt es in den Vorlauf.')
    d.modes[2]['description'] = T('The heat pump heats the hot-water tank. The radiators keep running from the buffer.',
                                  'Die Wärmepumpe lädt den Warmwasserspeicher. Die Heizkörper laufen weiter über den Puffer.')
    hm = ('heat', 'gas', 'defrost')
    front = hp_front(d, modes_all=HYB, heater=False)
    back = ret_backbone(d, modes_all=HYB)
    part(d, 'buffer_parallel', 'buffer', 'buffer_tank', 560, 116)
    d.pipe('charge1', *front, 'buffer', 'l1', 'flow', hm, T('Warm heating water from the heat pump enters the buffer at the top.', 'Warmes Heizwasser von der Wärmepumpe tritt oben in den Puffer ein.'))
    d.pipe('charge2', 'buffer', 'l2', *back, 'return', hm)
    d.node('jb', 'junction', 674, 134)
    gas_boiler(d, x=560, y=-50, w=130, h=60, label=T('Boiler', 'Heizkessel'), detail=T('Gas or oil', 'Gas oder Öl'),
               expl=T('The boiler helps only on very cold days. It has its own pump and safety valve. Some schemes add a separator between boiler and valve.',
                      'Der Kessel hilft nur an sehr kalten Tagen. Er hat eine eigene Pumpe und ein Sicherheitsventil. Manche Schemas setzen eine Weiche zwischen Kessel und Ventil.'))
    part(d, 'mixer', 'mixer', 'mixing_valve', 790, -36,
         expl=T('This valve sets the flow temperature. It takes water straight from the buffer and adds hot boiler water only when needed.',
                'Dieses Ventil stellt die Vorlauftemperatur ein. Es nimmt Wasser direkt aus dem Puffer und mischt nur bei Bedarf heißes Kesselwasser dazu.'))
    part(d, 'pc1', 'pc1', 'pump', 900, -36)
    em = emitter(d, 'rad', 1040, -48)
    d.pipe('sec1', 'buffer', 'r1', 'jb', 'l', 'flow', HYB)
    d.pipe('direct', 'jb', 'r', 'mixer', 'cold', 'flow', HYB, T('Buffer water straight to the valve, past the boiler.', 'Pufferwasser direkt zum Ventil, am Kessel vorbei.'))
    d.pipe('bret', 'jb', 't', 'boiler', 'b', 'return', ['gas'], T('Part of the buffer water goes to the boiler.', 'Ein Teil des Pufferwassers fließt zum Kessel.'), points=[(680, 60), (625, 60)])
    d.pipe('bflow', 'boiler', 'r', 'mixer', 'hot', 'flow', ['gas'], T('Hot water from the boiler.', 'Heißes Wasser vom Kessel.'), markers=[mk(d, 'safety_heat', 0.25), mk(d, 'check', 0.7)])
    d.pipe('sec2', 'mixer', 'mix', 'pc1', 'in', 'flow', HYB)
    d.pipe('sec3', 'pc1', 'out', em, 'in', 'flow', HYB, markers=[mk(d, 'check', 0.3), mk(d, 'trv', 0.7)])
    d.pipe('secret', em, 'out', 'buffer', 'r2', 'return', HYB, T('Cooled water goes back to the bottom of the buffer.', 'Abgekühltes Wasser fließt unten in den Puffer zurück.'))
    std_dhw(d)
    d.step(T('On most days the heat pump heats alone. It loads the buffer.', 'An den meisten Tagen heizt die Wärmepumpe allein. Sie lädt den Puffer.'), ['outdoor', 'pc0', 'buffer'], 'heat')
    d.step(T('The heating pump takes the water straight from the buffer to the radiators. The boiler is off.', 'Die Heizkreispumpe fördert das Wasser direkt aus dem Puffer zu den Heizkörpern. Der Kessel ist aus.'),
           ['buffer', 'jb', 'mixer', 'pc1', em], 'heat')
    d.step(T('On very cold days part of the water flows through the boiler. The valve mixes hot and warm water.',
             'An sehr kalten Tagen fließt ein Teil des Wassers durch den Kessel. Das Ventil mischt heißes und warmes Wasser.'), ['jb', 'boiler', 'mixer'], 'gas')
    d.step(T('For hot water the 3-way valve switches to the tank coil.', 'Für Warmwasser schaltet das 3-Wege-Ventil auf die Speicherwendel um.'), ['vw1', 'tank'], 'dhw')
    d.step(T('In defrost the heat pump takes heat back from the buffer. The radiators keep running.', 'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Puffer zurück. Die Heizkörper laufen weiter.'),
           ['outdoor', 'pc0', 'buffer'], 'defrost')
    return d


@entry('hybrid--two-sources--rad--instant', T('Added to a gas combi boiler', 'Ergänzung zur Gas-Kombitherme'),
       T('Hybrid: heat pump added to a gas combi boiler', 'Hybrid: Wärmepumpe als Ergänzung zur Gas-Kombitherme'),
       T('A small heat pump joins an existing combi boiler. Both feed the same pipes. The boiler keeps making the hot water.',
         'Eine kleine Wärmepumpe ergänzt eine vorhandene Kombitherme. Beide speisen dieselben Rohre. Das Warmwasser macht weiter die Therme.'),
       'hybrid', 'two-sources', ['rad'], 'instant',
       ['hybrid', 'bivalent parallel', 'gas combi', 'Kombitherme', 'Therme', 'split', 'retrofit', 'Nachrüstung', 'no tank', 'ohne Speicher'])
def b_hybrid_combi(e):
    d = new(e)
    d.mode('heat', *HP_MODES['heat'])
    d.mode('gas', *HP_MODES['gas'])
    d.mode('dhw', T('Hot water', 'Warmwasser'), T('A tap is open. The combi boiler heats the drinking water. The heat pump can keep heating the rooms.',
                                                   'Ein Hahn ist offen. Die Kombitherme erwärmt das Trinkwasser. Die Wärmepumpe kann die Räume weiter heizen.'))
    d.mode('defrost', *HP_MODES['defrost'])
    d.node('outdoor', 'heat_pump', 0, 122, label=T('Outdoor unit', 'Außeneinheit'), detail=T('Split', 'Split'),
           expl=T('The outdoor unit takes heat from the air. It sends hot refrigerant into the house, not water.',
                  'Die Außeneinheit nimmt Wärme aus der Luft auf. Sie schickt heißes Kältemittel ins Haus, kein Wasser.'))
    d.node('indoor', 'frame', 215, 70, label=T('Indoor module', 'Innenmodul'), w=260, h=125)
    box(d, 'cond', 230, 110, 100, 60, T('Condenser', 'Verflüssiger'), None,
        T('A plate heat exchanger. The refrigerant gives its heat to the heating water here.', 'Ein Plattenwärmetauscher. Hier gibt das Kältemittel seine Wärme an das Heizwasser ab.'))
    part(d, 'pc0', 'pc0', 'pump', 380, 124, expl=T('The primary pump moves heating water through the indoor module.', 'Die Primärpumpe bewegt das Heizwasser durch das Innenmodul.'))
    d.pipe('refgas', 'outdoor', 'out', 'cond', 't', 'refrigerant', HYB,
           T('Refrigerant pipe into the house. In defrost the flow turns around.', 'Kältemittelleitung ins Haus. Beim Abtauen kehrt sich die Richtung um.'), points=[(155, 140), (155, 90), (280, 90)])
    d.pipe('liquid', 'cond', 'l', 'outdoor', 'in', 'refrigerant', HYB,
           T('Refrigerant pipe back to the outdoor unit. In defrost the flow turns around.', 'Kältemittelleitung zurück zur Außeneinheit. Beim Abtauen kehrt sich die Richtung um.'), points=[(195, 140), (195, 164)])
    d.node('jf', 'junction', 554, 134)
    em = emitter(d, 'rad', 660, 112)
    d.pipe('prim', 'cond', 'r', 'pc0', 'in', 'flow', HYB, T('Warm heating water from the indoor module.', 'Warmes Heizwasser aus dem Innenmodul.'))
    d.pipe('prim2', 'pc0', 'out', 'jf', 'l', 'flow', HYB, markers=[mk(d, 'check', 0.5)])
    d.pipe('hflow', 'jf', 'r', em, 'in', 'flow', HYB, T('Heat pump and boiler share this flow pipe.', 'Wärmepumpe und Therme teilen sich diesen Vorlauf.'), markers=[mk(d, 'trv', 0.5)])
    d.node('jr', 'junction', 494, 294)
    d.node('jv', 'junction', 374, 294)
    part(d, 'vessel', 'vessel', 'expansion_vessel', 320, 330)
    d.pipe('hret', em, 'out', 'jr', 'r', 'return', HYB, T('The shared return pipe.', 'Der gemeinsame Rücklauf.'))
    d.pipe('ret2', 'jr', 'l', 'jv', 'r', 'return', HYB)
    d.pipe('ret', 'jv', 'l', 'cond', 'b', 'return', HYB, T('Cool heating water back to the indoor module.', 'Abgekühltes Heizwasser zurück zum Innenmodul.'), markers=[mk(d, 'filter', 0.75)])
    d.pipe('exp', 'vessel', 'p', 'jv', 'b', 'other', [])
    gas_boiler(d, x=340, y=430, w=140, h=70, label=T('Combi boiler', 'Kombitherme'), detail=T('Gas, existing', 'Gas, vorhanden'),
               expl=T('The combi boiler helps on cold days and makes all the hot water. It has its own pump and diverter valve inside.',
                      'Die Kombitherme hilft an kalten Tagen und macht das ganze Warmwasser. Pumpe und Umschaltventil sind eingebaut.'))
    d.pipe('bflow', 'boiler', 'r', 'jf', 'b', 'flow', ['gas'], T('Hot water from the boiler joins the flow pipe.', 'Heißes Wasser der Therme fließt in den gemeinsamen Vorlauf.'), points=[(560, 465)],
           markers=[mk(d, 'safety_heat', 0.1),
                    d.marker(T('Check valve', 'Rückschlagventil'),
                             T('It stops heat pump water from flowing backwards through the boiler. Where it belongs depends on the diverter valve in the boiler.',
                               'Es verhindert, dass Wasser der Wärmepumpe rückwärts durch die Therme fließt. Der richtige Platz hängt vom Umschaltventil der Therme ab.'), 0.5)])
    d.pipe('bret', 'jr', 'b', 'boiler', 't', 'return', ['gas'], points=[(500, 405), (410, 405)])
    part(d, 'main', 'main', 'box', 130, 441, w=120, h=48)
    part(d, 'taps', 'taps', 'tap', 560, 540)
    d.pipe('cold', 'main', 'r', 'boiler', 'l', 'cold', ['dhw'], T('Cold drinking water into the boiler.', 'Kaltes Trinkwasser in die Therme.'))
    d.pipe('hot', 'boiler', 'b', 'taps', 'in', 'dhw', ['dhw'], T('Hot drinking water straight to the taps.', 'Warmes Trinkwasser direkt zu den Zapfstellen.'))
    d.step(T('The heat pump warms the heating water in the indoor module.', 'Die Wärmepumpe erwärmt das Heizwasser im Innenmodul.'), ['outdoor', 'cond', 'pc0'], 'heat')
    d.step(T('On most days it heats the radiators alone. A check valve keeps the water out of the boiler.',
             'An den meisten Tagen heizt sie die Heizkörper allein. Ein Rückschlagventil hält das Wasser aus der Therme.'), ['jf', em, 'jr'], 'heat')
    d.step(T('On cold days the boiler starts too. Both push warm water into the same flow pipe.', 'An kalten Tagen startet auch die Therme. Beide drücken warmes Wasser in denselben Vorlauf.'),
           ['boiler', 'bflow', 'jf', em], 'gas')
    d.step(T('When a tap opens, the boiler heats the drinking water as before.', 'Öffnet ein Hahn, erwärmt die Therme das Trinkwasser wie bisher.'), ['main', 'boiler', 'taps'], 'dhw')
    d.step(T('In defrost the heat pump takes heat back from the heating water.', 'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Heizwasser zurück.'), ['outdoor', 'cond', 'pc0'], 'defrost')
    return d
