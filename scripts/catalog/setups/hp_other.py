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
    d.step(T('Two copper pipes connect the outdoor unit and the house. One brings hot refrigerant in, the other takes it back as a liquid.', 'Zwei Kupferleitungen verbinden Außeneinheit und Haus. Eine bringt heißes Kältemittel hinein, die andere führt es flüssig zurück.'),
           ['outdoor', 'cond'], 'heat')
    d.step(T('In the condenser the refrigerant gives its heat to the water. The primary pump moves the water on.', 'Im Verflüssiger gibt das Kältemittel seine Wärme an das Wasser ab. Die Primärpumpe fördert das Wasser weiter.'),
           ['cond', 'pc0'], 'heat')
    d.step(T('The radiators give the heat to the rooms.', 'Die Heizkörper geben die Wärme an die Räume ab.'), [em], 'heat')
    d.step(T('For hot water the 3-way valve switches to the tank.', 'Für Warmwasser schaltet das 3-Wege-Ventil auf den Speicher um.'), ['vw1', 'tank'], 'dhw')
    d.step(T('No water runs outside, so frost cannot burst a pipe. The refrigerant pipes need an F-gas certified installer.',
             'Draußen fließt kein Wasser, Frost kann also kein Rohr sprengen. Für die Kältemittelleitungen braucht es einen Fachbetrieb mit Kältetechnik-Zertifikat.'),
           ['gas', 'liquid'], 'heat')
    d.step(T('In defrost the refrigerant flow reverses for a few minutes and takes heat from the heating water. The water keeps flowing the same way.',
             'Beim Abtauen kehrt sich der Kältemittelfluss einige Minuten um und entzieht dem Heizwasser Wärme. Das Wasser fließt dabei in dieselbe Richtung.'),
           ['outdoor', 'cond', 'pc0'], 'defrost')
    return d


@entry('hp-ground--direct--ufh--tank-3way', T('No buffer, floor heating', 'Ohne Puffer, Fußbodenheizung'),
       T('Ground source heat pump, floor heating', 'Sole-Wärmepumpe (Erdwärme), Fußbodenheizung'),
       T('A brine loop in the ground delivers heat at a much steadier temperature than the air. The heat pump stands inside and needs no defrost.',
         'Ein Solekreis im Erdreich liefert Wärme mit viel gleichmäßigerer Temperatur als die Luft. Die Wärmepumpe steht im Haus und muss nicht abtauen.'),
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
    part(d, 'pc0', 'pc0', 'pump', 460, 104, expl=T('The primary pump moves water through the heat pump. It must keep a minimum flow.',
                                                   'Die Primärpumpe bewegt das Wasser durch die Wärmepumpe. Sie muss einen Mindestvolumenstrom halten.'))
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
    d.step(T('The heat pump lifts the heat to heating temperature. The primary pump moves the warm water on.', 'Die Wärmepumpe hebt die Wärme auf Heiztemperatur. Die Primärpumpe fördert das warme Wasser weiter.'),
           ['hp', 'pc0'], 'heat')
    d.step(T('The floor heating gives the heat to the rooms at low temperature.', 'Die Fußbodenheizung gibt die Wärme mit niedriger Temperatur an die Räume ab.'), [em], 'heat')
    d.step(T('For hot water the 3-way valve switches to the tank.', 'Für Warmwasser schaltet das 3-Wege-Ventil auf den Speicher um.'), ['vw1', 'tank'], 'dhw')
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
    part(d, 'vw1', 'vw1', 'valve_3way', 630, 124, expl=T('The built-in valve sends warm water to the floor heating or to the tank coil.',
                                                        'Das eingebaute Ventil schickt warmes Wasser in die Fußbodenheizung oder in die Speicherwendel.'))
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


@entry('hp-ground--buffer-cooling--ufh--tank-3way', T('Buffer and passive cooling', 'Puffer und passive Kühlung'),
       T('Ground source heat pump with buffer and passive cooling', 'Sole-Wärmepumpe mit Puffer und passiver Kühlung'),
       T('In summer the cool ground cools the floor through a small heat exchanger. The compressor is only needed for hot water.',
         'Im Sommer kühlt das kühle Erdreich den Boden über einen kleinen Wärmetauscher. Der Verdichter läuft nur für Warmwasser.'),
       'hp-ground', 'buffer-cooling', ['ufh'], 'tank-3way',
       ['brine', 'geothermal', 'Erdwärme', 'Sole', 'passive cooling', 'natural cooling', 'passive Kühlung', 'natürliche Kühlung', 'parallel buffer', 'Parallelpuffer'])
def b_ground_cool(e):
    d = new(e)
    d.mode('heat', *HP_MODES['heat'])
    d.mode('dhw', T('Hot water', 'Warmwasser'), T('The heat pump heats the hot-water tank. The floor keeps running from the buffer.',
                                                   'Die Wärmepumpe lädt den Warmwasserspeicher. Der Boden läuft weiter über den Puffer.'))
    d.mode('cool', T('Passive cooling', 'Passive Kühlung'),
           T('The ground cools the floor and the compressor is off. The heat pump can still make hot water, because the brine has two paths.',
             'Das Erdreich kühlt den Boden, der Verdichter ist aus. Die Wärmepumpe kann trotzdem Warmwasser bereiten, weil die Sole zwei Wege hat.'))
    gm, hc = ('heat', 'dhw'), ('heat', 'dhw', 'cool')
    box(d, 'ground', 0, 110, 140, 60, T('Borehole', 'Erdsonde'), T('Vertical pipes', 'Senkrechte Bohrung'),
        T('Pipes deep in the ground carry a frost-proof brine. The ground gives heat in winter and takes heat in summer.',
          'Rohre tief im Erdreich führen frostfeste Sole. Das Erdreich gibt im Winter Wärme und nimmt sie im Sommer auf.'))
    d.node('jbs', 'junction', 184, 134)
    d.node('pb', 'pump', 230, 124, label=T('Brine pump', 'Solepumpe'),
           expl=T('The brine pump feeds the heat pump. Passive cooling does not need it.', 'Die Solepumpe versorgt die Wärmepumpe. Für die passive Kühlung wird sie nicht gebraucht.'))
    box(d, 'hp', 350, 100, 140, 80, T('Heat pump', 'Wärmepumpe'), T('Compressor inside', 'Verdichter innen'),
        T('The heat pump lifts heat from the brine to heating temperature. It does not run for passive cooling.',
          'Die Wärmepumpe hebt Wärme aus der Sole auf Heiztemperatur. Für die passive Kühlung läuft sie nicht.'))
    d.node('jb', 'junction', 64, 49)
    d.pipe('brine1', 'ground', 'r', 'jbs', 'l', 'other', hc, T('Brine comes up from the ground.', 'Sole kommt aus dem Erdreich.'),
           markers=[d.marker(T('Brine safety group', 'Sole-Sicherheitsgruppe'),
                             T('Expansion vessel, safety valve, pressure gauge and strainer protect the brine circuit.',
                               'Ausdehnungsgefäß, Sicherheitsventil, Manometer und Schmutzfänger schützen den Solekreis.'), 0.5)])
    d.pipe('brine2', 'jbs', 'r', 'pb', 'in', 'other', gm)
    d.pipe('brine3', 'pb', 'out', 'hp', 'l', 'other', gm, T('Brine to the heat pump.', 'Sole zur Wärmepumpe.'), markers=[mk(d, 'check')])
    d.pipe('brine4', 'hp', 't', 'jb', 'r', 'other', gm, T('Cooled brine leaves the heat pump.', 'Abgekühlte Sole verlässt die Wärmepumpe.'), points=[(420, 55)])
    d.pipe('brine5', 'jb', 'b', 'ground', 't', 'other', hc, T('The brine goes back into the ground.', 'Die Sole fließt zurück ins Erdreich.'))
    d.node('pcool', 'pump', 220, 380, label=T('Cooling pump', 'Kühlpumpe'),
           expl=T('This pump sends the brine to the cooling exchanger. It runs only for cooling.', 'Diese Pumpe schickt die Sole zum Kühlwärmetauscher. Sie läuft nur beim Kühlen.'))
    d.node('hx', 'heat_exchanger', 340, 376, label=T('Cooling exchanger', 'Kühlwärmetauscher'),
           expl=T('Cool brine takes heat from the floor water here. Brine and heating water never mix.',
                  'Kühle Sole nimmt hier Wärme aus dem Wasser der Fußbodenheizung auf. Sole und Heizwasser mischen sich nie.'))
    d.pipe('coolbrine', 'jbs', 'b', 'pcool', 'in', 'other', ['cool'], T('For cooling the brine takes its own path past the heat pump.', 'Zum Kühlen nimmt die Sole einen eigenen Weg an der Wärmepumpe vorbei.'),
           points=[(190, 396)])
    d.pipe('coolbrine2', 'pcool', 'out', 'hx', 'a1', 'other', ['cool'])
    d.pipe('coolbrineret', 'hx', 'a2', 'jb', 'l', 'other', ['cool'], T('The slightly warmer brine goes back to the ground.', 'Die etwas wärmere Sole fließt zurück ins Erdreich.'),
           points=[(320, 436), (320, 470), (-30, 470), (-30, 55)], markers=[mk(d, 'check', 0.35)])
    part(d, 'pc0', 'pc0', 'pump', 520, 124, expl=T('The primary pump moves heating water through the heat pump into the buffer or the tank coil.',
                                                    'Die Primärpumpe bewegt das Heizwasser durch die Wärmepumpe in den Puffer oder in die Speicherwendel.'))
    part(d, 'vw1', 'vw1', 'valve_3way', 610, 124)
    d.pipe('prim', 'hp', 'r', 'pc0', 'in', 'flow', gm, markers=[mk(d, 'safety_heat')])
    d.pipe('prim2', 'pc0', 'out', 'vw1', 'ab', 'flow', gm)
    part(d, 'buffer_parallel', 'buffer', 'buffer_tank', 730, 116)
    d.pipe('charge1', 'vw1', 'a', 'buffer', 'l1', 'flow', ['heat'])
    back = ret_backbone(d, gen=('hp', 'b'), modes_all=gm, jret_x=484, jv_x=564)
    d.pipe('charge2', 'buffer', 'l2', *back, 'return', ['heat'])
    d.node('vcool', 'valve_3way', 850, 124, label=T('Cooling valve', 'Kühlventil'),
           expl=T('This 3-way valve feeds the floor from the buffer in winter and from the cooling exchanger in summer.',
                  'Dieses 3-Wege-Ventil versorgt den Boden im Winter aus dem Puffer und im Sommer aus dem Kühlwärmetauscher.'))
    part(d, 'mixer', 'mixer', 'mixing_valve', 960, 124, expl=T('The mixing valve blends in return water. It keeps the floor from getting too warm or too cold.',
                                                               'Der Mischer mischt Rücklaufwasser bei. So wird der Boden weder zu warm noch zu kalt.'))
    part(d, 'pc1', 'pc1', 'pump', 1070, 124, label=T('Floor pump', 'Fußbodenpumpe'), expl=T('The floor pump moves the water through the floor, in winter and in summer.', 'Die Fußbodenpumpe fördert das Wasser durch den Boden, im Winter und im Sommer.'))
    em = emitter(d, 'ufh', 1240, 112)
    d.pipe('sec1', 'buffer', 'r1', 'vcool', 'ab', 'flow', gm)
    d.pipe('sec2', 'vcool', 'a', 'mixer', 'hot', 'flow', hc)
    d.pipe('sec3', 'mixer', 'mix', 'pc1', 'in', 'flow', hc)
    d.pipe('floorflow', 'pc1', 'out', em, 'in', 'flow', hc, T('Warm water in winter, cool water in summer.', 'Im Winter warmes Wasser, im Sommer kühles Wasser.'),
           markers=[d.marker(T('Humidity sensor', 'Feuchtefühler'),
                             T('It stops the cooling before water condenses on pipes or floor.', 'Er stoppt die Kühlung, bevor sich Wasser an Rohren oder Boden niederschlägt.'), 0.3),
                    mk(d, 'limiter', 0.7)])
    d.node('jby', 'junction', 989, 206)
    d.node('jsp', 'junction', 914, 206)
    d.pipe('floorret', em, 'out', 'jby', 'r', 'return', hc, T('Water from the floor loops. The room valves must stay open for cooling.', 'Wasser aus den Fußbodenkreisen. Die Raumventile müssen beim Kühlen offen bleiben.'))
    d.pipe('bypass', 'jby', 't', 'mixer', 'cold', 'return', hc, T('Return water for the mixing valve.', 'Rücklaufwasser für den Mischer.'))
    d.pipe('secret', 'jby', 'l', 'jsp', 'r', 'return', hc)
    d.pipe('secret2', 'jsp', 'l', 'buffer', 'r2', 'return', gm)
    d.pipe('coolret', 'jsp', 'b', 'hx', 'b2', 'return', ['cool'], T('For cooling the floor water flows to the cooling exchanger.', 'Zum Kühlen fließt das Wasser der Fußbodenheizung zum Kühlwärmetauscher.'), points=[(920, 436)])
    d.pipe('coolflow', 'hx', 'b1', 'vcool', 'b', 'flow', ['cool'], T('Cooled water to the floor.', 'Gekühltes Wasser zum Boden.'), points=[(885, 396)])
    dhw_tank(d, x=680, y=500, charge_from=('vw1', 'b'), charge_pts=[(645, 544)], ret_to=('jret', 'b'), ret_pts=[(490, 568)])
    d.step(T('In winter the brine takes heat from the ground. The heat pump lifts it to heating temperature.',
             'Im Winter nimmt die Sole Wärme aus dem Erdreich auf. Die Wärmepumpe hebt sie auf Heiztemperatur.'), ['ground', 'jbs', 'pb', 'hp'], 'heat')
    d.step(T('The primary pump loads the buffer. The floor pump moves the warm water through the floor.', 'Die Primärpumpe lädt den Puffer. Die Fußbodenpumpe fördert das warme Wasser durch die Fußbodenheizung.'), ['pc0', 'buffer', 'vcool', 'mixer', 'pc1', em], 'heat')
    d.step(T('For hot water the 3-way valve switches to the tank coil.', 'Für Warmwasser schaltet das 3-Wege-Ventil auf die Speicherwendel um.'), ['vw1', 'tank'], 'dhw')
    d.step(T('In summer the cooling pump sends the brine through the cooling exchanger. The compressor stays off.',
             'Im Sommer schickt die Kühlpumpe die Sole durch den Kühlwärmetauscher. Der Verdichter bleibt aus.'), ['ground', 'jbs', 'pcool', 'hx', 'coolbrineret'], 'cool')
    d.step(T('The cooling valve switches over. The floor pump moves cool water through the floor, which passes room heat to the ground.',
             'Das Kühlventil schaltet um. Die Fußbodenpumpe bewegt kühles Wasser durch den Boden, der die Raumwärme ans Erdreich abgibt.'), ['vcool', 'mixer', 'pc1', em, 'hx'], 'cool')
    d.step(T('A humidity sensor stops cooling before condensation forms.', 'Ein Feuchtefühler stoppt die Kühlung, bevor Kondenswasser entsteht.'), ['floorflow', em], 'cool')
    return d
