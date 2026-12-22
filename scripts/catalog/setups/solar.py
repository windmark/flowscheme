"""Setups with solar thermal, and a wood stove with a gas boiler on one buffer."""
from base import box, emitter, entry, gas_boiler, new
from common import ret_backbone
from lib import T
from parts import mk, part

SOLAR = (T('Solar', 'Solar'), T('The sun warms the collectors. The solar pump carries this heat down into the tank.',
                                 'Die Sonne erwärmt die Kollektoren. Die Solarpumpe bringt diese Wärme hinunter in den Speicher.'))


def mode(d, id, name_en, name_de, en, de):
    d.mode(id, T(name_en, name_de), T(en, de))


def tmark(d, en, de, x_en, x_de, t=0.5):
    return d.marker(T(en, de), T(x_en, x_de), t)


def pump(d, id, x, y, label_en, label_de, en, de):
    return d.node(id, 'pump', x, y, label=T(label_en, label_de), expl=T(en, de))


def gas_front(d, tank_en, tank_de, active=('heat', 'dhw')):
    """Gas boiler, boiler pump and diverter valve along y = 140."""
    gas_boiler(d)
    pump(d, 'pb', 230, 124, 'Boiler pump', 'Kesselpumpe', 'The boiler pump keeps the heating water moving. In wall-hung boilers it is built in, usually on the return side.',
         'Die Kesselpumpe hält das Heizwasser in Bewegung. In Wandkesseln ist sie eingebaut, meist im Rücklauf.')
    part(d, 'vw1', 'vw1', 'valve_3way', 320, 124,
         expl=T(f'The 3-way valve sends the heating water either to the radiators or to {tank_en}.',
                f'Das 3-Wege-Ventil schickt das Heizwasser entweder zu den Heizkörpern oder {tank_de}.'))
    d.pipe('prim', 'boiler', 'r', 'pb', 'in', 'flow', active, T('Warm water from the boiler.', 'Warmes Wasser vom Kessel.'),
           markers=[mk(d, 'safety_heat')])
    d.pipe('prim2', 'pb', 'out', 'vw1', 'ab', 'flow', active)


def solar_loop(d, tank, hot_port, hot_pts, cold_port, cold_pts, cx, cy, px, py, vx, vy):
    """Collectors, solar flow into the tank coil, and the return through the solar pump with its vessel."""
    d.node('collector', 'solar_collector', cx, cy, label=T('Solar collectors', 'Solarkollektoren'), detail=T('On the roof', 'Auf dem Dach'),
           expl=T('The collectors catch the sun and warm the solar fluid. A sensor here tells the controller when to start.',
                  'Die Kollektoren fangen die Sonne ein und erwärmen die Solarflüssigkeit. Ein Fühler meldet der Regelung, wann sie startet.'))
    pump(d, 'ps', px, py, 'Solar pump', 'Solarpumpe',
         'The solar pump runs only when the collectors are warmer than the bottom of the tank.',
         'Die Solarpumpe läuft nur, wenn die Kollektoren wärmer sind als der Speicher unten.')
    d.node('jsol', 'junction', vx - 6, py + 10)
    d.node('svessel', 'expansion_vessel', vx - 60, vy, label=T('Solar expansion vessel', 'Solar-Ausdehnungsgefäß'),
           expl=T('It takes up fluid that expands or boils out of the collectors in strong sun. A catch container collects blown-off fluid.',
                  'Es nimmt Flüssigkeit auf, die sich bei starker Sonne ausdehnt oder verdampft. Ein Auffangbehälter sammelt abgeblasene Flüssigkeit.'))
    d.pipe('sflow', 'collector', 'out', tank, hot_port, 'other', ['solar'],
           T('Warm solar fluid flows down to the coil. It is a frost-proof mix and never mixes with the water in the tank.',
             'Warme Solarflüssigkeit fließt hinunter zur Wendel. Sie ist frostsicher und mischt sich nie mit dem Wasser im Speicher.'), points=hot_pts)
    d.pipe('sret1', tank, cold_port, 'ps', 'in', 'other', ['solar'],
           T('Cooled solar fluid leaves the coil and flows to the pump.', 'Abgekühlte Solarflüssigkeit verlässt die Wendel und fließt zur Pumpe.'), points=cold_pts)
    d.pipe('sret2', 'ps', 'out', 'jsol', 'l', 'other', ['solar'],
           markers=[tmark(d, 'Flow limiter and check valve', 'Durchflussbegrenzer und Schwerkraftbremse',
                          'The limiter sets the flow. The check valve stops the warm tank from heating the cold roof at night.',
                          'Der Begrenzer stellt den Durchfluss ein. Die Schwerkraftbremse verhindert, dass der warme Speicher nachts das Dach heizt.')])
    d.pipe('sret3', 'jsol', 't', 'collector', 'in', 'other', ['solar'], points=[(vx, cy + 42)],
           markers=[tmark(d, 'Solar safety valve', 'Solar-Sicherheitsventil',
                          'It opens if the solar pressure gets too high. It sits between check valve and collectors. Nothing may shut it off from the collectors.',
                          'Es öffnet, wenn der Druck im Solarkreis zu hoch wird. Es sitzt zwischen Schwerkraftbremse und Kollektoren. Dazwischen darf keine Absperrung sein.', 0.6)])
    d.pipe('sexp', 'svessel', 'p', 'jsol', 'b', 'other', [])


def tap_side(d, tmv_x, tmv_y, taps_x, main_x, main_y):
    d.node('tmv', 'mixing_valve', tmv_x, tmv_y, label=T('Scald guard', 'Verbrühschutz'),
           expl=T('Solar heat can make tap water very hot. This valve mixes in cold water to prevent scalding.',
                  'Solarwärme kann das Trinkwasser sehr heiß machen. Dieses Ventil mischt Kaltwasser bei und verhindert Verbrühungen.'))
    part(d, 'taps', 'taps', 'tap', taps_x, tmv_y - 4)
    part(d, 'main', 'main', 'box', main_x, main_y, w=120, h=48)
    every = [m['id'] for m in d.modes]
    d.pipe('hotmix', 'tmv', 'mix', 'taps', 'in', 'dhw', every, T('Hot tap water at a safe temperature.', 'Warmes Trinkwasser mit sicherer Temperatur.'))
    return every


@entry('gas-boiler--direct--rad--tank-solar', T('Solar hot water, two-coil tank', 'Solar-Warmwasser, zwei Wendeln'),
       T('Gas boiler with solar hot water', 'Gaskessel mit Solarthermie für Warmwasser'),
       T('The hot-water tank has two coils. Solar collectors heat the lower one. The gas boiler reheats the top only when needed.',
         'Der Warmwasserspeicher hat zwei Wendeln. Die Solaranlage heizt die untere. Der Gaskessel heizt oben nur bei Bedarf nach.'),
       'gas-boiler', 'direct', ['rad'], 'tank-solar', ['gas', 'solar', 'Solarthermie', 'bivalent tank', 'bivalenter Speicher', 'two coils', 'zwei Wendeln'])
def b_gas_solar(e):
    d = new(e)
    mode(d, 'heat', 'Heating', 'Heizen', 'The boiler heats the rooms. The sun plays no part here.', 'Der Kessel heizt die Räume. Die Sonne spielt hier keine Rolle.')
    mode(d, 'dhw', 'Boiler reheating', 'Nachheizen', 'The boiler reheats the top of the hot-water tank. Heating pauses for this time.',
         'Der Kessel heizt den Speicher oben nach. Die Heizung pausiert so lange.')
    d.mode('solar', *SOLAR)
    gas_front(d, 'the upper tank coil', 'in die obere Speicherwendel')
    em = emitter(d, 'rad', 460, 112)
    d.pipe('hflow', 'vw1', 'a', em, 'in', 'flow', ['heat'], markers=[mk(d, 'trv_gen', 0.6)])
    back = ret_backbone(d, gen=('boiler', 'b'), modes_all=('heat', 'dhw'), jret_x=64, jv_x=194)
    d.pipe('hret', em, 'out', *back, 'return', ['heat'])
    d.node('tank', 'dhw_tank_2coil', 360, 400, label=T('Hot-water tank', 'Warmwasserspeicher'), detail=T('Two coils', 'Zwei Wendeln'),
           expl=T('The sun heats the whole tank through the low coil. The boiler heats only the top through the high coil. Sensors sit at top and bottom.',
                  'Die Sonne heizt den ganzen Speicher über die untere Wendel. Der Kessel heizt nur oben über die obere Wendel. Fühler sitzen oben und unten.'))
    d.pipe('charge', 'vw1', 'b', 'tank', 'coil_in', 'flow', ['dhw'],
           T('Warm heating water to the upper coil.', 'Warmes Heizwasser zur oberen Wendel.'), points=[(355, 428)])
    d.pipe('chargeret', 'tank', 'coil_out', 'jret', 'b', 'return', ['dhw'],
           T('Cooled heating water from the upper coil goes back to the boiler.', 'Abgekühltes Heizwasser aus der oberen Wendel fließt zurück zum Kessel.'),
           points=[(340, 456), (340, 400), (70, 400)])
    every = tap_side(d, 540, 398, 670, 670, 502)
    solar_loop(d, 'tank', 'solar_in', [(300, 438), (300, 491)], 'solar_out',
               [(345, 519), (345, 555), (155, 555), (155, 520)], 0, 420, 170, 504, 280, 585)
    d.pipe('hot', 'tank', 'hot', 'tmv', 'hot', 'dhw', every, T('Hot tap water leaves the top of the tank.', 'Warmes Trinkwasser verlässt den Speicher oben.'))
    d.node('jc', 'junction', 569, 520)
    d.pipe('cold', 'main', 'l', 'jc', 'r', 'cold', every, T('Cold water from the mains.', 'Kaltwasser aus dem Netz.'), markers=[mk(d, 'safety_dhw')])
    d.pipe('cold2', 'jc', 'l', 'tank', 'cold', 'cold', every, T('Cold water enters the tank at the bottom.', 'Kaltwasser fließt unten in den Speicher.'))
    d.pipe('coldmix', 'jc', 't', 'tmv', 'cold', 'cold', every)
    d.step(T('The sun warms the collectors. The solar pump moves the fluid through the lower coil.',
             'Die Sonne erwärmt die Kollektoren. Die Solarpumpe bewegt die Flüssigkeit durch die untere Wendel.'), ['collector', 'sflow', 'tank', 'ps'], 'solar')
    d.step(T('Cold water enters the tank at the bottom. Hot water leaves at the top through the scald guard.',
             'Kaltwasser fließt unten in den Speicher. Warmwasser verlässt ihn oben über den Verbrühschutz.'), ['main', 'tank', 'tmv', 'taps'], 'solar')
    d.step(T('If the top gets too cool, the 3-way valve sends heating water into the upper coil. Only the top is reheated.',
             'Wird es oben zu kühl, schickt das 3-Wege-Ventil Heizwasser in die obere Wendel. Nur der obere Teil wird nachgeheizt.'), ['boiler', 'pb', 'vw1', 'charge', 'tank', 'chargeret'], 'dhw')
    d.step(T('Heating the rooms runs on the gas boiler alone.', 'Die Räume heizt allein der Gaskessel.'), ['boiler', 'pb', 'vw1', em, 'jv'], 'heat')
    return d


@entry('gas-boiler--combi-tank--rad--combi-tank-solar', T('Solar heating support, combi tank', 'Solare Heizungsunterstützung, Kombispeicher'),
       T('Gas boiler with solar heating support and combi tank', 'Gaskessel mit solarer Heizungsunterstützung und Kombispeicher'),
       T('A large combi tank takes solar heat. A valve sends the heating return through the tank when the tank is warmer. A mixing valve protects the radiators from too hot water.',
         'Ein großer Kombispeicher nimmt Solarwärme auf. Ein Ventil leitet den Rücklauf durch den Speicher, wenn er wärmer ist. Ein Mischer schützt die Heizkörper vor zu heißem Wasser.'),
       'gas-boiler', 'combi-tank', ['rad'], 'combi-tank-solar', ['gas', 'solar', 'Solarthermie', 'Kombispeicher', 'return lift', 'Rücklaufanhebung', 'heating support', 'Heizungsunterstützung'])
def b_gas_combisolar(e):
    d = new(e)
    mode(d, 'heat', 'Heating', 'Heizen', 'The boiler heats the rooms. The tank is not warmer than the return, so the return goes straight back.',
         'Der Kessel heizt die Räume. Der Speicher ist nicht wärmer als der Rücklauf, also fließt dieser direkt zurück.')
    mode(d, 'heat-solar', 'Heating with solar help', 'Heizen mit Solarhilfe',
         'The tank is warmer than the return. The return flows through the tank first, and the boiler adds only the missing heat.',
         'Der Speicher ist wärmer als der Rücklauf. Der Rücklauf fließt zuerst durch den Speicher, und der Kessel ergänzt nur die fehlende Wärme.')
    mode(d, 'dhw', 'Boiler reheating', 'Nachheizen', 'The tank pump brings boiler heat to the top of the tank for tap water. Heating usually pauses for this time.',
         'Die Speicherladepumpe bringt Kesselwärme oben in den Speicher, für das Trinkwasser. Die Heizung pausiert meist so lange.')
    d.mode('solar', *SOLAR)
    on = ['heat', 'heat-solar']
    gas_boiler(d)
    d.node('js', 'junction', 334, 134)
    d.pipe('prim', 'boiler', 'r', 'js', 'l', 'flow', [*on, 'dhw'], T('Hot heating water from the boiler. A pump behind the branch moves it.', 'Heißes Heizwasser vom Kessel. Eine Pumpe hinter dem Abzweig bewegt es.'),
           markers=[mk(d, 'safety_heat')])
    part(d, 'mixer', 'mixer', 'mixing_valve', 440, 124,
         expl=T('On sunny days the water from the tank can be much hotter than the radiators need. The mixing valve blends in return water.',
                'An sonnigen Tagen kann das Wasser aus dem Speicher viel heißer sein, als die Heizkörper brauchen. Der Mischer mischt Rücklaufwasser bei.'))
    part(d, 'pc1', 'pc1', 'pump', 560, 124,
         expl=T('The heating pump moves the mixed water to the radiators. It also moves the water through the boiler, which has no pump of its own.',
                'Die Heizkreispumpe fördert das gemischte Wasser zu den Heizkörpern. Sie bewegt auch das Wasser durch den Kessel, der keine eigene Pumpe hat.'))
    em = emitter(d, 'rad', 760, 112)
    d.pipe('sec1', 'js', 'r', 'mixer', 'hot', 'flow', on)
    d.pipe('sec2', 'mixer', 'mix', 'pc1', 'in', 'flow', on)
    d.pipe('hflow', 'pc1', 'out', em, 'in', 'flow', on, markers=[mk(d, 'check', 0.3), mk(d, 'trv_gen', 0.7)])
    back = ret_backbone(d, gen=('boiler', 'b'), modes_all=('heat', 'heat-solar', 'dhw'), jret_x=64, jv_x=194, ret2_dhw=True)
    d.node('jchr', 'junction', 304, 294)
    d.node('jlift', 'junction', 414, 294)
    d.node('lift', 'valve_3way', 640, 284, label=T('Return valve', 'Rücklaufventil'),
           expl=T('This 3-way valve lifts the return temperature. A controller compares tank and return. If the tank is warmer, the return flows through the tank first.',
                  'Dieses 3-Wege-Ventil hebt die Rücklauftemperatur an. Eine Regelung vergleicht Speicher und Rücklauf. Ist der Speicher wärmer, fließt der Rücklauf zuerst durch den Speicher.'))
    d.node('combi', 'combi_tank', 470, 360, label=T('Combi tank', 'Kombispeicher'), detail=T('Heating water', 'Heizwasser'),
           expl=T('One large tank of heating water, often 600 to 1000 litres. Tap water warms in a coil inside. Sensors sit top, middle and bottom.',
                  'Ein großer Speicher mit Heizwasser, oft 600 bis 1000 Liter. Trinkwasser erwärmt sich in einer Wendel darin. Fühler sitzen oben, mittig und unten.'))
    d.node('jby', 'junction', 734, 294)
    d.pipe('bypass', 'jby', 't', 'mixer', 'cold', 'return', on, T('Return water for the mixing valve.', 'Rücklaufwasser für den Mischer.'), points=[(740, 220), (475, 220)])
    d.pipe('hret2', 'jby', 'l', 'lift', 'a', 'return', on)
    d.pipe('hret', em, 'out', 'jby', 'r', 'return', on, T('Cooled water comes back from the radiators.', 'Abgekühltes Wasser kommt von den Heizkörpern zurück.'))
    d.pipe('direct', 'lift', 'ab', 'jlift', 'r', 'return', ['heat'],
           T('The direct way back. It is used when the tank is not warmer than the return.', 'Der direkte Rückweg. Er wird genutzt, wenn der Speicher nicht wärmer als der Rücklauf ist.'))
    d.pipe('liftin', 'lift', 'b', 'combi', 'r3', 'return', ['heat-solar'],
           T('The detour into the lower middle of the tank, only when the tank is warmer.', 'Der Umweg durch den mittleren Teil des Speichers, nur wenn der Speicher wärmer ist.'), points=[(675, 471.6)])
    d.pipe('liftout', 'combi', 'r2', 'jlift', 'b', 'return', ['heat-solar'],
           T('Water warmed by the sun leaves the tank and goes on to the boiler.', 'Von der Sonne erwärmtes Wasser verlässt den Speicher und fließt weiter zum Kessel.'),
           points=[(640, 428.4), (640, 350), (420, 350)])
    d.pipe('join', 'jlift', 'l', 'jchr', 'r', 'return', ['heat', 'heat-solar'])
    d.pipe('join2', 'jchr', 'l', *back, 'return', ['heat', 'heat-solar', 'dhw'])
    d.node('pcl', 'pump', 365, 365.6, label=T('Tank pump', 'Ladepumpe'),
           expl=T('The tank pump runs only when the top of the tank gets too cool. It brings hot boiler water there.',
                  'Die Speicherladepumpe läuft nur, wenn der Speicher oben zu kühl wird. Sie bringt heißes Kesselwasser dorthin.'))
    d.pipe('lflow', 'js', 'b', 'pcl', 'in', 'flow', ['dhw'], points=[(340, 381.6)])
    d.pipe('charge', 'pcl', 'out', 'combi', 'l1', 'flow', ['dhw'],
           T('The boiler loads only the top of the tank.', 'Der Kessel lädt nur den oberen Teil des Speichers.'), markers=[mk(d, 'check')])
    d.pipe('chargeret', 'combi', 'l2', 'jchr', 'b', 'return', ['dhw'],
           T('The water leaves above the middle. The lower part stays free for the sun.', 'Das Wasser verlässt den Speicher oberhalb der Mitte. Unten bleibt Platz für die Sonne.'),
           points=[(310, 428.4)])
    every = tap_side(d, 720, 366, 840, 830, 566)
    solar_loop(d, 'combi', 'l3', [(420, 438), (420, 471.6)], 'l4',
               [(450, 518.4), (450, 560), (155, 560), (155, 520)], 0, 420, 170, 504, 290, 590)
    d.pipe('hot', 'combi', 'r1', 'tmv', 'hot', 'dhw', every, T('Tap water leaves the coil hot at the top.', 'Das Trinkwasser verlässt die Wendel oben warm.'))
    d.node('jc', 'junction', 749, 584)
    d.pipe('cold', 'main', 'l', 'jc', 'r', 'cold', every, T('Cold water from the mains.', 'Kaltwasser aus dem Netz.'), markers=[mk(d, 'safety_dhw')])
    d.pipe('cold2', 'jc', 'l', 'combi', 'b2', 'cold', every, T('Cold water enters the tap water coil at the bottom.', 'Kaltwasser fließt unten in die Trinkwasserwendel.'),
           points=[(568, 590)])
    d.pipe('coldmix', 'jc', 't', 'tmv', 'cold', 'cold', every)
    d.step(T('The sun warms the lower part of the combi tank through the solar coil.', 'Die Sonne erwärmt über die Solarwendel den unteren Teil des Kombispeichers.'),
           ['collector', 'sflow', 'combi', 'ps'], 'solar')
    d.step(T('The water from the radiators reaches the return valve. If the tank is warmer, the water flows through the tank first.',
             'Der Rücklauf erreicht das Rücklaufventil. Ist der Speicher wärmer, fließt er zuerst hindurch.'), [em, 'lift', 'liftin', 'combi', 'liftout'], 'heat-solar')
    d.step(T('The boiler then adds only the missing heat.', 'Der Kessel ergänzt dann nur die fehlende Wärme.'), ['jlift', 'jv', 'boiler', 'js'], 'heat-solar')
    d.step(T('The mixing valve blends in cool return water, so the radiators never get too hot. The heating pump moves the water on.',
             'Der Mischer mischt kühles Rücklaufwasser bei, so werden die Heizkörper nie zu heiß. Die Heizkreispumpe fördert das Wasser weiter.'), ['js', 'mixer', 'jby', 'pc1', em], 'heat-solar')
    d.step(T('If the tank top gets too cool, the tank pump runs and the boiler reheats it.', 'Wird der Speicher oben zu kühl, läuft die Speicherladepumpe und der Kessel heizt nach.'), ['boiler', 'js', 'pcl', 'charge', 'combi', 'chargeret'], 'dhw')
    d.step(T('Tap water warms while it flows up through the coil. Tank water and tap water never mix.',
             'Trinkwasser erwärmt sich beim Aufsteigen in der Wendel. Speicherwasser und Trinkwasser mischen sich nie.'), ['main', 'combi', 'tmv', 'taps'], 'dhw')
    return d


@entry('biomass--combi-tank--rad--combi-tank-solar', T('Pellets and solar, combi tank', 'Pellets und Solar, Kombispeicher'),
       T('Pellet boiler with solar thermal and combi tank', 'Pelletkessel mit Solarthermie und Kombispeicher'),
       T('Pellet boiler and solar collectors charge one combi tank. It supplies the radiators and the hot water.',
         'Pelletkessel und Solaranlage laden einen Kombispeicher. Er versorgt Heizkörper und Warmwasser.'),
       'biomass', 'combi-tank', ['rad'], 'combi-tank-solar', ['pellet', 'wood', 'Holz', 'solar', 'Solarthermie', 'Kombispeicher', 'Rücklaufanhebung', 'return temperature raise'])
def b_pellet_solar(e):
    d = new(e)
    mode(d, 'boiler-on', 'Boiler charging', 'Kessel lädt', 'The pellet boiler charges the upper part of the tank.', 'Der Pelletkessel lädt den oberen Teil des Speichers.')
    d.mode('solar', *SOLAR)
    mode(d, 'heat', 'Heating', 'Heizen', 'The radiators take their heat from the tank.', 'Die Heizkörper holen ihre Wärme aus dem Speicher.')
    mode(d, 'dhw', 'Hot water', 'Warmwasser', 'A tap is open. Tap water warms while it flows through the coil in the tank.',
         'Ein Hahn ist offen. Trinkwasser erwärmt sich beim Durchfluss durch die Wendel im Speicher.')
    gas_boiler(d, label=T('Pellet boiler', 'Pelletkessel'), detail=T('With pellet store', 'Mit Pelletlager'),
               expl=T('The boiler burns wood pellets fed from a store. It runs best in long burns, so it charges a tank.',
                      'Der Kessel verbrennt Holzpellets aus einem Lager. Er läuft am besten in langen Brennzeiten und lädt deshalb einen Speicher.'))
    pump(d, 'pk', 155, 124, 'Boiler pump', 'Kesselpumpe', 'Moves water through the boiler loop and into the tank.',
         'Fördert Wasser durch den Kesselkreis und in den Speicher.')
    d.node('jf', 'junction', 249, 134)
    d.node('jrr', 'junction', 249, 224)
    d.node('jv', 'junction', 134, 224)
    part(d, 'vessel', 'vessel', 'expansion_vessel', 80, 255)
    d.node('combi', 'combi_tank', 340, 118.4, label=T('Combi tank', 'Kombispeicher'), detail=T('Heating water', 'Heizwasser'),
           expl=T('The boiler heats the top, the sun heats the bottom. A coil inside warms tap water. For pellet boilers, German law often asks for at least 20 litres per kW.',
                  'Der Kessel heizt oben, die Sonne unten. Eine Wendel darin erwärmt das Trinkwasser. Für Pelletkessel verlangt das Gesetz oft mindestens 20 Liter pro kW.'))
    d.pipe('bflow', 'boiler', 'r', 'pk', 'in', 'flow', ['boiler-on'], markers=[mk(d, 'safety_heat', 0.5)])
    d.pipe('bflow2', 'pk', 'out', 'jf', 'l', 'flow', ['boiler-on'])
    d.pipe('bflow3', 'jf', 'r', 'combi', 'l1', 'flow', ['boiler-on'], T('Warm water from the boiler enters the top of the tank.', 'Warmes Wasser vom Kessel fließt oben in den Speicher.'))
    d.pipe('bret', 'combi', 'l3', 'jrr', 'r', 'return', ['boiler-on'],
           T('Water leaves below the middle and goes back to the boiler.', 'Das Wasser verlässt den Speicher unter der Mitte und fließt zum Kessel.'))
    d.pipe('bret1', 'jrr', 'l', 'jv', 'r', 'return', ['boiler-on'],
           markers=[tmark(d, 'Return temperature raise', 'Rücklaufanhebung',
                          'A thermostatic 3-way valve where the bypass joins. It keeps the boiler return above about 55 °C against condensation.',
                          'Ein thermostatisches 3-Wege-Ventil an der Einmündung des Bypasses. Es hält den Rücklauf über etwa 55 °C gegen Kondensat.', 0.15)])
    d.pipe('bret2', 'jv', 'l', 'boiler', 'b', 'return', ['boiler-on'], markers=[mk(d, 'filter', 0.5)])
    d.pipe('raise', 'jf', 'b', 'jrr', 't', 'flow', ['boiler-on'],
           T('While the tank return is cold, warm flow water mixes into the boiler return here.',
             'Solange der Rücklauf vom Speicher kalt ist, mischt sich hier warmes Vorlaufwasser bei.'))
    d.pipe('exp', 'vessel', 'p', 'jv', 'b', 'other', [])
    part(d, 'mixer', 'mixer', 'mixing_valve', 560, 171,
         expl=T('The tank can be much warmer than radiators need. The mixing valve blends in return water.',
                'Der Speicher kann viel wärmer sein als für Heizkörper nötig. Der Mischer mischt Rücklaufwasser bei.'))
    part(d, 'pc1', 'pc1', 'pump', 660, 171,
         expl=T('The heating pump moves mixed water from the tank to the radiators.', 'Die Heizkreispumpe fördert gemischtes Wasser aus dem Speicher zu den Heizkörpern.'))
    em = emitter(d, 'rad', 770, 159)
    d.node('jby', 'junction', 589, 254)
    d.pipe('sec2', 'combi', 'r2', 'mixer', 'hot', 'flow', ['heat'], T('Warm water from the upper part of the tank.', 'Warmes Wasser aus dem oberen Teil des Speichers.'))
    d.pipe('sec3', 'mixer', 'mix', 'pc1', 'in', 'flow', ['heat'])
    d.pipe('sec4', 'pc1', 'out', em, 'in', 'flow', ['heat'], markers=[mk(d, 'trv_gen', 0.5)])
    d.pipe('secret', em, 'out', 'jby', 'r', 'return', ['heat'], points=[(840, 260)])
    d.pipe('secret2', 'jby', 'l', 'combi', 'r3', 'return', ['heat'],
           T('Cooled water goes back into the lower middle of the tank.', 'Abgekühltes Wasser fließt im unteren mittleren Bereich zurück in den Speicher.'), points=[(500, 260), (500, 230)])
    d.pipe('bypass', 'jby', 't', 'mixer', 'cold', 'return', ['heat'], T('Return water for the mixing valve.', 'Rücklaufwasser für den Mischer.'))
    every = tap_side(d, 560, 40, 690, 690, 340)
    solar_loop(d, 'combi', 'l4', [(300, 348), (300, 276.8)], 'b1',
               [(382, 455), (155, 455), (155, 420)], 0, 330, 170, 404, 285, 485)
    d.pipe('hot', 'combi', 'r1', 'tmv', 'hot', 'dhw', every, T('Tap water leaves the coil hot at the top.', 'Das Trinkwasser verlässt die Wendel oben warm.'),
           points=[(500, 140), (500, 56)])
    d.node('jc', 'junction', 534, 358)
    d.pipe('cold', 'main', 'l', 'jc', 'r', 'cold', every, T('Cold water from the mains.', 'Kaltwasser aus dem Netz.'), markers=[mk(d, 'safety_dhw')])
    d.pipe('cold2', 'jc', 'l', 'combi', 'b2', 'cold', every, T('Cold water enters the tap water coil at the bottom.', 'Kaltwasser fließt unten in die Trinkwasserwendel.'),
           points=[(438, 364)])
    d.pipe('coldmix', 'jc', 't', 'tmv', 'cold', 'cold', every, points=[(540, 100), (595, 100)])
    d.step(T('The sun charges the lower part of the tank.', 'Die Sonne lädt den unteren Teil des Speichers.'), ['collector', 'sflow', 'combi', 'ps'], 'solar')
    d.step(T('If the upper part gets too cool, the pellet boiler starts and charges it.', 'Wird der obere Teil zu kühl, startet der Pelletkessel und lädt ihn.'),
           ['boiler', 'pk', 'jf', 'bflow3', 'combi', 'bret'], 'boiler-on')
    d.step(T('While the return is cold, the bypass warms it. This protects the boiler.', 'Ist der Rücklauf kalt, wärmt ihn der Bypass an. Das schützt den Kessel.'),
           ['jf', 'raise', 'jrr', 'boiler'], 'boiler-on')
    d.step(T('The heating pump takes water from the tank to the radiators. The mixing valve sets the temperature.', 'Die Heizkreispumpe fördert Wasser aus dem Speicher zu den Heizkörpern. Der Mischer regelt die Temperatur.'),
           ['combi', 'mixer', 'pc1', em, 'jby'], 'heat')
    d.step(T('Tap water warms while it flows through the coil.', 'Trinkwasser erwärmt sich beim Durchfluss durch die Wendel.'), ['main', 'combi', 'tmv', 'taps'], 'dhw')
    return d


@entry('stove-gas--buffer-parallel--rad--fresh-water-station', T('Water-jacket stove and gas boiler', 'Wasserführender Ofen und Gaskessel'),
       T('Water-jacket stove and gas boiler on one buffer', 'Wasserführender Kaminofen und Gaskessel an einem Puffer'),
       T('Stove and gas boiler both heat one buffer tank. The radiators and hot water take their heat from it.',
         'Ofen und Gaskessel heizen beide einen Pufferspeicher. Heizkörper und Warmwasser holen die Wärme daraus.'),
       'stove-gas', 'buffer-parallel', ['rad'], 'fresh-water-station',
       ['stove', 'Kaminofen', 'wasserführend', 'water jacket', 'gas', 'Frischwasserstation', 'fresh water station', 'Puffer', 'wood', 'Holz'])
def b_stove_gas(e):
    d = new(e)
    mode(d, 'stove-on', 'Stove fire', 'Ofen brennt', 'The fire warms the stove water. The stove pump charges the buffer from the top.',
         'Das Feuer erwärmt das Ofenwasser. Die Ofenpumpe lädt den Puffer von oben.')
    mode(d, 'boiler-on', 'Boiler reheating', 'Kessel heizt nach', 'The fire is out and the top is too cool. The gas boiler reheats only the upper part.',
         'Das Feuer ist aus und oben ist es zu kühl. Der Gaskessel heizt nur den oberen Teil nach.')
    mode(d, 'heat', 'Heating', 'Heizen', 'The radiators take their heat from the buffer.', 'Die Heizkörper holen ihre Wärme aus dem Puffer.')
    mode(d, 'dhw', 'Hot water', 'Warmwasser', 'A tap is open. The fresh-water station warms tap water with heat from the buffer.',
         'Ein Hahn ist offen. Die Frischwasserstation erwärmt Trinkwasser mit Wärme aus dem Puffer.')
    box(d, 'stove', 0, 110, 140, 60, T('Water-jacket stove', 'Wasserführender Ofen'), T('Wood', 'Holz'),
        T('A stove in the living room with water around the fire. It heats the room and the water. It needs its own flue.',
          'Ein Ofen im Wohnraum mit Wasser rund um das Feuer. Er heizt Raum und Wasser. Er braucht einen eigenen Schornsteinzug.'))
    gas_boiler(d, y=340, expl=T('The gas boiler steps in when the stove is off. It has its own pump and flue.',
                                'Der Gaskessel springt ein, wenn der Ofen aus ist. Er hat eine eigene Pumpe und Abgasführung.'))
    pump(d, 'pst', 205, 124, 'Stove pump', 'Ofenpumpe', 'It starts once the stove water is warm enough. A power cut stops it, so the safety parts matter.',
         'Sie startet, sobald das Ofenwasser warm genug ist. Bei Stromausfall steht sie, deshalb sind die Sicherheitsteile wichtig.')
    d.node('jf', 'junction', 294, 134)
    d.node('jrr', 'junction', 294, 270.8)
    d.node('jv', 'junction', 204, 270.8)
    part(d, 'vessel', 'vessel', 'expansion_vessel', 150, 295)
    d.node('buffer', 'combi_tank', 400, 118.4, label=T('Buffer', 'Pufferspeicher'), detail=T('Heating water', 'Heizwasser'),
           expl=T('It stores the heat of a whole fire. The top stays warmest, the bottom coolest. Sensors tell the boiler when to help.',
                  'Er speichert die Wärme eines ganzen Feuers. Oben bleibt es am wärmsten, unten am kühlsten. Fühler sagen dem Kessel, wann er helfen soll.'))
    d.pipe('stflow', 'stove', 'r', 'pst', 'in', 'flow', ['stove-on'],
           markers=[mk(d, 'safety_heat', 0.25),
                    tmark(d, 'Thermal discharge safety', 'Thermische Ablaufsicherung',
                          'If the stove overheats, cold mains water cools it and runs to the drain. The cold water supply for this must never be shut off.',
                          'Überhitzt der Ofen, kühlt ihn kaltes Leitungswasser, das dann in den Abfluss läuft. Der Kaltwasserzulauf dafür darf nie abgesperrt sein.', 0.75)])
    d.pipe('stflow2', 'pst', 'out', 'jf', 'l', 'flow', ['stove-on'])
    d.node('jtop', 'junction', 344, 134)
    d.pipe('stflow3', 'jf', 'r', 'jtop', 'l', 'flow', ['stove-on'], markers=[mk(d, 'check')])
    d.pipe('top', 'jtop', 'r', 'buffer', 'l1', 'flow', ['stove-on', 'boiler-on'],
           T('Warm water from the stove or the boiler enters the top of the buffer.', 'Warmes Wasser vom Ofen oder vom Kessel fließt oben in den Puffer.'))
    d.pipe('stret', 'buffer', 'l4', 'jrr', 'r', 'return', ['stove-on'], T('Cool water leaves the bottom of the buffer.', 'Kühles Wasser verlässt den Puffer unten.'))
    d.pipe('stret1', 'jrr', 'l', 'jv', 'r', 'return', ['stove-on'],
           markers=[tmark(d, 'Return temperature raise', 'Rücklaufanhebung',
                          'A thermostatic 3-way valve where the bypass joins. It keeps the stove return warm against tar and condensation.',
                          'Ein thermostatisches 3-Wege-Ventil an der Einmündung des Bypasses. Es hält den Ofenrücklauf warm gegen Teer und Kondensat.', 0.15)])
    d.pipe('stret2', 'jv', 'l', 'stove', 'b', 'return', ['stove-on'])
    d.pipe('raise', 'jf', 'b', 'jrr', 't', 'flow', ['stove-on'], T('While the buffer return is cold, warm stove water mixes into it here.',
                                                                'Solange der Rücklauf kalt ist, mischt sich hier warmes Ofenwasser bei.'))
    d.pipe('exp', 'vessel', 'p', 'jv', 'b', 'other', [])
    d.pipe('bflow', 'boiler', 'r', 'jtop', 'b', 'flow', ['boiler-on'], T('Warm water from the boiler flows to the top of the buffer.', 'Warmes Wasser vom Kessel fließt oben in den Puffer.'),
           points=[(350, 370)], markers=[mk(d, 'safety_heat', 0.2), mk(d, 'check', 0.6)])
    d.node('jv2', 'junction', 194, 424)
    part(d, 'vessel', 'vessel2', 'expansion_vessel', 140, 460, expl=T('The boiler has its own expansion vessel. Wall-hung boilers often have it built in.',
                                                                    'Der Kessel hat ein eigenes Ausdehnungsgefäß. Bei Wandgeräten ist es oft eingebaut.'))
    d.pipe('exp2', 'vessel2', 'p', 'jv2', 'b', 'other', [])
    d.pipe('bret2', 'jv2', 'l', 'boiler', 'b', 'return', ['boiler-on'], points=[(70, 430)])
    d.pipe('bret', 'buffer', 'l3', 'jv2', 'r', 'return', ['boiler-on'],
           T('The water leaves at middle height. The lower part stays free for the stove.', 'Das Wasser verlässt den Puffer in mittlerer Höhe. Unten bleibt Platz für den Ofen.'),
           points=[(370, 230), (370, 430)])
    d.node('jh', 'junction', 574, 134)
    part(d, 'mixer', 'mixer', 'mixing_valve', 620, 124,
         expl=T('After a fire the buffer can be very warm. The mixing valve blends in return water for the radiators.',
                'Nach einem Feuer kann der Puffer sehr warm sein. Der Mischer mischt für die Heizkörper Rücklaufwasser bei.'))
    part(d, 'pc1', 'pc1', 'pump', 720, 124)
    em = emitter(d, 'rad', 830, 112)
    d.node('jby', 'junction', 649, 224)
    d.pipe('sec1', 'buffer', 'r1', 'jh', 'l', 'flow', ['heat', 'dhw'], T('Warm water from the top of the buffer.', 'Warmes Wasser oben aus dem Puffer.'))
    d.pipe('sec2', 'jh', 'r', 'mixer', 'hot', 'flow', ['heat'])
    d.pipe('sec3', 'mixer', 'mix', 'pc1', 'in', 'flow', ['heat'])
    d.pipe('sec4', 'pc1', 'out', em, 'in', 'flow', ['heat'], markers=[mk(d, 'trv_gen', 0.5)])
    d.pipe('secret', em, 'out', 'jby', 'r', 'return', ['heat'], points=[(900, 230)])
    d.pipe('secret2', 'jby', 'l', 'buffer', 'r3', 'return', ['heat'], T('Cooled water goes back into the lower part of the buffer.', 'Abgekühltes Wasser fließt in den unteren Teil des Puffers zurück.'))
    d.pipe('bypass', 'jby', 't', 'mixer', 'cold', 'return', ['heat'], T('Return water for the mixing valve.', 'Rücklaufwasser für den Mischer.'))
    pump(d, 'pfws', 620, 344, 'Station pump', 'Stationspumpe', 'It runs only while a tap is open. It brings warm buffer water to the plate exchanger.',
         'Sie läuft nur, solange ein Hahn offen ist. Sie bringt warmes Pufferwasser zum Plattenwärmetauscher.')
    d.node('fws', 'heat_exchanger', 730, 340, label=T('Fresh-water station', 'Frischwasserstation'),
           expl=T('A plate exchanger warms tap water only while it flows. No hot tap water is stored.',
                  'Ein Plattenwärmetauscher erwärmt Trinkwasser nur beim Zapfen. Es wird kein warmes Trinkwasser gespeichert.'))
    d.pipe('fflow', 'jh', 'b', 'pfws', 'in', 'flow', ['dhw'])
    d.pipe('fflow2', 'pfws', 'out', 'fws', 'a1', 'flow', ['dhw'])
    d.pipe('fret', 'fws', 'a2', 'buffer', 'r4', 'return', ['dhw'], T('Cooled water goes back to the bottom of the buffer.', 'Abgekühltes Wasser fließt unten in den Puffer zurück.'),
           points=[(560, 400), (560, 276.8)])
    part(d, 'taps', 'taps', 'tap', 910, 340)
    part(d, 'main', 'main', 'box', 910, 420, w=120, h=48)
    d.pipe('hot', 'fws', 'b1', 'taps', 'in', 'dhw', ['dhw'], T('Freshly heated tap water.', 'Frisch erwärmtes Trinkwasser.'))
    d.pipe('cold', 'main', 'l', 'fws', 'b2', 'cold', ['dhw'], T('Cold water from the mains into the station.', 'Kaltwasser aus dem Netz in die Station.'),
           points=[(880, 444), (880, 400)],
           markers=[tmark(d, 'Flow sensor', 'Durchflusssensor', 'It notices an open tap and starts the station pump.', 'Er erkennt einen offenen Hahn und startet die Stationspumpe.', 0.7)])
    d.step(T('The fire warms the stove water. The stove pump charges the buffer from the top.', 'Das Feuer erwärmt das Ofenwasser. Die Ofenpumpe lädt den Puffer von oben.'),
           ['stove', 'pst', 'jf', 'jtop', 'buffer'], 'stove-on')
    d.step(T('While the return is cold, the bypass warms it. This protects the stove.', 'Ist der Rücklauf kalt, wärmt ihn der Bypass an. Das schützt den Ofen.'),
           ['jf', 'raise', 'jrr', 'stove'], 'stove-on')
    d.step(T('With no fire, the gas boiler reheats only the upper part.', 'Ohne Feuer heizt der Gaskessel nur den oberen Teil nach.'), ['boiler', 'bflow', 'jtop', 'buffer', 'bret'], 'boiler-on')
    d.step(T('The heating pump takes water from the buffer to the radiators. The mixing valve sets the temperature.', 'Die Heizkreispumpe fördert Wasser aus dem Puffer zu den Heizkörpern. Der Mischer regelt die Temperatur.'),
           ['buffer', 'jh', 'mixer', 'pc1', em, 'jby'], 'heat')
    d.step(T('When a tap opens, the station warms tap water with buffer water.', 'Öffnet ein Hahn, erwärmt die Station das Trinkwasser mit Pufferwasser.'),
           ['jh', 'pfws', 'fws', 'taps', 'main'], 'dhw')
    return d
