"""Gas boilers. Oil boilers use the same piping."""
from base import emitter, entry, gas_boiler, new, parallel
from common import GAS_MODES, dhw_tank, modes, ret_backbone
from lib import T
from parts import mk, part


@entry('gas-combi--direct--rad--instant', T('Combi boiler, no tank', 'Kombitherme, ohne Speicher'),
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


def gas_system_front(d):
    """Boiler, boiler pump and diverter valve along y = 140. Returns ('vw1', 'a')."""
    gas_boiler(d)
    d.node('pb', 'pump', 230, 124, label=T('Pump', 'Pumpe'),
           expl=T('The boiler pump moves the heating water out of the boiler. In wall-hung boilers it is built in.',
                  'Die Kesselpumpe fördert das Heizwasser aus dem Kessel. In Wandkesseln ist sie eingebaut.'))
    part(d, 'vw1', 'vw1', 'valve_3way', 320, 124)
    d.pipe('prim', 'boiler', 'r', 'pb', 'in', 'flow', ['heat', 'dhw'], T('Hot heating water from the boiler.', 'Heißes Heizwasser vom Kessel.'),
           markers=[mk(d, 'safety_heat')])
    d.pipe('prim2', 'pb', 'out', 'vw1', 'ab', 'flow', ['heat', 'dhw'])
    return ('vw1', 'a')


@entry('gas-boiler--direct--rad--tank-3way', T('Diverter valve and tank', 'Umschaltventil und Speicher'),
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


@entry('gas-boiler--direct--rad--tank-pump', T('Two pumps and tank', 'Zwei Pumpen und Speicher'),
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
    d.pipe('prim', 'boiler', 'r', 'js', 'l', 'flow', ['heat', 'dhw'], T('Hot heating water from the boiler.', 'Heißes Heizwasser vom Kessel.'),
           markers=[mk(d, 'safety_heat')])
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


@entry('gas-boiler--separator--rad-ufh--tank-3way', T('Separator, 2 circuits', 'Hydraulische Weiche, 2 Heizkreise'),
       T('Gas boiler with separator, radiators and mixed floor heating', 'Gaskessel mit Weiche, Heizkörper und gemischte Fußbodenheizung'),
       T('A hydraulic separator decouples the boiler from two heating circuits. The floor heating gets a lower temperature through a mixing valve. A diverter valve loads the hot-water tank.',
         'Eine hydraulische Weiche entkoppelt den Kessel von zwei Heizkreisen. Die Fußbodenheizung bekommt über einen Mischer eine niedrigere Temperatur. Ein Umschaltventil lädt den Warmwasserspeicher.'),
       'gas-boiler', 'separator', ['rad', 'ufh'], 'tank-3way', ['gas', 'low-loss header', 'hydraulische Weiche', 'two circuits', 'mixing valve'])
def b_gas_sep(e):
    d = new(e)
    modes(d, GAS_MODES, ('heat', 'dhw'))
    front = gas_system_front(d)
    back = ret_backbone(d, gen=('boiler', 'b'), modes_all=('heat', 'dhw'), jret_x=64, jv_x=194)
    em, uf = parallel(d, front, ufh_mixed=True, separator=True, buffer_x=450, back=back, heat_modes=('heat',), trv='trv_gen')
    dhw_tank(d, charge_from=('vw1', 'b'), charge_pts=[(355, 420), (280, 420), (280, 484)], ret_to=('jret', 'b'), ret_pts=[(70, 508)])
    d.step(T('The boiler and its pump feed the separator.', 'Der Kessel und seine Pumpe speisen die Weiche.'), ['boiler', 'pb', 'vw1', 'separator'], 'heat')
    d.step(T('PC1 takes hot water to the radiators.', 'PC1 holt heißes Wasser zu den Heizkörpern.'), ['separator', 'pc1', em], 'heat')
    d.step(T('PC2 and the mixing valve give the floor heating a lower temperature.', 'PC2 und der Mischer geben der Fußbodenheizung eine niedrigere Temperatur.'),
           ['separator', 'jh', 'mixer', 'jby', 'pc2', uf], 'heat')
    d.step(T('For hot water VW1 switches to the tank. Heating pauses for this time.', 'Für Warmwasser schaltet VW1 auf den Speicher um. Die Heizung pausiert so lange.'),
           ['boiler', 'pb', 'vw1', 'tank'], 'dhw')
    return d
