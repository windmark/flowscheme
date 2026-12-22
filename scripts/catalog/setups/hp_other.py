"""Split and ground source heat pumps."""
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
           T('Refrigerant pipe between outdoor unit and house, hot gas when heating. A certified installer must fill and test these pipes.',
             'Kältemittelleitung zwischen Außeneinheit und Haus, beim Heizen heißes Gas. Ein zertifizierter Fachbetrieb muss diese Leitungen befüllen und prüfen.'),
           points=[(155, 140), (155, 95), (280, 95)])
    d.pipe('liquid', 'cond', 'l', 'outdoor', 'in', 'refrigerant', HPM,
           T('Refrigerant pipe back to the outdoor unit, liquid when heating.', 'Kältemittelleitung zurück zur Außeneinheit, beim Heizen flüssig.'), points=[(195, 140), (195, 164)])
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
