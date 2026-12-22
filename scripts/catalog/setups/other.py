"""Biomass and district heating."""
from base import box, emitter, entry, gas_boiler, new
from common import dhw_tank, ret_backbone
from lib import T
from parts import M, mk, part


@entry('biomass--buffer-parallel--rad--tank-pump', T('Boiler with large buffer', 'Kessel mit großem Puffer'),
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
         expl=T('German law asks for at least 55 litres per kW for log boilers and often 20 for pellet boilers. Pellet boilers that burn clean at their lowest output are exempt. The buffer gives the stored heat to the house over hours.',
                'Vorgeschrieben sind mindestens 55 Liter pro kW für Scheitholzkessel und oft 20 für Pelletkessel. Pelletkessel, die auch bei kleinster Leistung sauber brennen, sind ausgenommen. Der Puffer gibt die gespeicherte Wärme über Stunden an das Haus ab.'))
    d.node('jrr', 'junction', 264, 206)
    d.pipe('bflow', 'boiler', 'r', 'pk', 'in', 'flow', bm, markers=[mk(d, 'safety_heat', 0.25),
           d.marker(T('Thermal discharge safety (log boilers)', 'Thermische Ablaufsicherung (Scheitholzkessel)'),
                    T('Log boilers need it. If the boiler overheats, cold mains water cools it. Pellet boilers often do without.',
                      'Scheitholzkessel brauchen sie. Überhitzt der Kessel, kühlt ihn kaltes Leitungswasser. Pelletkessel kommen oft ohne aus.'), 0.75)])
    d.pipe('bflow2', 'pk', 'out', 'jf', 'l', 'flow', bm)
    d.pipe('bflow3', 'jf', 'r', 'buffer', 'l1', 'flow', bm)
    d.pipe('bret', 'buffer', 'l2', 'jrr', 'r', 'return', bm)
    d.pipe('bret2', 'jrr', 'l', 'boiler', 'b', 'return', bm,
           markers=[d.marker(T('Return temperature raise', 'Rücklaufanhebung'),
                             T('A thermostatic 3-way valve where the bypass joins. It keeps the boiler return above about 55 °C. This prevents condensation and tar in the boiler.',
                               'Ein thermostatisches 3-Wege-Ventil an der Einmündung des Bypasses. Es hält den Kesselrücklauf über etwa 55 °C. Das verhindert Kondensat und Teer im Kessel.'), 0.1),
                    d.marker(*M['filter'], 0.7)])
    d.pipe('raise', 'jf', 'b', 'jrr', 't', 'flow', bm,
           T('While the buffer return is cold, hot flow water is mixed into the boiler return through this bypass.',
             'Solange der Pufferrücklauf kalt ist, wird über diesen Bypass heißes Vorlaufwasser in den Kesselrücklauf gemischt.'))
    part(d, 'vessel', 'vessel', 'expansion_vessel', 210, 250)
    d.pipe('exp', 'vessel', 'p', 'jrr', 'b', 'other', [])
    d.node('jh', 'junction', 460, 134)
    part(d, 'mixer', 'mixer', 'mixing_valve', 485, 124,
         expl=T('The buffer top can be 70 to 90 °C. The mixing valve blends in return water, so the radiators get only the temperature they need.',
                'Oben im Puffer kann das Wasser 70 bis 90 °C heiß sein. Der Mischer mischt Rücklaufwasser bei, so bekommen die Heizkörper nur die nötige Temperatur.'))
    d.node('jby', 'junction', 514, 206)
    part(d, 'pc1', 'pc1', 'pump', 585, 124,
         expl=T('The heating pump moves mixed water from the buffer to the radiators.', 'Die Heizkreispumpe fördert gemischtes Wasser aus dem Puffer zu den Heizkörpern.'))
    em = emitter(d, 'rad', 705, 112, expl=T('The radiators give heat to the rooms. The mixing valve sets their flow temperature.',
                                             'Die Heizkörper geben Wärme an die Räume ab. Der Mischer regelt ihre Vorlauftemperatur.'))
    d.pipe('sec1', 'buffer', 'r1', 'jh', 'l', 'flow', bm)
    d.pipe('sec2', 'jh', 'r', 'mixer', 'hot', 'flow', ['heat'])
    d.pipe('sec3', 'mixer', 'mix', 'pc1', 'in', 'flow', ['heat'])
    d.pipe('sec4', 'pc1', 'out', em, 'in', 'flow', ['heat'], markers=[mk(d, 'trv_gen', 0.5)])
    d.pipe('secret', em, 'out', 'jby', 'r', 'return', ['heat'])
    d.pipe('secret2', 'jby', 'l', 'buffer', 'r2', 'return', ['heat'])
    d.pipe('bypass', 'jby', 't', 'mixer', 'cold', 'return', ['heat'], T('Return water for the mixing valve.', 'Rücklaufwasser für den Mischer.'))
    d.node('pcl', 'pump', 500, 284, label=T('Tank pump', 'Ladepumpe'),
           expl=T('The tank charging pump loads the hot-water tank with hot water from the top of the buffer.', 'Die Speicherladepumpe lädt den Warmwasserspeicher mit heißem Wasser aus dem oberen Teil des Puffers.'))
    d.pipe('lflow', 'jh', 'b', 'pcl', 'in', 'flow', ['dhw'])
    dhw_tank(d, x=600, charge_from=('pcl', 'out'), ret_to=('buffer', 'b'), ret_pts=[(395, 508)], charge_markers=[mk(d, 'check', 0.3)])
    d.edges[-1]['data']['explanation'] = T('Cooled water from the coil back into the bottom of the buffer.', 'Abgekühltes Wasser von der Wendel zurück unten in den Puffer.')
    d.step(T('The boiler burns at full power. The boiler pump loads the buffer.', 'Der Kessel brennt mit voller Leistung. Die Kesselpumpe lädt den Puffer.'), ['boiler', 'pk', 'buffer'], 'heat')
    d.step(T('While the return is cold, the return temperature raise mixes hot water into it.', 'Solange der Rücklauf kalt ist, mischt die Rücklaufanhebung heißes Wasser bei.'),
           ['boiler', 'pk', 'jf', 'jrr', 'raise'], 'heat')
    d.step(T('The heating pump takes water from the buffer to the radiators, also when the fire is out. The mixing valve sets the temperature.',
             'Die Heizkreispumpe fördert Wasser aus dem Puffer zu den Heizkörpern, auch wenn das Feuer aus ist. Der Mischer regelt die Temperatur.'),
           ['buffer', 'jh', 'mixer', 'jby', 'pc1', em], 'heat')
    d.step(T('The tank pump loads the hot-water tank from the top of the buffer.', 'Die Speicherladepumpe lädt den Warmwasserspeicher aus dem oberen Teil des Puffers.'),
           ['jh', 'pcl', 'tank', 'buffer'], 'dhw')
    return d


@entry('district--indirect--rad--tank-pump', T('Station with hot-water tank', 'Station mit Warmwasserspeicher'),
       T('District heating substation, radiators', 'Fernwärme-Übergabestation, Heizkörper'),
       T('A plate heat exchanger separates the district heating network from the house. One pump serves the radiators, a second one loads the hot-water tank.',
         'Ein Plattenwärmetauscher trennt das Fernwärmenetz vom Haus. Eine Pumpe versorgt die Heizkörper, eine zweite lädt den Warmwasserspeicher.'),
       'district', 'indirect', ['rad'], 'tank-pump', ['district heating', 'Fernwärme', 'substation', 'Übergabestation', 'indirect connection'])
def b_district(e):
    d = new(e)
    d.mode('heat', T('Heating', 'Heizen'), T('District heat heats the rooms.', 'Die Fernwärme heizt die Räume.'))
    d.mode('dhw', T('Hot water', 'Warmwasser'), T('District heat loads the hot-water tank. The tank pump runs, and the heating usually pauses.',
                                                   'Die Fernwärme lädt den Warmwasserspeicher. Die Speicherladepumpe läuft, die Heizung pausiert meist.'))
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
                               'Absperrarmaturen und Schmutzfänger am Hauseintritt. Sie gehören dem Versorger.'), 0.2)])
    d.pipe('nret', 'hx', 't', 'network', 't', 'return', dm,
           T('Cooled network water goes back. Utilities want a low return temperature.', 'Abgekühltes Netzwasser geht zurück. Versorger wollen eine niedrige Rücklauftemperatur.'),
           points=[(290, 90), (70, 90)],
           markers=[
                    d.marker(T('Differential pressure controller', 'Differenzdruckregler'),
                             T('Keeps the pressure difference across the station constant, whatever the network pressure does.',
                               'Hält den Differenzdruck über der Station konstant, egal wie sich der Netzdruck ändert.'), 0.4),
                    d.marker(T('Control valve and heat meter', 'Regelventil und Wärmezähler'),
                             T('The motorised control valve sets how much network water flows, based on the outdoor temperature. A safety temperature limiter closes it if the house water gets too hot. The heat meter measures the heat for the bill.',
                               'Das motorische Regelventil bestimmt je nach Außentemperatur, wie viel Netzwasser fließt. Ein Sicherheitstemperaturbegrenzer schließt es, wenn das Hauswasser zu heiß wird. Der Wärmezähler misst die Wärme für die Abrechnung.'), 0.7)])
    d.node('js', 'junction', 384, 134)
    d.node('pch', 'pump', 430, 124, label=T('Heating pump', 'Heizkreispumpe'),
           expl=T('The heating pump moves the heating water to the radiators.', 'Die Heizkreispumpe fördert das Heizwasser zu den Heizkörpern.'))
    d.node('pcl', 'pump', 430, 404, label=T('Tank pump', 'Ladepumpe'),
           expl=T('The tank pump runs only when the hot-water tank needs heat.', 'Die Speicherladepumpe läuft nur, wenn der Warmwasserspeicher Wärme braucht.'))
    d.pipe('prim', 'hx', 'r', 'js', 'l', 'flow', dm, markers=[mk(d, 'safety_heat')])
    d.pipe('hflow', 'js', 'r', 'pch', 'in', 'flow', ['heat'])
    d.pipe('lflow', 'js', 'b', 'pcl', 'in', 'flow', ['dhw'])
    em = emitter(d, 'rad', 600, 112)
    d.pipe('hflow2', 'pch', 'out', em, 'in', 'flow', ['heat'], markers=[mk(d, 'check', 0.25), mk(d, 'trv_gen', 0.75)])
    back = ret_backbone(d, gen=('hx', 'b'), modes_all=dm, jret_x=284, jv_x=500)
    d.pipe('hret', em, 'out', *back, 'return', ['heat'])
    dhw_tank(d, x=550, charge_from=('pcl', 'out'), ret_to=('jret', 'b'), ret_pts=[(290, 508)], charge_markers=[mk(d, 'check', 0.3)])
    d.step(T('Hot network water flows through the heat exchanger and back to the network.', 'Heißes Netzwasser fließt durch den Wärmetauscher und zurück ins Netz.'),
           ['network', 'hx'], 'heat')
    d.step(T('On the house side a pump moves the heated water to the radiators.', 'Auf der Hausseite fördert eine Pumpe das erwärmte Wasser zu den Heizkörpern.'), ['hx', 'pch', em], 'heat')
    d.step(T('When the tank needs heat, the tank pump runs.', 'Braucht der Speicher Wärme, läuft die Speicherladepumpe.'), ['hx', 'js', 'pcl', 'tank'], 'dhw')
    d.step(T('A cool house return keeps the network return cool. Some utilities charge more for a warm return.',
             'Ein kühler Hausrücklauf hält den Netzrücklauf kühl. Manche Versorger berechnen mehr für einen warmen Rücklauf.'), ['jret', 'hx', 'network'], 'heat')
    return d


@entry('district--indirect--rad--instant', T('Instant hot water', 'Warmwasser im Durchlauf'),
       T('District heating with instant hot water', 'Fernwärme mit Warmwasser im Durchlauf'),
       T('Two plate exchangers in one station. One heats the radiators. The other heats tap water while it flows.',
         'Zwei Plattenwärmetauscher in einer Station. Einer heizt die Heizkörper. Der andere erwärmt Trinkwasser im Durchfluss.'),
       'district', 'indirect', ['rad'], 'instant',
       ['district heating', 'Fernwärme', 'substation', 'Übergabestation', 'indirect connection', 'instant hot water', 'Durchlauf', 'Frischwasser', 'no tank', 'ohne Speicher'])
def b_district_instant(e):
    d = new(e)
    d.mode('heat', T('Heating', 'Heizen'), T('District heat heats the rooms.', 'Die Fernwärme heizt die Räume.'))
    d.mode('dhw', T('Hot water', 'Warmwasser'), T('A tap is open. District heat warms the tap water while it flows. Nothing is stored.',
                                                   'Ein Hahn ist offen. Die Fernwärme erwärmt das Trinkwasser im Durchfluss. Nichts wird gespeichert.'))
    both = ['heat', 'dhw']
    box(d, 'network', 0, 110, 140, 60, T('District heating', 'Fernwärme'), T('Network', 'Netz'),
        T('Hot water from the district heating network, often 70 to 110 °C. The utility owns the network.',
          'Heißes Wasser aus dem Fernwärmenetz, oft 70 bis 110 °C. Das Netz gehört dem Versorger.'))
    d.node('jp', 'junction', 224, 134)
    d.node('hx', 'heat_exchanger', 320, 120, label=T('Heat exchanger', 'Wärmetauscher'), detail=T('Heating', 'Heizung'),
           expl=T('Network water and house water flow on two sides of thin plates. Heat passes, water does not.',
                  'Netzwasser und Hauswasser fließen auf zwei Seiten dünner Platten. Die Wärme geht hindurch, das Wasser nicht.'))
    d.node('hxdhw', 'heat_exchanger', 320, 360, label=T('Heat exchanger', 'Wärmetauscher'), detail=T('Tap water', 'Trinkwasser'),
           expl=T('This plate exchanger warms drinking water only while a tap is open. Network water and drinking water never mix.',
                  'Dieser Plattenwärmetauscher erwärmt Trinkwasser nur bei offenem Hahn. Netzwasser und Trinkwasser mischen sich nie.'))
    d.node('jpr', 'junction', 174, 294)
    d.pipe('nflow', 'network', 'r', 'jp', 'l', 'flow', both, T('Network supply.', 'Netzvorlauf.'),
           markers=[d.marker(T('Shut-off and strainer', 'Absperrung und Schmutzfänger'),
                             T('Shut-off valves and a strainer at the house entry. They belong to the utility.',
                               'Absperrarmaturen und Schmutzfänger am Hauseintritt. Sie gehören dem Versorger.'), 0.25)])
    d.pipe('nheat', 'jp', 'r', 'hx', 'a1', 'flow', ['heat'])
    d.node('jpd', 'junction', 224, 334)
    d.node('jpb', 'junction', 224, 414)
    d.pipe('ndhw0', 'jp', 'b', 'jpd', 't', 'flow', ['dhw'])
    d.pipe('ndhw', 'jpd', 'r', 'hxdhw', 'a1', 'flow', ['dhw'],
           T('Network water for the hot-water exchanger.', 'Netzwasser für den Warmwasser-Wärmetauscher.'),
           points=[(270, 340), (270, 380)])
    d.pipe('nheatret', 'hx', 'a2', 'jpr', 'r', 'return', ['heat'], points=[(290, 180), (290, 300)],
           markers=[d.marker(T('Heating control valve', 'Regelventil Heizung'),
                             T('A motor valve sets how much network water flows, based on the outdoor temperature. It closes if house water gets too hot.',
                               'Ein Motorventil bestimmt je nach Außentemperatur den Netzwasserstrom. Es schließt, wenn das Hauswasser zu heiß wird.'), 0.5)])
    d.pipe('ndhwret', 'hxdhw', 'a2', 'jpb', 'r', 'return', ['dhw'],
           markers=[d.marker(T('Hot-water regulator', 'Warmwasserregler'),
                             T('Opens when a tap opens. It holds the tap water temperature steady.',
                               'Öffnet, wenn ein Hahn geöffnet wird. Er hält die Zapftemperatur konstant.'), 0.4)])
    d.pipe('ndhwret2', 'jpb', 'l', 'jpr', 'b', 'return', ['dhw'], points=[(180, 420)])
    d.pipe('standby', 'jpd', 'b', 'jpb', 't', 'flow', [], T('A thin bypass keeps the station warm between uses.', 'Ein dünner Bypass hält die Station zwischen den Zapfungen warm.'),
           markers=[d.marker(T('Standby bypass thermostat', 'Warmhaltethermostat'),
                             T('Lets a little network water through in summer. This keeps the station warm, so warm water arrives faster.',
                               'Lässt im Sommer etwas Netzwasser durch. So bleibt die Station warm und warmes Wasser kommt schneller.'), 0.5)])
    d.pipe('nret', 'jpr', 'l', 'network', 'b', 'return', both,
           T('Cooled network water goes back. Utilities want a low return temperature.', 'Abgekühltes Netzwasser geht zurück. Versorger wollen eine niedrige Rücklauftemperatur.'),
           points=[(70, 300)],
           markers=[d.marker(T('Heat meter', 'Wärmezähler'),
                             T('Measures the heat taken from the network, for the bill. It sits on the network side.',
                               'Misst für die Abrechnung die entnommene Wärme. Er sitzt auf der Netzseite.'), 0.3),
                    d.marker(T('Differential pressure controller', 'Differenzdruckregler'),
                             T('Keeps the pressure difference across the station constant, whatever the network pressure does.',
                               'Hält den Differenzdruck über der Station konstant, egal wie sich der Netzdruck ändert.'), 0.75)])
    d.node('pb', 'pump', 480, 124, label=T('Heating pump', 'Heizkreispumpe'), expl=T('The heating pump moves the house heating water.', 'Die Heizkreispumpe fördert das Heizungswasser im Haus.'))
    em = emitter(d, 'rad', 620, 112)
    d.pipe('prim', 'hx', 'b1', 'pb', 'in', 'flow', ['heat'], T('Warm heating water from the exchanger.', 'Warmes Heizwasser aus dem Wärmetauscher.'),
           markers=[mk(d, 'safety_heat')])
    d.pipe('hflow', 'pb', 'out', em, 'in', 'flow', ['heat'], markers=[mk(d, 'trv_gen', 0.6)])
    d.node('jv', 'junction', 534, 234)
    part(d, 'vessel', 'vessel', 'expansion_vessel', 480, 270)
    d.pipe('hret', em, 'out', 'jv', 'r', 'return', ['heat'])
    d.pipe('ret', 'jv', 'l', 'hx', 'b2', 'return', ['heat'],
           T('Cool water back to the heat exchanger.', 'Abgekühltes Wasser zurück zum Wärmetauscher.'),
           points=[(470, 240), (470, 180)], markers=[mk(d, 'filter', 0.5)])
    d.pipe('exp', 'vessel', 'p', 'jv', 'b', 'other', [])
    part(d, 'taps', 'taps', 'tap', 600, 360)
    part(d, 'main', 'main', 'box', 600, 440, w=120, h=48)
    d.pipe('hot', 'hxdhw', 'b1', 'taps', 'in', 'dhw', ['dhw'], T('Warm drinking water straight to the taps.', 'Warmes Trinkwasser direkt zu den Zapfstellen.'))
    d.pipe('cold', 'main', 'l', 'hxdhw', 'b2', 'cold', ['dhw'], T('Cold drinking water into the hot-water exchanger.', 'Kaltes Trinkwasser in den Warmwasser-Wärmetauscher.'),
           points=[(480, 464), (480, 420)],
           markers=[mk(d, 'safety_dhw', expl=T('Check valve and safety valve protect the cold water inlet of the station.',
                                               'Rückflussverhinderer und Sicherheitsventil sichern den Kaltwasserzulauf der Station.'))])
    d.step(T('Hot network water flows through the heating exchanger and back to the network.', 'Heißes Netzwasser fließt durch den Heizungs-Wärmetauscher und zurück ins Netz.'),
           ['network', 'jp', 'hx', 'jpr'], 'heat')
    d.step(T('On the house side a pump moves the heated water to the radiators.', 'Auf der Hausseite fördert eine Pumpe das erwärmte Wasser zu den Heizkörpern.'), ['hx', 'pb', em], 'heat')
    d.step(T('The cool water flows back to the exchanger. The vessel takes up expanding water.',
             'Das abgekühlte Wasser fließt zurück zum Wärmetauscher. Das Gefäß nimmt die Ausdehnung auf.'), [em, 'jv', 'vessel', 'hx'], 'heat')
    d.step(T('A tap opens and the regulator lets network water into the second exchanger.',
             'Ein Hahn geht auf und der Regler lässt Netzwasser in den zweiten Wärmetauscher.'), ['jp', 'ndhw', 'hxdhw'], 'dhw')
    d.step(T('Tap water warms while it passes the plates. No warm water waits in a tank.',
             'Das Trinkwasser erwärmt sich beim Durchströmen der Platten. Kein warmes Wasser wartet in einem Speicher.'), ['main', 'hxdhw', 'taps'], 'dhw')
    return d
