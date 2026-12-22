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
                    d.marker(*M['filter'], 0.7)])
    d.pipe('raise', 'jf', 'b', 'jrr', 't', 'flow', bm,
           T('While the buffer return is cold, hot flow water is mixed into the boiler return through this bypass.',
             'Solange der Pufferrücklauf kalt ist, wird über diesen Bypass heißes Vorlaufwasser in den Kesselrücklauf gemischt.'))
    part(d, 'vessel', 'vessel', 'expansion_vessel', 210, 250)
    d.pipe('exp', 'vessel', 'p', 'jrr', 'b', 'other', [])
    d.node('jh', 'junction', 460, 134)
    part(d, 'mixer', 'mixer', 'mixing_valve', 485, 124,
         expl=T('The buffer top can be 70 to 90 °C. The mixing valve blends in return water, so the radiators get only the temperature they need.',
                'Oben im Puffer können 70 bis 90 °C sein. Der Mischer mischt Rücklaufwasser bei, so bekommen die Heizkörper nur die nötige Temperatur.'))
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
    d.step(T('PC1 takes water from the buffer to the radiators, also when the fire is out. The mixing valve sets the temperature.',
             'PC1 holt Wasser aus dem Puffer zu den Heizkörpern, auch wenn das Feuer aus ist. Der Mischer regelt die Temperatur.'),
           ['buffer', 'jh', 'mixer', 'jby', 'pc1', em], 'heat')
    d.step(T('The tank pump loads the hot-water tank from the top of the buffer.', 'Die Ladepumpe lädt den Warmwasserspeicher aus dem oberen Teil des Puffers.'),
           ['jh', 'pcl', 'tank', 'buffer'], 'dhw')
    return d


@entry('district--indirect--rad--tank-3way', T('Station with hot-water tank', 'Station mit Warmwasserspeicher'),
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
