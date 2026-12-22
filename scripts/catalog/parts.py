"""Reusable parts with default English and German texts."""
from lib import T

X = {
    # generators
    'air_hp': (T('Outdoor unit', 'Außeneinheit'), T('Air to water, monoblock', 'Luft/Wasser, Monoblock'),
               T('The outdoor unit takes heat from the outside air and gives it to the heating water. It works best with low flow temperatures.',
                 'Die Außeneinheit nimmt Wärme aus der Außenluft auf und gibt sie an das Heizwasser ab. Sie arbeitet am besten mit niedrigen Vorlauftemperaturen.')),
    'gas_boiler': (T('Gas boiler', 'Gaskessel'), T('Condensing', 'Brennwert'),
                   T('The gas boiler burns gas and heats the water. A condensing boiler is most efficient when the return water is cool, below about 55 °C.',
                     'Der Gaskessel verbrennt Gas und erwärmt das Wasser. Ein Brennwertkessel arbeitet am effizientesten, wenn das Rücklaufwasser kühl ist, unter etwa 55 °C.')),
    # pumps and valves
    'pc0': (T('Primary pump', 'Primärpumpe'), None,
            T('The primary pump moves water through the heat pump. It must keep a minimum flow, especially during defrost.',
              'Die Primärpumpe bewegt das Wasser durch die Wärmepumpe. Sie muss einen Mindestvolumenstrom halten, besonders beim Abtauen.')),
    'heater': (T('Backup heater', 'Heizstab'), None,
               T('An electric heater in the flow pipe. It helps on very cold days and for hot-water disinfection. Over the year, its heat costs about three times as much as heat pump heat.',
                 'Ein Elektro-Heizstab im Vorlauf. Er hilft an sehr kalten Tagen und bei der thermischen Desinfektion. Im Jahresmittel kostet seine Wärme etwa dreimal so viel wie Wärmepumpenwärme.')),
    'vw1': (T('3-way valve', '3-Wege-Ventil'), None,
            T('The 3-way valve sends the warm heating water to the heating or to the coil in the hot-water tank. It never does both at once.',
              'Das 3-Wege-Ventil schickt das warme Heizwasser in die Heizung oder in die Wendel des Warmwasserspeichers. Es macht nie beides gleichzeitig.')),
    'pc1': (T('Heating pump', 'Heizkreispumpe'), None,
            T('The heating pump moves water from the buffer to the radiators.',
              'Die Heizkreispumpe fördert Wasser vom Puffer zu den Heizkörpern.')),
    'pc2': (T('Floor pump', 'Fußbodenpumpe'), None,
            T('The floor pump moves water through the mixed floor heating circuit.',
              'Die Fußbodenpumpe fördert Wasser durch den gemischten Fußbodenheizkreis.')),
    'mixer': (T('Mixing valve', 'Mischer'), None,
              T('The mixing valve blends hot flow water with cool return water. This keeps the floor heating at a lower, safe temperature.',
                'Der Mischer mischt heißes Vorlaufwasser mit kühlem Rücklaufwasser. So bleibt die Fußbodenheizung auf einer niedrigeren, sicheren Temperatur.')),
    # emitters
    'radiators': (T('Radiators', 'Heizkörper'), None,
                  T('The radiators give heat to the rooms. Larger radiators need a lower flow temperature for the same heat. That saves energy, most of all with heat pumps and condensing boilers.',
                    'Die Heizkörper geben Wärme an die Räume ab. Größere Heizkörper brauchen für dieselbe Wärme eine niedrigere Vorlauftemperatur. Das spart Energie, vor allem bei Wärmepumpen und Brennwertkesseln.')),
    'ufh': (T('Floor heating', 'Fußbodenheizung'), None,
            T('Pipes in the screed heat the floor. The large surface works with low flow temperatures, often 30 to 35 °C.',
              'Rohre im Estrich erwärmen den Boden. Die große Fläche arbeitet mit niedrigen Vorlauftemperaturen, oft 30 bis 35 °C.')),
    # tanks and water
    'buffer_series_ret': (T('Buffer', 'Puffer'), T('Series, return', 'Reihe, Rücklauf'),
                          T('The buffer sits in the return pipe. All water flows through it in one direction, and there is no second pump. It adds water volume for defrost and fewer compressor starts.',
                            'Der Puffer sitzt im Rücklauf. Das ganze Wasser fließt in einer Richtung hindurch, es gibt keine zweite Pumpe. Er bringt Wasservolumen für das Abtauen und weniger Verdichterstarts.')),
    'buffer_series_flow': (T('Buffer', 'Puffer'), T('Series, flow', 'Reihe, Vorlauf'),
                           T('The buffer sits in the flow pipe. All water passes through it, and there is no second pump. It adds water volume for defrost and keeps cold defrost water away from the radiators for a while. It does not secure the minimum flow.',
                             'Der Puffer sitzt im Vorlauf. Das ganze Wasser fließt hindurch, es gibt keine zweite Pumpe. Er bringt Wasservolumen für das Abtauen und hält das kalte Abtauwasser eine Zeit lang von den Heizkörpern fern. Den Mindestvolumenstrom sichert er nicht.')),
    'buffer_parallel': (T('Buffer', 'Puffer'), T('Parallel', 'Parallel'),
                        T('The heat pump loop and the heating loop meet in the buffer. Each loop has its own pump. When the two pumps move different amounts of water, hot and cool water mix in the buffer.',
                          'Der Wärmepumpenkreis und der Heizkreis treffen sich im Puffer. Jeder Kreis hat eine eigene Pumpe. Wenn die beiden Pumpen unterschiedlich viel Wasser bewegen, mischen sich warmes und kühles Wasser im Puffer.')),
    'separator': (T('Separator', 'Hydraulische Weiche'), T('No storage', 'Ohne Speicher'),
                  T('A low-loss header: a short pipe with a wide cross-section. It decouples the heat source loop from the heating circuits. Each side has its own pump. It stores almost no water.',
                    'Eine hydraulische Weiche: ein kurzes Rohr mit großem Querschnitt. Sie entkoppelt den Erzeugerkreis von den Heizkreisen. Jede Seite hat eine eigene Pumpe. Sie speichert fast kein Wasser.')),
    'dhw': (T('Hot-water tank', 'Warmwasserspeicher'), T('Indirect, with coil', 'Indirekt, mit Heizwendel'),
            T('The tank stores drinking water. Heating water flows through a coil inside and heats it. Drinking water and heating water never mix.',
              'Der Speicher bevorratet Trinkwasser. Heizwasser fließt durch eine Wendel im Inneren und erwärmt es. Trinkwasser und Heizwasser mischen sich nie.')),
    'taps': (T('Taps', 'Zapfstellen'), None, T('Kitchen, bathroom and shower.', 'Küche, Bad und Dusche.')),
    'main': (T('Cold water main', 'Kaltwasseranschluss'), None,
             T('The mains water supply of the house.', 'Der Trinkwasseranschluss des Hauses.')),
    'vessel': (T('Expansion vessel', 'Ausdehnungsgefäß'), None,
               T('Water expands when it warms up. The vessel takes up the extra volume and keeps the pressure stable.',
                 'Wasser dehnt sich beim Erwärmen aus. Das Gefäß nimmt das zusätzliche Volumen auf und hält den Druck stabil.')),
}

M = {
    'flex': (T('Flexible hoses', 'Flexschläuche'),
             T('Flexible hoses stop compressor vibration from going into the house pipes.',
               'Flexschläuche verhindern, dass Vibrationen des Verdichters in die Hausleitungen gehen.')),
    'filter': (T('Filter and magnet', 'Filter mit Magnet'),
               T('A dirt filter with a magnet catches sludge and rust before they reach the heat source.',
                 'Ein Schmutzfilter mit Magnet fängt Schlamm und Rost ab, bevor sie den Wärmeerzeuger erreichen.')),
    'check': (T('Check valve', 'Rückschlagventil'),
              T('The check valve lets water flow in one direction only. It stops water flowing backwards through an idle branch.',
                'Das Rückschlagventil lässt Wasser nur in eine Richtung fließen. Es verhindert, dass Wasser rückwärts durch einen stillstehenden Zweig fließt.')),
    'trv': (T('Thermostatic valves', 'Thermostatventile'),
            T('Thermostatic valves on each radiator. With a heat pump, keep them mostly open and set the flow temperature with the heating curve.',
              'Thermostatventile an jedem Heizkörper. Bei einer Wärmepumpe bleiben sie am besten weit offen. Die Vorlauftemperatur regelt die Heizkurve.')),
    'trv_gen': (T('Thermostatic valves', 'Thermostatventile'),
                T('Thermostatic valves on each radiator limit the room temperature.',
                  'Thermostatventile an jedem Heizkörper begrenzen die Raumtemperatur.')),
    'limiter': (T('Floor temperature limiter', 'Temperaturwächter Fußboden'),
                T('Switches off the pump of this circuit if the flow water gets too hot for the screed.',
                  'Schaltet die Pumpe dieses Kreises ab, wenn das Vorlaufwasser für den Estrich zu heiß wird.')),
    'limiter_direct': (T('Floor temperature limiter', 'Temperaturwächter Fußboden'),
                       T('Stops the heat source, any electric heater and the pump if the water gets too hot for the floor.',
                         'Stoppt Wärmeerzeuger, Pumpe und einen vorhandenen Heizstab, wenn das Wasser für den Boden zu heiß wird.')),
    'overflow': (T('Overflow valve', 'Überströmventil'),
                 T('A spring-loaded valve between flow and return. It opens when too many room valves close, so water keeps moving through the heat pump. In normal operation it should stay closed.',
                   'Ein federbelastetes Ventil zwischen Vor- und Rücklauf. Es öffnet, wenn zu viele Raumventile schließen, damit weiter Wasser durch die Wärmepumpe fließt. Im Normalbetrieb soll es geschlossen bleiben.')),
    'safety_dhw': (T('Safety group', 'Sicherheitsgruppe'),
                   T('Safety valve, check valve and shut-off for the cold water inlet of the tank.',
                     'Sicherheitsventil, Rückflussverhinderer und Absperrung im Kaltwasserzulauf des Speichers.')),
    'safety_heat': (T('Safety valve and air vent', 'Sicherheitsventil und Entlüfter'),
                    T('The safety valve releases water above about 3 bar. Nothing may shut it off from the heat source. A gauge shows the pressure, and a vent lets trapped air out.',
                      'Das Sicherheitsventil lässt ab etwa 3 bar Wasser ab. Es darf vom Wärmeerzeuger nicht absperrbar sein. Ein Manometer zeigt den Druck, ein Entlüfter lässt eingeschlossene Luft heraus.')),
}


def part(d, key, id, symbol, x, y, **kw):
    label, detail, expl = X[key]
    return d.node(id, symbol, x, y, label=kw.pop('label', label), detail=kw.pop('detail', detail),
                  expl=kw.pop('expl', expl), **kw)


def mk(d, key, t=0.5, name=None, expl=None):
    n, e = M[key]
    return d.marker(name or n, expl or e, t)
