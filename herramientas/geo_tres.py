import json, time, urllib.parse, urllib.request, sys
sys.path.insert(0, 'herramientas')
UA = 'movete.info-mapa/1.0 (https://movete.info/mapa/)'
for q in ['Avenida 51 1177, La Plata', 'Calle 51 1177, La Plata']:
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'jsonv2', 'limit': 2, 'countrycodes': 'ar'})
    try:
        for x in json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60).read()):
            print('NOM buena_vista |', x['display_name'][:110], '|', x['lat'], x['lon'], x['type'])
    except Exception as e:
        print('ERR', e)
    time.sleep(2)
import esquinas as e
e.SALAS = {'beirut': ('5', ['65']), 'los_lobos': ('13', ['527', '528']), 'cajade': ('643', ['12', '13']),
           'pasillo_9': ('9', ['59', 'Diagonal 73']), 'mush_room': ('Diagonal 80', ['2', '3'])}
for i in range(5):
    try:
        e.main(); break
    except BaseException as ex:
        print('ESQ err', repr(ex), flush=True); time.sleep(30)
