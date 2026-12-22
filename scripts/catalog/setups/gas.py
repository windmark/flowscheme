"""Gas and oil boilers."""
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
               expl=T('A gas boiler with a built-in pump, expansion vessel, diverter valve and a plate heat exchanger for hot water. When a tap opens, it stops heating and heats the drinking water. It also has a safety valve.',
                      'Ein Gaskessel mit eingebauter Pumpe, Ausdehnungsgefäß, Umschaltventil und Plattenwärmetauscher für Warmwasser. Wenn ein Warmwasserhahn geöffnet wird, unterbricht er die Heizung und erwärmt das Trinkwasser. Er hat auch ein Sicherheitsventil.'))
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
    d.pipe('cold', 'main', 'r', 'boiler', 'l', 'cold', ['dhw'], T('Cold drinking water into the boiler.', 'Kaltes Trinkwasser in die Therme.'))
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
    d.node('pb', 'pump', 230, 124, label=T('Boiler pump', 'Kesselpumpe'),
           expl=T('The boiler pump keeps the heating water moving. In wall-hung boilers it is built in, usually on the return side.',
                  'Die Kesselpumpe hält das Heizwasser in Bewegung. In Wandkesseln ist sie eingebaut, meist im Rücklauf.'))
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
    d.step(T('The 3-way valve sends the water to the radiators.', 'Das 3-Wege-Ventil schickt das Wasser zu den Heizkörpern.'), ['vw1', em], 'heat')
    d.step(T('A cool return lets the condensing boiler use the heat in its flue gas.', 'Ein kühler Rücklauf lässt den Brennwertkessel die Wärme im Abgas nutzen.'), [em, 'jv', 'jret', 'boiler'], 'heat')
    d.step(T('For hot water the 3-way valve switches to the tank coil. Heating pauses for this time.', 'Für Warmwasser schaltet das 3-Wege-Ventil auf die Speicherwendel. Die Heizung pausiert so lange.'),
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
    d.node('pcl', 'pump', 240, 404, label=T('Tank pump', 'Ladepumpe'),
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
    d.step(T('The heating pump takes hot water to the radiators.', 'Die Heizkreispumpe fördert heißes Wasser zu den Heizkörpern.'), ['separator', 'pc1', em], 'heat')
    d.step(T('The floor pump and the mixing valve give the floor heating a lower temperature.', 'Die Fußbodenpumpe und der Mischer geben der Fußbodenheizung eine niedrigere Temperatur.'),
           ['separator', 'jh', 'mixer', 'jby', 'pc2', uf], 'heat')
    d.step(T('For hot water the 3-way valve switches to the tank. Heating pauses for this time.', 'Für Warmwasser schaltet das 3-Wege-Ventil auf den Speicher um. Die Heizung pausiert so lange.'),
           ['boiler', 'pb', 'vw1', 'tank'], 'dhw')
    return d


@entry('oil-boiler--mixer--rad--tank-pump', T('Mixer and tank pump', 'Mischer und Speicherladepumpe'),
       T('Oil boiler with mixing valve and tank charging pump', 'Ölkessel mit Heizungsmischer und Speicherladepumpe'),
       T('A floor-standing oil boiler runs hot. A mixing valve cools the radiator water. A second pump loads the hot-water tank.',
         'Ein stehender Ölkessel läuft heiß. Ein Mischer senkt die Temperatur für die Heizkörper. Eine zweite Pumpe lädt den Warmwasserspeicher.'),
       'oil-boiler', 'mixer', ['rad'], 'tank-pump',
       ['oil', 'Öl', 'Ölheizung', 'oil boiler', 'Ölkessel', 'mixing valve', 'Mischer', 'Speicherladepumpe', 'charging pump', 'Standkessel'])
def b_oil(e):
    d = new(e)
    modes(d, GAS_MODES, ('heat', 'dhw'))
    gas_boiler(d, label=T('Oil boiler', 'Ölkessel'), detail=T('Floor-standing', 'Standkessel'),
               expl=T('The burner keeps the boiler at its set temperature. Oil comes from a separate tank and never enters the water pipes. The boiler control also reads an outdoor sensor.',
                      'Der Brenner hält den Kessel auf seiner Solltemperatur. Das Öl kommt aus einem eigenen Tank und gelangt nie in die Wasserrohre. Die Kesselregelung liest auch einen Außenfühler.'))
    d.node('js', 'junction', 194, 134)
    part(d, 'mixer', 'mixer', 'mixing_valve', 265, 124,
         expl=T('The motorised mixing valve blends hot boiler water with cool return water. This gives the radiators only the temperature they need.',
                'Der Mischer mit Stellmotor mischt heißes Kesselwasser mit kühlem Rücklaufwasser. So bekommen die Heizkörper nur die nötige Temperatur.'))
    d.node('pch', 'pump', 380, 124, label=T('Heating pump', 'Heizkreispumpe'),
           expl=T('The heating pump moves the mixed water to the radiators.', 'Die Heizkreispumpe fördert das gemischte Wasser zu den Heizkörpern.'))
    d.node('pcl', 'pump', 240, 404, label=T('Tank pump', 'Ladepumpe'),
           expl=T('The tank charging pump runs when the tank sensor asks for heat. The controller usually stops the heating pump then.',
                  'Die Speicherladepumpe läuft, wenn der Speicherfühler Wärme anfordert. Die Regelung schaltet dann meist die Heizkreispumpe ab.'))
    em = emitter(d, 'rad', 570, 112)
    d.node('jby', 'junction', 294, 214)
    d.pipe('prim', 'boiler', 'r', 'js', 'l', 'flow', ['heat', 'dhw'], T('Hot heating water leaves the boiler.', 'Heißes Heizwasser verlässt den Kessel.'),
           markers=[mk(d, 'safety_heat')])
    d.pipe('hflow', 'js', 'r', 'mixer', 'hot', 'flow', ['heat'], T('Hot boiler water to the mixing valve.', 'Heißes Kesselwasser zum Mischer.'))
    d.pipe('mix', 'mixer', 'mix', 'pch', 'in', 'flow', ['heat'], T('Mixed water at the temperature the radiators need.', 'Gemischtes Wasser mit der Temperatur, die die Heizkörper brauchen.'))
    d.pipe('hflow2', 'pch', 'out', em, 'in', 'flow', ['heat'],
           markers=[mk(d, 'check', 0.2),
                    d.marker(T('Flow temperature sensor', 'Vorlauffühler'),
                             T('Measures the mixed water. The control moves the mixing valve until the temperature fits.',
                               'Misst das gemischte Wasser. Die Regelung verstellt den Mischer, bis die Temperatur passt.'), 0.5),
                    mk(d, 'trv_gen', 0.8)])
    d.pipe('secret', em, 'out', 'jby', 'r', 'return', ['heat'], T('Cool water from the radiators.', 'Abgekühltes Wasser aus den Heizkörpern.'))
    d.pipe('bypass', 'jby', 't', 'mixer', 'cold', 'return', ['heat'],
           T('The bypass gives the mixing valve cool return water.', 'Der Bypass liefert dem Mischer kühles Rücklaufwasser.'))
    d.pipe('lflow', 'js', 'b', 'pcl', 'in', 'flow', ['dhw'], T('Hot boiler water to the tank pump.', 'Heißes Kesselwasser zur Speicherladepumpe.'))
    ret_backbone(d, gen=('boiler', 'b'), modes_all=('heat', 'dhw'), jret_x=64, jv_x=294)
    d.pipe('hret', 'jby', 'b', 'jv', 't', 'return', ['heat'], T('The rest of the return water goes back to the boiler.', 'Das übrige Rücklaufwasser fließt zurück zum Kessel.'))
    dhw_tank(d, x=360, charge_from=('pcl', 'out'), ret_to=('jret', 'b'), ret_pts=[(70, 508)],
             charge_markers=[mk(d, 'check', 0.3)])
    d.step(T('The burner heats the boiler. The flow splits into one branch for the radiators and one for the tank.',
             'Der Brenner heizt den Kessel. Der Vorlauf teilt sich in einen Zweig für Heizkörper und einen für den Speicher.'), ['boiler', 'prim', 'js'], 'heat')
    d.step(T('The mixing valve blends hot boiler water with cool return water from the bypass.',
             'Der Mischer mischt heißes Kesselwasser mit kühlem Rücklaufwasser aus dem Bypass.'), ['mixer', 'bypass', 'jby'], 'heat')
    d.step(T('The heating pump sends this mix to the radiators.', 'Die Heizkreispumpe schickt diese Mischung zu den Heizkörpern.'), ['pch', em], 'heat')
    d.step(T('The rest of the cool water flows back to the boiler.', 'Das übrige kühle Wasser fließt zurück zum Kessel.'), ['jby', 'jv', 'jret', 'boiler'], 'heat')
    d.step(T('When the tank cools, the tank pump pushes boiler water through the coil.',
             'Kühlt der Speicher ab, drückt die Speicherladepumpe Kesselwasser durch die Wendel.'), ['js', 'pcl', 'tank', 'jret', 'boiler'], 'dhw')
    return d


@entry('gas-boiler--mixer--rad-ufh--tank-3way', T('Mixed floor circuit, no separator', 'Fußbodenheizkreis mit Mischer, ohne Weiche'),
       T('Gas boiler with radiators and mixed floor heating, no separator', 'Gaskessel mit Heizkörpern und gemischter Fußbodenheizung ohne Weiche'),
       T('Radiators get boiler water directly. A mixing valve and own pump give the floor heating cooler water.',
         'Die Heizkörper bekommen das Kesselwasser direkt. Ein Mischer mit eigener Pumpe versorgt die Fußbodenheizung kühler.'),
       'gas-boiler', 'mixer', ['rad', 'ufh'], 'tank-3way',
       ['gas', 'Brennwert', 'floor heating', 'Fußbodenheizung', 'mixing valve', 'Mischer', 'two circuits', 'zwei Heizkreise', 'no separator', 'ohne Weiche'])
def b_gas_mixed(e):
    d = new(e)
    modes(d, GAS_MODES, ('heat', 'dhw'))
    front = gas_system_front(d)
    next(n for n in d.nodes if n['id'] == 'pb')['data']['explanation'] = T(
        'The boiler pump feeds the radiators and the mixing valve. Some systems add an overflow valve to keep a minimum flow.',
        'Die Kesselpumpe versorgt die Heizkörper und den Mischer. Manche Anlagen sichern den Mindestvolumenstrom mit einem Überströmventil.')
    d.node('jh', 'junction', 444, 134)
    em = emitter(d, 'rad', 620, 112)
    part(d, 'mixer', 'mixer', 'mixing_valve', 481, -36)
    d.node('jby', 'junction', 510, 34)
    part(d, 'pc2', 'pc2', 'pump', 585, -36,
         expl=T('The floor pump moves the mixed water through the floor heating.', 'Die Fußbodenpumpe fördert das gemischte Wasser durch die Fußbodenheizung.'))
    uf = emitter(d, 'ufh', 760, -48)
    d.node('jr', 'junction', 474, 294)
    d.pipe('sec1', *front, 'jh', 'l', 'flow', ['heat'])
    d.pipe('sec2', 'jh', 'r', em, 'in', 'flow', ['heat'], T('Boiler water straight to the radiators.', 'Kesselwasser direkt zu den Heizkörpern.'),
           markers=[mk(d, 'check', 0.3), mk(d, 'trv_gen', 0.7)])
    d.pipe('mix1', 'jh', 't', 'mixer', 'hot', 'flow', ['heat'],
           T('Boiler water for the floor heating circuit.', 'Kesselwasser für den Fußbodenheizkreis.'))
    d.pipe('mix2', 'mixer', 'mix', 'pc2', 'in', 'flow', ['heat'])
    d.pipe('mix3', 'pc2', 'out', uf, 'in', 'flow', ['heat'], T('Mixed, cooler water into the floor.', 'Gemischtes, kühleres Wasser in den Boden.'),
           markers=[mk(d, 'check', 0.18), d.marker(T('Floor flow sensor', 'Vorlauffühler Fußboden'),
                             T('Measures the mixed water. The control moves the mixing valve until the temperature fits.',
                               'Misst das gemischte Wasser. Die Regelung verstellt den Mischer, bis die Temperatur passt.'), 0.5),
                    mk(d, 'limiter', 0.82)])
    d.pipe('mixret', uf, 'out', 'jby', 'r', 'return', ['heat'])
    d.pipe('bypass', 'jby', 't', 'mixer', 'cold', 'return', ['heat'],
           T('Part of the cool return water goes back to the mixing valve.', 'Ein Teil des kühlen Rücklaufwassers geht zurück zum Mischer.'))
    d.pipe('mixret2', 'jby', 'l', 'jr', 't', 'return', ['heat'], T('The rest of the floor return flows back.', 'Der Rest des Fußbodenrücklaufs fließt zurück.'))
    back = ret_backbone(d, gen=('boiler', 'b'), modes_all=('heat', 'dhw'), jret_x=64, jv_x=194)
    d.pipe('secret', em, 'out', 'jr', 'r', 'return', ['heat'], T('Cool water from the radiators.', 'Abgekühltes Wasser aus den Heizkörpern.'))
    d.pipe('secret2', 'jr', 'l', *back, 'return', ['heat'])
    dhw_tank(d, charge_from=('vw1', 'b'), charge_pts=[(355, 420), (280, 420), (280, 484)], ret_to=('jret', 'b'), ret_pts=[(70, 508)])
    d.step(T('The boiler heats the water and its pump moves it through the diverter valve.',
             'Der Kessel erwärmt das Wasser und seine Pumpe fördert es durch das Umschaltventil.'), ['boiler', 'pb', 'vw1'], 'heat')
    d.step(T('One part flows straight to the radiators.', 'Ein Teil fließt direkt zu den Heizkörpern.'), ['jh', em], 'heat')
    d.step(T('The mixing valve blends the other part with floor return water. The floor pump moves it through the floor.',
             'Der Mischer mischt den anderen Teil mit Fußbodenrücklauf. Die Fußbodenpumpe fördert ihn durch den Boden.'), ['jh', 'mixer', 'jby', 'pc2', uf], 'heat')
    d.step(T('Both circuits return to the boiler together.', 'Beide Kreise fließen gemeinsam zum Kessel zurück.'), ['jr', 'jv', 'jret', 'boiler'], 'heat')
    d.step(T('For hot water the 3-way valve switches to the tank coil. Heating pauses for this time.', 'Für Warmwasser schaltet das 3-Wege-Ventil auf die Speicherwendel. Die Heizung pausiert so lange.'),
           ['boiler', 'pb', 'vw1', 'tank'], 'dhw')
    return d


@entry('gas-boiler--direct--rad--charging-store', T('Compact unit, layered store', 'Kompaktgerät mit Ladespeicher'),
       T('Compact gas unit with layered hot-water store', 'Gas-Kompaktgerät mit Ladespeicher'),
       T('One floor-standing cabinet holds boiler and tank. A small plate exchanger heats drinking water and fills the tank from the top.',
         'Ein stehendes Gerät enthält Kessel und Speicher. Ein kleiner Plattenwärmetauscher füllt den Speicher von oben mit warmem Trinkwasser.'),
       'gas-boiler', 'direct', ['rad'], 'charging-store',
       ['gas', 'Brennwert', 'compact unit', 'Kompaktgerät', 'Ladespeicher', 'charging store', 'Schichtenspeicher', 'stratified', 'plate heat exchanger', 'Plattenwärmetauscher'])
def b_charging(e):
    d = new(e)
    modes(d, GAS_MODES, ('heat', 'dhw'))
    d.node('cabinet', 'frame', -20, 70, label=T('Compact unit', 'Kompaktgerät'), w=750, h=455)
    front = gas_system_front(d)
    next(n for n in d.nodes if n['id'] == 'boiler')['data']['explanation'] = T(
        'The gas boiler burns gas and heats the heating water. It sits in one cabinet with the store. Its condensate flows into a drain.',
        'Der Gaskessel verbrennt Gas und erwärmt das Heizwasser. Er sitzt mit dem Speicher in einem Gehäuse. Sein Kondensat fließt in den Abfluss.')
    d._n['pb']['data']['explanation'] = T('The boiler pump keeps the heating water moving. It is built into the unit.',
                                          'Die Kesselpumpe hält das Heizwasser in Bewegung. Sie ist im Gerät eingebaut.')
    d._n['vw1']['data']['explanation'] = T('The 3-way valve sends the warm heating water to the radiators or to the plate exchanger. It never does both at once.',
                                           'Das 3-Wege-Ventil schickt das warme Heizwasser zu den Heizkörpern oder zum Plattenwärmetauscher. Es macht nie beides gleichzeitig.')
    em = emitter(d, 'rad', 780, 112)
    part(d, 'dhw', 'tank', 'buffer_tank', 330, 360, label=T('Store', 'Speicher'), detail=T('No coil', 'Ohne Wendel'),
         expl=T('The layered store holds warm drinking water and has no coil. Warm water sits on top of cold water. Sensors at top and bottom control charging.',
                'Der Ladespeicher bevorratet warmes Trinkwasser und hat keine Wendel. Warmes Wasser liegt über kaltem. Fühler oben und unten steuern die Ladung.'))
    d.node('pcl', 'pump', 440, 440, label=T('Tank pump', 'Ladepumpe'),
           expl=T('The charging pump takes cold drinking water from the store bottom and pushes it through the plate exchanger.',
                  'Die Ladepumpe holt kaltes Trinkwasser unten aus dem Speicher und drückt es durch den Plattenwärmetauscher.'))
    d.node('hxdhw', 'heat_exchanger', 560, 396, label=T('Plate exchanger', 'Plattenwärmetauscher'), detail=T('Drinking water', 'Trinkwasser'),
           expl=T('Heating water and drinking water flow on two sides of thin plates. Heat passes, water does not. Limescale can block it.',
                  'Heizwasser und Trinkwasser fließen auf zwei Seiten dünner Platten. Die Wärme geht hindurch, das Wasser nicht. Kalk kann ihn zusetzen.'))
    d.pipe('hflow', *front, em, 'in', 'flow', ['heat'], markers=[mk(d, 'trv_gen', 0.8)])
    back = ret_backbone(d, gen=('boiler', 'b'), modes_all=('heat', 'dhw'), jret_x=64, jv_x=194)
    d.pipe('hret', em, 'out', *back, 'return', ['heat'])
    d.pipe('charge', 'vw1', 'b', 'hxdhw', 'b1', 'flow', ['dhw'],
           T('Hot heating water to the plate exchanger.', 'Heißes Heizwasser zum Plattenwärmetauscher.'), points=[(355, 250), (710, 250), (710, 416)])
    d.pipe('chargeret', 'hxdhw', 'b2', 'jret', 'b', 'return', ['dhw'],
           T('Cooled heating water flows back to the boiler.', 'Abgekühltes Heizwasser fließt zurück zum Kessel.'), points=[(710, 456), (710, 505), (70, 505)])
    d.pipe('suction', 'tank', 'r2', 'pcl', 'in', 'cold', ['dhw'],
           T('Cold drinking water from the store bottom to the pump.', 'Kaltes Trinkwasser von unten aus dem Speicher zur Pumpe.'))
    d.pipe('secin', 'pcl', 'out', 'hxdhw', 'a2', 'cold', ['dhw'])
    d.pipe('secout', 'hxdhw', 'a1', 'tank', 'r1', 'dhw', ['dhw'],
           T('The warmed drinking water enters the store at the top. You can use it quickly.',
             'Das erwärmte Trinkwasser tritt oben in den Speicher ein. Es ist schnell nutzbar.'), points=[(540, 416), (540, 384)])
    part(d, 'taps', 'taps', 'tap', 420, 620)
    part(d, 'main', 'main', 'box', 420, 550, w=120, h=48)
    d.pipe('hot', 'tank', 'l1', 'taps', 'in', 'dhw', ['heat', 'dhw'],
           T('Warm drinking water leaves the top of the store.', 'Warmes Trinkwasser verlässt den Speicher oben.'), points=[(300, 384), (300, 640)])
    d.pipe('cold', 'main', 'l', 'tank', 'b', 'cold', ['heat', 'dhw'],
           T('Cold water flows into the bottom of the store.', 'Kaltwasser fließt unten in den Speicher.'), points=[(365, 574)],
           markers=[mk(d, 'safety_dhw', expl=T('Safety valve, check valve and shut-off protect the cold water inlet. Some homes add a small expansion vessel.',
                                               'Sicherheitsventil, Rückflussverhinderer und Absperrung sichern den Kaltwasserzulauf. Manche Häuser haben zusätzlich ein kleines Ausdehnungsgefäß.'))])
    d.step(T('For heating the boiler sends warm water through the 3-way valve to the radiators.', 'Zum Heizen schickt der Kessel warmes Wasser über das 3-Wege-Ventil zu den Heizkörpern.'),
           ['boiler', 'pb', 'vw1', em], 'heat')
    d.step(T('A tap draws warm water from the top of the store. Cold water enters at the bottom.',
             'Ein Hahn entnimmt oben warmes Wasser aus dem Speicher. Unten strömt Kaltwasser nach.'), ['taps', 'hot', 'tank', 'cold', 'main'], 'dhw')
    d.step(T('When the store cools, the 3-way valve sends the heating water to the plate exchanger.',
             'Kühlt der Speicher ab, schickt das 3-Wege-Ventil das Heizwasser zum Plattenwärmetauscher.'), ['boiler', 'pb', 'vw1', 'hxdhw'], 'dhw')
    d.step(T('The charging pump takes cold water from the store bottom through the exchanger.',
             'Die Ladepumpe führt kaltes Wasser von unten durch den Wärmetauscher.'), ['suction', 'pcl', 'hxdhw'], 'dhw')
    d.step(T('The warmed water returns to the top. The store fills from the top down.',
             'Das erwärmte Wasser fließt oben zurück. Der Speicher füllt sich von oben nach unten.'), ['secout', 'tank'], 'dhw')
    return d
