"""Building blocks shared by many catalog diagrams."""
from lib import D, T
from parts import part, mk

HP_MODES = {
    'heat': (T('Heating', 'Heizen'), T('The heat pump heats the rooms.', 'Die Wärmepumpe heizt die Räume.')),
    'dhw': (T('Hot water', 'Warmwasser'), T('The heat pump heats the hot-water tank. Heating pauses for this time.',
                                            'Die Wärmepumpe lädt den Warmwasserspeicher. Die Heizung pausiert so lange.')),
    'defrost': (T('Defrost', 'Abtauen'), T('Ice on the outdoor unit melts. The heat pump takes heat from the water for a few minutes.',
                                          'Das Eis an der Außeneinheit taut ab. Die Wärmepumpe nimmt dafür einige Minuten Wärme aus dem Wasser.')),
    'cool': (T('Cooling', 'Kühlen'), T('The heat pump runs in reverse and sends cool water, above the dew point, through the floor. A dew point sensor protects against condensation.',
                                       'Die Wärmepumpe läuft umgekehrt und schickt kühles Wasser, über dem Taupunkt, durch den Boden. Ein Taupunktfühler schützt vor Kondenswasser.')),
    'gas': (T('Boiler support', 'Kesselunterstützung'), T('On very cold days the gas boiler adds heat or takes over.',
                                                       'An sehr kalten Tagen liefert der Gaskessel zusätzlich Wärme oder übernimmt ganz.')),
}
GAS_MODES = {
    'heat': (T('Heating', 'Heizen'), T('The boiler heats the rooms.', 'Der Kessel heizt die Räume.')),
    'dhw': (T('Hot water', 'Warmwasser'), T('The boiler heats the hot water. Heating pauses for this time.',
                                            'Der Kessel bereitet Warmwasser. Die Heizung pausiert so lange.')),
}


def modes(d, table, ids):
    for i in ids:
        d.mode(i, *table[i])


def hp_front(d, dhw=True, heater=True, modes_all=('heat', 'dhw', 'defrost'), frame_label=None):
    """Outdoor unit, indoor frame, PC0, backup heater and diverter valve VW1.
    Returns (node, port) where the heating flow starts. Flow runs along y = 140."""
    part(d, 'air_hp', 'outdoor', 'heat_pump', 0, 122)
    right = 500 if dhw else (410 if heater else 300)
    d.node('indoor', 'frame', 210, 90, label=frame_label or T('Indoor unit', 'Inneneinheit'), w=right - 210 + 20, h=100)
    part(d, 'pc0', 'pc0', 'pump', 230, 124)
    d.pipe('prim', 'outdoor', 'out', 'pc0', 'in', 'flow', modes_all,
           T('Water from the outdoor unit.', 'Wasser von der Außeneinheit.'), markers=[mk(d, 'flex', 0.25), mk(d, 'safety_heat', 0.75)])
    last = ('pc0', 'out')
    if heater:
        part(d, 'heater', 'heater', 'heater', 320, 124)
        d.pipe('prim2', 'pc0', 'out', 'heater', 'in', 'flow', modes_all)
        last = ('heater', 'out')
    if dhw:
        part(d, 'vw1', 'vw1', 'valve_3way', 430, 124)
        d.pipe('prim3', *last, 'vw1', 'ab', 'flow', modes_all)
        return ('vw1', 'a')
    return last


def ret_backbone(d, gen=('outdoor', 'in'), modes_all=('heat', 'dhw', 'defrost'), jret_x=164, jv_x=394, vessel=True,
                 gen_pts=None, ret2_dhw=False):
    """Return line along y = 300: jv (vessel tee) -> jret -> generator. Heating return enters jv.r."""
    d.node('jret', 'junction', jret_x, 294)
    d.pipe('ret', 'jret', 't', *gen, 'return', modes_all,
           T('Cool water back to the heat source.', 'Abgekühltes Wasser zurück zum Wärmeerzeuger.'),
           markers=[mk(d, 'filter', 0.5)], points=gen_pts)
    if vessel:
        d.node('jv', 'junction', jv_x, 294)
        part(d, 'vessel', 'vessel', 'expansion_vessel', jv_x - 54, 330)
        d.pipe('ret2', 'jv', 'l', 'jret', 'r', 'return', [m for m in modes_all if m != 'dhw'] if ret2_dhw is False else list(modes_all))
        d.pipe('exp', 'vessel', 'p', 'jv', 'b', 'other', [])
        return ('jv', 'r')
    return ('jret', 'r')


def dhw_tank(d, x=300, y=440, charge_from=('vw1', 'b'), charge_pts=None, ret_to=('jret', 'b'), ret_pts=None,
             charge_mode='dhw', charge_markers=(), ret_markers=()):
    part(d, 'dhw', 'tank', 'dhw_tank', x, y)
    part(d, 'taps', 'taps', 'tap', x + 240, y - 8)
    part(d, 'main', 'main', 'box', x + 240, y + 48, w=120, h=48)
    taps_modes = [m['id'] for m in d.modes]
    d.pipe('hot', 'tank', 'hot', 'taps', 'in', 'dhw', taps_modes, T('Hot drinking water to the taps.', 'Warmes Trinkwasser zu den Zapfstellen.'))
    d.pipe('cold', 'main', 'l', 'tank', 'cold', 'cold', taps_modes, T('Cold water flows into the bottom of the tank.', 'Kaltwasser fließt unten in den Speicher.'),
           markers=[mk(d, 'safety_dhw')])
    if charge_from:
        d.pipe('charge', *charge_from, 'tank', 'coil_in', 'flow', [charge_mode],
               T('Hot heating water to the coil in the tank.', 'Heißes Heizwasser zur Wendel im Speicher.'), points=charge_pts, markers=list(charge_markers))
    if ret_to:
        d.pipe('chargeret', 'tank', 'coil_out', *ret_to, 'return', [charge_mode],
               T('Cooled water from the coil back to the heat source.', 'Abgekühltes Wasser von der Wendel zurück zum Wärmeerzeuger.'),
               points=ret_pts, markers=list(ret_markers))


EMIT_TEXT = {
    'rad': T('The radiators give the heat to the rooms.', 'Die Heizkörper geben die Wärme an die Räume ab.'),
    'ufh': T('The floor gives the heat to the rooms.', 'Der Fußboden gibt die Wärme an die Räume ab.'),
    'both': T('The radiators and the floor give the heat to the rooms.', 'Heizkörper und Fußboden geben die Wärme an die Räume ab.'),
}


def std_hp_steps(d, emit_ids, extra=None, has_dhw=True, emit='rad', defrost_focus=('outdoor', 'pc0'), defrost_text=None):
    d.step(T('The outdoor unit takes heat from the air. The primary pump moves the water through it.',
             'Die Außeneinheit nimmt Wärme aus der Luft auf. Die Primärpumpe fördert das Wasser hindurch.'), ['outdoor', 'pc0'], 'heat')
    for s in extra or ():
        d.step(*s)
    d.step(EMIT_TEXT[emit], emit_ids, 'heat')
    if has_dhw:
        d.step(T('For hot water the 3-way valve switches over. All heat goes into the tank coil for this time.',
                 'Für Warmwasser schaltet das 3-Wege-Ventil um. Die ganze Wärme geht dann in die Wendel des Speichers.'),
               ['vw1', 'tank'], 'dhw')
    d.step(defrost_text or T('In defrost the heat pump takes heat back from the water to melt ice on the outdoor unit. The water keeps flowing the same way.',
                             'Beim Abtauen holt sich die Wärmepumpe Wärme aus dem Wasser zurück, um das Eis an der Außeneinheit zu schmelzen. Das Wasser fließt dabei in dieselbe Richtung.'),
           list(defrost_focus), 'defrost')
