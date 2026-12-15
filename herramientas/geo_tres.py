import json, time, urllib.parse, urllib.request, sys
sys.path.insert(0, 'herramientas')
UA = 'movete.info-mapa/1.0 (https://movete.info/mapa/)'
Q = {
 'pampa_cultural': 'Calle 11 1434, La Plata', 'sala_301130': 'Avenida 1 407, La Plata',
 'parda': 'Calle 18 1862, La Plata', 'mush_room': 'Diagonal 80 767, La Plata',
 'cc_buena_vista': 'Avenida 51 1177, La Plata', 'centro_gallego': 'Calle 42 373, La Plata',
 'progresista': 'Calle 35 1170, La Plata', 'rabieta': 'Avenida 53 704, La Plata',
 'calle_uno': 'Avenida 1 236, La Plata', 'brandsen': 'Sáenz Peña 601, Brandsen',
 'corner': 'Calle 3 1189, La Plata', 'celci': 'Calle 62 238, La Plata',
 'misericordia': 'Calle 4 374, La Plata',
}
for k, q in Q.items():
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'jsonv2', 'limit': 2, 'countrycodes': 'ar'})
    try:
        r = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=30).read())
    except Exception as e:
        r = []
        print('ERR', k, e)
    for x in r:
        print('NOM', k, '|', x['display_name'][:110], '|', x['lat'], x['lon'], x['type'])
    if not r: print('NOM', k, '| -')
    time.sleep(1.2)
import esquinas as e
e.SALAS = {'beirut': ('5', ['65']), 'los_lobos': ('13', ['527', '528']), 'cajade': ('643', ['12', '13']),
           'pasillo_9': ('9', ['59', 'Diagonal 73'])}
for i in range(3):
    try:
        e.main(); break
    except Exception as ex:
        print('ESQ err', ex); time.sleep(20)
