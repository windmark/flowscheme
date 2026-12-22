"""Split, ground source and exhaust air heat pumps."""
from base import HEATING, HPM, box, emitter, entry, new
from common import HP_MODES, dhw_tank, hp_front, modes, ret_backbone
from lib import T
from parts import mk, part


@entry('hp-air-split--direct--rad--tank-3way', T('No buffer', 'Ohne Puffer'),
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
           T('Refrigerant pipe between outdoor unit and house, hot gas when heating. In defrost the flow turns around. A certified installer must fill and test these pipes.',
             'Kältemittelleitung zwischen Außeneinheit und Haus, beim Heizen heißes Gas. Beim Abtauen kehrt sich die Richtung um. Ein zertifizierter Fachbetrieb muss diese Leitungen befüllen und prüfen.'),
           points=[(155, 140), (155, 95), (280, 95)])
    d.pipe('liquid', 'cond', 'l', 'outdoor', 'in', 'refrigerant', HPM,
           T('Refrigerant pipe back to the outdoor unit, liquid when heating. In defrost the flow turns around.', 'Kältemittelleitung zurück zur Außeneinheit, beim Heizen flüssig. Beim Abtauen kehrt sich die Richtung um.'), points=[(195, 140), (195, 164)])
    d.pipe('prim', 'cond', 'r', 'pc0', 'in', 'flow', HPM, markers=[mk(d, 'safety_heat')])
    d.pipe('prim2', 'pc0', 'out', 'heater', 'in', 'flow', HPM)
    d.pipe('prim3', 'heater', 'out', 'vw1', 'ab', 'flow', HPM)
    em = emitter(d, 'rad', 720, 112)
    d.pipe('hflow', 'vw1', 'a', em, 'in', 'flow', HEATING, markers=[mk(d, 'trv', 0.5)])
    back = ret_backbone(d, gen=('cond', 'b'), jret_x=274)
    d.pipe('hret', em, 'out', *back, 'return', HEATING,
           T('All the water flows through the radiators. Enough of them must stay open, or the system needs an overflow valve for the minimum flow.',
             'Das ganze Wasser fließt durch die Heizkörper. Genug davon müssen offen bleiben, sonst braucht die Anlage ein Überströmventil für den Mindestvolumenstrom.'))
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


@entry('hp-ground--direct--ufh--tank-3way', T('No buffer, floor heating', 'Ohne Puffer, Fußbodenheizung'),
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
    d.pipe('prim', 'hp', 'r', 'pc0', 'in', 'flow', gm, markers=[mk(d, 'safety_heat')])
    d.pipe('prim2', 'pc0', 'out', 'vw1', 'ab', 'flow', gm)
    em = emitter(d, 'ufh', 700, 92)
    d.pipe('hflow', 'vw1', 'a', em, 'in', 'flow', ['heat'], markers=[mk(d, 'limiter_direct', 0.6)])
    back = ret_backbone(d, gen=('hp', 'b'), modes_all=gm, jret_x=354, jv_x=494)
    d.pipe('hret', em, 'out', *back, 'return', ['heat'],
           T('Enough floor loops must stay open for the minimum flow of the heat pump.', 'Genug Fußbodenkreise müssen für den Mindestvolumenstrom der Wärmepumpe offen bleiben.'))
    dhw_tank(d, x=420, charge_from=('vw1', 'b'), charge_pts=[(595, 420), (400, 420), (400, 484)], ret_to=('jret', 'b'), ret_pts=[(360, 508)])
    d.step(T('Brine flows through pipes in the ground and picks up heat. The ground stays much warmer than the air in winter.',
             'Sole fließt durch Rohre im Erdreich und nimmt Wärme auf. Das Erdreich bleibt auch im Winter deutlich wärmer als die Luft.'), ['ground', 'pb'], 'heat')
    d.step(T('The heat pump lifts the heat to heating temperature. PC0 pumps the warm water on.', 'Die Wärmepumpe hebt die Wärme auf Heiztemperatur. PC0 pumpt das warme Wasser weiter.'),
           ['hp', 'pc0'], 'heat')
    d.step(T('The floor heating gives the heat to the rooms at low temperature.', 'Die Fußbodenheizung gibt die Wärme mit niedriger Temperatur an die Räume ab.'), [em], 'heat')
    d.step(T('For hot water VW1 switches to the tank.', 'Für Warmwasser schaltet VW1 auf den Speicher um.'), ['vw1', 'tank'], 'dhw')
    return d


@entry('hp-ground--direct-cooling--ufh--tank-3way', T('Passive cooling through the floor', 'Passive Kühlung über den Boden'),
       T('Ground source heat pump with passive cooling', 'Sole-Wärmepumpe mit passiver Kühlung'),
       T('In summer the cool ground cools the floor through a small heat exchanger. The compressor stays off.',
         'Im Sommer kühlt das kühle Erdreich den Boden über einen kleinen Wärmetauscher. Der Verdichter bleibt aus.'),
       'hp-ground', 'direct-cooling', ['ufh'], 'tank-3way',
       ['brine', 'geothermal', 'Erdwärme', 'Sole', 'passive cooling', 'natural cooling', 'passive Kühlung', 'Natural Cooling', 'no-buffer'])
def b_ground_cool(e):
    d = new(e)
    d.mode('heat', *HP_MODES['heat'])
    d.mode('dhw', *HP_MODES['dhw'])
    d.mode('cool', T('Passive cooling', 'Passive Kühlung'),
           T('The ground cools the floor and the compressor stays off. Hot water stays possible, then the compressor runs.',
             'Das Erdreich kühlt den Boden, der Verdichter bleibt aus. Warmwasser bleibt möglich, dann läuft der Verdichter.'))
    gm, hc, am = ('heat', 'dhw'), ('heat', 'cool'), ('heat', 'dhw', 'cool')
    box(d, 'ground', 0, 110, 140, 60, T('Ground loop', 'Erdsonde / Kollektor'), T('Borehole or collector', 'Bohrung oder Fläche'),
        T('Pipes in the ground carry a frost-proof brine. The ground gives heat in winter and takes heat in summer.',
          'Rohre im Erdreich führen frostfeste Sole. Das Erdreich gibt im Winter Wärme und nimmt sie im Sommer auf.'))
    d.node('indoor', 'frame', 365, 80, label=T('Indoor unit', 'Inneneinheit'), w=355, h=120)
    d.node('pb', 'pump', 170, 124, label=T('Brine pump', 'Solepumpe'),
           expl=T('The brine pump moves the brine through the ground loop, also for cooling.',
                  'Die Solepumpe bewegt die Sole durch den Erdkreis, auch beim Kühlen.'))
    d.node('vbrine', 'valve_3way', 260, 124, label=T('Brine valve', 'Soleventil'),
           expl=T('This 3-way valve sends the brine to the heat pump or to the cooling exchanger.',
                  'Dieses 3-Wege-Ventil schickt die Sole zur Wärmepumpe oder zum Kühlwärmetauscher.'))
    box(d, 'hp', 380, 100, 140, 80, T('Heat pump', 'Wärmepumpe'), T('Compressor inside', 'Verdichter innen'),
        T('The heat pump lifts heat from the brine to heating temperature. It does not run for passive cooling.',
          'Die Wärmepumpe hebt Wärme aus der Sole auf Heiztemperatur. Für die passive Kühlung läuft sie nicht.'))
    d.node('jb', 'junction', 64, 49)
    d.pipe('brine1', 'ground', 'r', 'pb', 'in', 'other', am, T('Brine comes up from the ground.', 'Sole kommt aus dem Erdreich.'),
           markers=[d.marker(T('Brine safety group', 'Sole-Sicherheitsgruppe'),
                             T('Expansion vessel, safety valve, pressure gauge and strainer protect the brine circuit.',
                               'Ausdehnungsgefäß, Sicherheitsventil, Manometer und Schmutzfänger schützen den Solekreis.'), 0.5)])
    d.pipe('brine2', 'pb', 'out', 'vbrine', 'ab', 'other', am)
    d.pipe('brine3', 'vbrine', 'a', 'hp', 'l', 'other', gm, T('Brine to the heat pump.', 'Sole zur Wärmepumpe.'))
    d.pipe('brine4', 'hp', 't', 'jb', 'r', 'other', gm, T('Cooled brine leaves the heat pump.', 'Abgekühlte Sole verlässt die Wärmepumpe.'),
           points=[(450, 55)])
    d.pipe('brine5', 'jb', 'b', 'ground', 't', 'other', am, T('The brine goes back into the ground.', 'Die Sole fließt zurück ins Erdreich.'))
    d.node('hx', 'heat_exchanger', 220, 360, label=T('Cooling exchanger', 'Kühlwärmetauscher'),
           expl=T('Cool brine takes heat from the floor water here. Brine and heating water never mix.',
                  'Kühle Sole nimmt hier Wärme aus dem Bodenwasser auf. Sole und Heizwasser mischen sich nie.'))
    d.pipe('coolbrine', 'vbrine', 'b', 'hx', 'a1', 'other', ['cool'], T('For cooling the brine goes to the exchanger.', 'Zum Kühlen fließt die Sole zum Wärmetauscher.'),
           points=[(295, 220), (195, 220), (195, 380)])
    d.pipe('coolbrineret', 'hx', 'a2', 'jb', 'l', 'other', ['cool'], T('The slightly warmer brine goes back to the ground.', 'Die etwas wärmere Sole fließt zurück ins Erdreich.'),
           points=[(-30, 420), (-30, 55)])
    part(d, 'pc0', 'pc0', 'pump', 540, 124, expl=T('PC0 moves heating water through the heat pump. Enough floor loops must stay open for its minimum flow.',
                                                    'PC0 bewegt das Heizwasser durch die Wärmepumpe. Genug Bodenkreise müssen für den Mindestvolumenstrom offen bleiben.'))
    part(d, 'vw1', 'vw1', 'valve_3way', 630, 124)
    d.pipe('prim', 'hp', 'r', 'pc0', 'in', 'flow', gm, markers=[mk(d, 'safety_heat')])
    d.pipe('prim2', 'pc0', 'out', 'vw1', 'ab', 'flow', gm)
    d.node('vcool', 'valve_3way', 735, 124, label=T('VW cool', 'VW Kühlen'),
           expl=T('This 3-way valve connects the floor to the heat pump or to the cooling circuit.',
                  'Dieses 3-Wege-Ventil verbindet den Boden mit der Wärmepumpe oder dem Kühlkreis.'))
    em = emitter(d, 'ufh', 870, 112)
    d.pipe('hflow', 'vw1', 'a', 'vcool', 'ab', 'flow', ['heat'])
    d.pipe('floorflow', 'vcool', 'a', em, 'in', 'flow', hc,
           T('Warm water in winter, cool water in summer.', 'Im Winter warmes Wasser, im Sommer kühles Wasser.'),
           markers=[d.marker(T('Humidity switch and flow sensor', 'Feuchteschalter und Vorlauffühler'),
                             T('They stop cooling before water condenses on pipes or floor. A room sensor helps with control.',
                               'Sie stoppen die Kühlung, bevor sich Wasser an Rohren oder Boden niederschlägt. Ein Raumfühler hilft beim Regeln.'), 0.25), mk(d, 'limiter_direct', 0.8)])
    d.node('jsp', 'junction', 934, 294)
    back = ret_backbone(d, gen=('hp', 'b'), modes_all=gm, jret_x=444, jv_x=834)
    d.pipe('floorret', em, 'out', 'jsp', 't', 'return', hc,
           T('Water from the floor loops. Actuators must stay open for cooling.', 'Wasser aus den Bodenkreisen. Die Stellantriebe müssen beim Kühlen offen bleiben.'))
    d.pipe('hret', 'jsp', 'l', *back, 'return', ['heat'])
    d.node('jby', 'junction', 509, 454)
    d.pipe('coolret', 'jsp', 'b', 'jby', 'r', 'return', ['cool'], T('For cooling the floor water takes this way.', 'Zum Kühlen nimmt das Bodenwasser diesen Weg.'),
           points=[(940, 460)])
    d.pipe('coolhx', 'jby', 'l', 'hx', 'b2', 'return', ['cool'], T('Floor water flows into the cooling exchanger.', 'Das Bodenwasser fließt in den Kühlwärmetauscher.'),
           points=[(360, 460), (360, 420)])
    part(d, 'mixer', 'mixer', 'mixing_valve', 480, 364, label=T('Cooling mixer', 'Kühlmischer'),
         expl=T('The mixer blends cooled water with floor return water. So the floor never gets too cold.',
                'Der Mischer mischt gekühltes Wasser mit Rücklaufwasser. So wird der Boden nie zu kalt.'))
    d.node('pcool', 'pump', 590, 364, label=T('Cool pump', 'Kühlpumpe'),
           expl=T('This pump moves the floor water during cooling. It draws from the mixer.',
                  'Diese Pumpe bewegt beim Kühlen das Bodenwasser. Sie saugt aus dem Mischer.'))
    d.pipe('coolcold', 'hx', 'b1', 'mixer', 'hot', 'flow', ['cool'], T('Cooled water leaves the exchanger.', 'Gekühltes Wasser verlässt den Wärmetauscher.'),
           markers=[d.marker(T('Frost thermostat', 'Frostschutzthermostat'),
                             T('Stops cooling if the water at the exchanger gets close to freezing.',
                               'Stoppt die Kühlung, wenn das Wasser am Wärmetauscher dem Gefrierpunkt nahe kommt.'), 0.3)])
    d.pipe('coolby', 'jby', 't', 'mixer', 'cold', 'return', ['cool'], T('Bypass with warmer return water.', 'Bypass mit wärmerem Rücklaufwasser.'))
    d.pipe('coolmix', 'mixer', 'mix', 'pcool', 'in', 'flow', ['cool'])
    d.pipe('coolflow', 'pcool', 'out', 'vcool', 'b', 'flow', ['cool'], T('Cool water to the floor.', 'Kühles Wasser zum Boden.'), points=[(770, 380)])
    dhw_tank(d, x=730, y=500, charge_from=('vw1', 'b'), charge_pts=[(665, 544)], ret_to=('jret', 'b'), ret_pts=[(450, 568)])
    d.step(T('In winter the brine takes heat from the ground. The heat pump lifts it to heating temperature.',
             'Im Winter nimmt die Sole Wärme aus dem Erdreich auf. Die Wärmepumpe hebt sie auf Heiztemperatur.'), ['ground', 'pb', 'vbrine', 'hp'], 'heat')
    d.step(T('PC0 pumps warm water through both valves into the floor.', 'PC0 pumpt warmes Wasser durch beide Ventile in den Boden.'), ['pc0', 'vw1', 'vcool', em], 'heat')
    d.step(T('For hot water VW1 switches to the tank coil.', 'Für Warmwasser schaltet VW1 auf die Speicherwendel um.'), ['vw1', 'tank'], 'dhw')
    d.step(T('In summer the brine flows through the cooling exchanger. The compressor stays off.',
             'Im Sommer fließt die Sole durch den Kühlwärmetauscher. Der Verdichter bleibt aus.'), ['vbrine', 'coolbrine', 'hx', 'coolbrineret'], 'cool')
    d.step(T('A small pump moves floor water through the other side. The floor passes room heat to the ground.',
             'Eine kleine Pumpe bewegt Bodenwasser durch die andere Seite. Der Boden gibt Raumwärme ans Erdreich ab.'), ['pcool', 'mixer', 'vcool', em, 'hx'], 'cool')
    d.step(T('A humidity switch stops cooling before condensation forms.', 'Ein Feuchteschalter stoppt die Kühlung, bevor Kondenswasser entsteht.'),
           ['floorflow', em], 'cool')
    return d


@entry('hp-exhaust--direct--ufh--tank-3way', T('Exhaust air, built-in tank', 'Abluft, Speicher eingebaut'),
       T('Exhaust air heat pump with built-in hot water tank', 'Abluftwärmepumpe mit eingebautem Warmwasserspeicher'),
       T('One indoor cabinet ventilates the house and takes heat from the used air. Tank and switching valve are built in.',
         'Ein Gerät im Haus lüftet und gewinnt Wärme aus der Abluft. Speicher und Umschaltventil sind eingebaut.'),
       'hp-exhaust', 'direct', ['ufh'], 'tank-3way',
       ['exhaust air', 'Abluft', 'Abluftwärmepumpe', 'ventilation', 'Lüftung', 'compact unit', 'Kompaktgerät', 'Fertighaus', 'prefab'])
def b_exhaust(e):
    d = new(e)
    hm = ('heat', 'dhw')
    d.mode('heat', T('Heating', 'Heizen'), T('The heat pump takes heat from used air and heats the rooms.',
                                             'Die Wärmepumpe nimmt Wärme aus der Abluft und heizt die Räume.'))
    d.mode('dhw', *HP_MODES['dhw'])
    d.node('indoor', 'frame', 225, 60, label=T('One cabinet', 'Ein Gerät'), w=495, h=465)
    box(d, 'extract', 0, 110, 140, 60, T('Extract air', 'Abluft'), T('Kitchen, bath, WC', 'Küche, Bad, WC'),
        T('Ducts draw used air from damp rooms. Fresh air enters through inlets in the outer walls.',
          'Kanäle saugen verbrauchte Luft aus Feuchträumen ab. Frischluft strömt durch Öffnungen in den Außenwänden nach.'))
    box(d, 'exhaust', 0, 0, 140, 48, T('Outside', 'Ins Freie'), T('Cooled air', 'Abgekühlte Luft'),
        T('The cooled air leaves the house through an insulated duct.', 'Die abgekühlte Luft verlässt das Haus durch einen gedämmten Kanal.'))
    box(d, 'hp', 250, 100, 150, 80, T('Heat pump', 'Wärmepumpe'), T('Fan and compressor', 'Ventilator, Verdichter'),
        T('A fan moves the used air over the evaporator. The compressor lifts that heat into the heating water.',
          'Ein Ventilator führt die Abluft über den Verdampfer. Der Verdichter hebt diese Wärme in das Heizwasser.'))
    d.pipe('air1', 'extract', 'r', 'hp', 'l', 'other', hm, T('Warm used air to the heat pump.', 'Warme Abluft zur Wärmepumpe.'))
    d.pipe('air2', 'hp', 't', 'exhaust', 'r', 'other', hm, T('Cooled air out of the house.', 'Abgekühlte Luft aus dem Haus.'))
    part(d, 'pc0', 'pc0', 'pump', 430, 124, expl=T('The built-in pump moves the heating water.', 'Die eingebaute Pumpe bewegt das Heizwasser.'))
    part(d, 'heater', 'heater', 'heater', 520, 124,
         expl=T('A built-in electric heater. It helps when the air holds too little heat.',
                'Ein eingebauter Elektro-Heizstab. Er hilft, wenn die Luft zu wenig Wärme liefert.'))
    part(d, 'vw1', 'vw1', 'valve_3way', 630, 124, expl=T('The built-in valve sends warm water to the floor or to the tank coil.',
                                                        'Das eingebaute Ventil schickt warmes Wasser in den Boden oder in die Speicherwendel.'))
    d.pipe('prim', 'hp', 'r', 'pc0', 'in', 'flow', hm, markers=[mk(d, 'safety_heat')])
    d.pipe('prim2', 'pc0', 'out', 'heater', 'in', 'flow', hm)
    d.pipe('prim3', 'heater', 'out', 'vw1', 'ab', 'flow', hm)
    em = emitter(d, 'ufh', 780, 112)
    d.pipe('hflow', 'vw1', 'a', em, 'in', 'flow', ['heat'],
           markers=[d.marker(T('Open loops', 'Offene Kreise'),
                             T('Enough loops must stay open for the minimum flow of the heat pump.',
                               'Genug Kreise müssen für den Mindestvolumenstrom der Wärmepumpe offen bleiben.'), 0.3), mk(d, 'limiter_direct', 0.75)])
    back = ret_backbone(d, gen=('hp', 'b'), modes_all=hm, jret_x=319, jv_x=499)
    d.pipe('hret', em, 'out', *back, 'return', ['heat'])
    dhw_tank(d, x=520, y=420, charge_from=('vw1', 'b'), charge_pts=[(665, 400), (500, 400), (500, 464)], ret_to=('jret', 'b'), ret_pts=[(325, 488)])
    d._n['tank']['data']['detail'] = T('Built in', 'Eingebaut')
    d.step(T('A fan draws used air from damp rooms. The cooled air goes outside.',
             'Ein Ventilator saugt verbrauchte Luft aus Feuchträumen ab. Die abgekühlte Luft geht ins Freie.'), ['extract', 'hp', 'exhaust'], 'heat')
    d.step(T('The heat pump moves the heat from this air into the water.', 'Die Wärmepumpe bringt die Wärme aus dieser Luft ins Wasser.'), ['hp', 'pc0'], 'heat')
    d.step(T('The warm water flows through the floor loops.', 'Das warme Wasser fließt durch die Fußbodenkreise.'), ['vw1', em], 'heat')
    d.step(T('For hot water the built-in valve switches to the built-in tank.', 'Für Warmwasser schaltet das eingebaute Ventil auf den eingebauten Speicher.'),
           ['vw1', 'tank'], 'dhw')
    d.step(T('The electric heater helps when the air holds too little heat.', 'Der Heizstab hilft, wenn die Luft zu wenig Wärme liefert.'), ['heater'], 'heat')
    return d
