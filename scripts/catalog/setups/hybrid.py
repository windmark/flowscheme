"""Heat pump together with a boiler."""
from base import emitter, entry, new, parallel, std_dhw
from common import HP_MODES, hp_front, modes, ret_backbone
from lib import T
from parts import mk, part


HYB = ('heat', 'gas', 'dhw', 'defrost')


@entry('hybrid--separator--rad--tank-3way', T('Both on a separator', 'Beide an einer Weiche'),
       T('Hybrid: heat pump and gas boiler on a separator', 'Hybrid: Wärmepumpe und Gaskessel an einer hydraulischen Weiche'),
       T('Heat pump and gas boiler both feed a hydraulic separator. The boiler helps on cold days or takes over when the heat pump is not efficient.',
         'Wärmepumpe und Gaskessel speisen beide eine hydraulische Weiche. Der Kessel hilft an kalten Tagen oder übernimmt, wenn die Wärmepumpe nicht effizient ist.'),
       'hybrid', 'separator', ['rad'], 'tank-3way', ['hybrid', 'bivalent parallel', 'gas boiler', 'low-loss header'])
def b_hybrid_sep(e):
    d = new(e)
    modes(d, HP_MODES, HYB)
    hm = ('heat', 'gas', 'defrost')
    front = hp_front(d, modes_all=HYB, heater=False)
    back = ret_backbone(d, modes_all=HYB, jv_x=294)
    d.node('jbf', 'junction', 524, 134)
    d.node('jbr', 'junction', 444, 294)
    d.pipe('hpflow', *front, 'jbf', 'l', 'flow', hm, markers=[mk(d, 'check', 0.5)])
    d.pipe('hpret', 'jbr', 'l', *back, 'return', hm)
    em, _ = parallel(d, ('jbf', 'r'), separator=True, back=('jbr', 'r'), heat_modes=hm, sec_modes=hm,
                     charge2_pts=[(545, 212), (545, 300)])
    part(d, 'gas_boiler', 'boiler', 'box', 470, 330, w=120, h=60, detail=T('With own pump', 'Mit eigener Pumpe'),
         expl=T('The gas boiler helps on very cold days or takes over. It has its own pump and its own safety valve. Nothing may shut the valve off from the boiler.',
                'Der Gaskessel hilft an sehr kalten Tagen oder übernimmt ganz. Er hat eine eigene Pumpe und ein eigenes Sicherheitsventil. Es darf vom Kessel nicht absperrbar sein.'))
    d.pipe('bflow', 'boiler', 't', 'jbf', 'b', 'flow', ['gas'], T('Hot water from the boiler.', 'Heißes Wasser vom Kessel.'),
           markers=[mk(d, 'check', 0.4)])
    d.pipe('bret', 'jbr', 'b', 'boiler', 'l', 'return', ['gas'], markers=[mk(d, 'filter', 0.5)])
    std_dhw(d)
    d.step(T('On most days the heat pump heats alone. It feeds the separator.', 'An den meisten Tagen heizt die Wärmepumpe allein. Sie speist die Weiche.'),
           ['outdoor', 'pc0', 'separator'], 'heat')
    d.step(T('PC1 takes water from the separator to the radiators.', 'PC1 holt Wasser von der Weiche zu den Heizkörpern.'), ['separator', 'pc1', em], 'heat')
    d.step(T('On very cold days the boiler starts and feeds the separator too. Check valves stop water from flowing back through the idle source.',
             'An sehr kalten Tagen startet der Kessel und speist ebenfalls die Weiche. Rückschlagventile verhindern, dass Wasser rückwärts durch den stillstehenden Erzeuger fließt.'),
           ['boiler', 'jbf', 'jbr', 'separator'], 'gas')
    d.step(T('The heat pump heats the hot water through VW1.', 'Die Wärmepumpe bereitet das Warmwasser über VW1.'), ['vw1', 'tank'], 'dhw')
    d.step(T('In defrost the heat pump takes heat back from the water. The separator stores almost none, so the heat comes from the radiator water. Some planners use a small buffer instead.',
             'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Wasser zurück. Die Weiche speichert fast nichts, die Wärme kommt also aus dem Heizkörperwasser. Manche Planer nehmen deshalb einen kleinen Puffer.'),
           ['outdoor', 'pc0', 'separator', 'pc1'], 'defrost')
    return d


@entry('hybrid--boiler-series--rad--tank-3way', T('Boiler in series after the heat pump', 'Kessel in Reihe nach der Wärmepumpe'),
       T('Hybrid: gas boiler in series after the heat pump', 'Hybrid: Gaskessel in Reihe nach der Wärmepumpe'),
       T('The heat pump preheats the water, the boiler adds the rest. Simple piping with one pump, but the boiler gets a warm return and condenses less.',
         'Die Wärmepumpe heizt vor, der Kessel heizt nach. Einfache Verrohrung mit einer Pumpe, aber der Kessel bekommt einen warmen Rücklauf und kondensiert weniger.'),
       'hybrid', 'boiler-series', ['rad'], 'tank-3way', ['hybrid', 'bivalent', 'gas boiler', 'series'])
def b_hybrid_series(e):
    d = new(e)
    modes(d, HP_MODES, HYB)
    part(d, 'air_hp', 'outdoor', 'heat_pump', 0, 122)
    d.node('indoor', 'frame', 210, 90, label=T('Indoor', 'Innen'), w=310, h=100)
    part(d, 'pc0', 'pc0', 'pump', 230, 124)
    part(d, 'gas_boiler', 'boiler', 'box', 320, 116, w=90, h=48, label=T('Gas boiler', 'Gaskessel'), detail=T('In series', 'In Reihe'),
         expl=T('The boiler sits in the flow after the heat pump. When the heat pump cannot reach the needed temperature, the boiler heats the rest. Otherwise water just passes through, which costs some pump pressure.',
                'Der Kessel sitzt im Vorlauf nach der Wärmepumpe. Erreicht die Wärmepumpe die nötige Temperatur nicht, heizt der Kessel nach. Sonst fließt das Wasser nur hindurch, was etwas Pumpendruck kostet.'))
    part(d, 'vw1', 'vw1', 'valve_3way', 430, 124)
    d.pipe('prim', 'outdoor', 'out', 'pc0', 'in', 'flow', HYB, markers=[mk(d, 'flex', 0.25), mk(d, 'safety_heat', 0.75)])
    d.pipe('prim2', 'pc0', 'out', 'boiler', 'l', 'flow', HYB)
    d.pipe('prim3', 'boiler', 'r', 'vw1', 'ab', 'flow', HYB)
    em = emitter(d, 'rad', 620, 112)
    hm = ('heat', 'gas', 'defrost')
    d.pipe('hflow', 'vw1', 'a', em, 'in', 'flow', hm, markers=[mk(d, 'trv', 0.6)])
    back = ret_backbone(d, modes_all=HYB)
    d.pipe('hret', em, 'out', *back, 'return', hm,
           T('Enough radiators must stay open for the minimum flow, or the system needs an overflow valve.',
             'Genug Heizkörper müssen für den Mindestvolumenstrom offen bleiben, sonst braucht die Anlage ein Überströmventil.'))
    std_dhw(d)
    d.step(T('The heat pump heats the water. PC0 moves all water in one loop.', 'Die Wärmepumpe erwärmt das Wasser. PC0 bewegt das ganze Wasser in einem Kreis.'),
           ['outdoor', 'pc0'], 'heat')
    d.step(T('The radiators give the heat to the rooms.', 'Die Heizkörper geben die Wärme an die Räume ab.'), [em], 'heat')
    d.step(T('On cold days the heat pump preheats and the boiler adds the last degrees.',
             'An kalten Tagen heizt die Wärmepumpe vor und der Kessel heizt die letzten Grad nach.'), ['pc0', 'boiler'], 'gas')
    d.step(T('For hot water VW1 switches to the tank.', 'Für Warmwasser schaltet VW1 auf den Speicher um.'), ['vw1', 'tank'], 'dhw')
    return d
