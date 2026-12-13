"""Ubica salas por calle y número con las direcciones cargadas en OSM.

Se corrió una vez desde GitHub Actions; para repetirlo, correrlo en una
máquina con internet.

Para las que no tienen esquina en el catálogo (13/12/2026, pedido de Tres:
"con calle y número llegás bien"). Baja de Overpass todo lo que tenga
addr:street + addr:housenumber en esas calles y, para cada sala, toma el
número exacto o interpola entre el más cercano por debajo y por arriba del
mismo lado de la calle (misma paridad). También busca por nombre las que OSM
podría tener cargadas como lugar. Imprime JSON; la carga la decide una persona.
"""
from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request

UA = 'movete.info-mapa/1.0 (https://movete.info/mapa/)'
BBOX = '-35.05,-58.20,-34.78,-57.80'
ENDPOINTS = ['https://overpass-api.de/api/interpreter',
             'https://overpass-api.de/api/interpreter',
             'https://overpass.kumi.systems/api/interpreter',
             'https://overpass.private.coffee/api/interpreter']

# clave -> (regex de addr:street, número)
POR_NUMERO = {
    'area_chica': ('^(Boulevard|Avenida|Calle) 83$', 403),
    'colibri': ('^Diagonal 77$', 444),
    'la_merceria': ('^Calle 1$', 210),
    'jubilados_abogados': ('^Avenida 13$', 831),
    'desafinado_club': ('^Diagonal 93$', 52),
    'entre_pueblos': ('^Calle 13 ?[Cc]$', 372),
    'rayuela': ('^Plaza Italia$', 187),
    'el_tiatrito': ('^Calle 134$', 21),
}
# clave -> regex de nombre
POR_NOMBRE = {
    'puerta_b': 'Puerta B',
    'tcb_berisso': 'Teatro Comunitario de Berisso|TCB',
    'jardin_botanico': 'Jard[ií]n Bot[aá]nico|Parque Saavedra',
    'rayuela': 'Rayuela',
    'area_chica': '[ÁA]rea Chica',
    'colibri': 'Colibr[ií]',
    'la_merceria': 'Mercer[ií]a',
    'desafinado_club': 'Desafinado',
    'entre_pueblos': 'Entre Pueblos',
    'el_tiatrito': 'Tiatrito',
}


def overpass(q: str) -> dict:
    data = urllib.parse.urlencode({'data': q}).encode()
    for url in ENDPOINTS:
        try:
            req = urllib.request.Request(url, data=data, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=200) as r:
                cuerpo = r.read().decode('utf-8', 'replace')
            try:
                return json.loads(cuerpo)
            except ValueError:
                print(f'# {url} no devolvió JSON: ' + ' '.join(re.sub(r'<[^>]+>', ' ', cuerpo).split())[-700:], flush=True)
        except Exception as e:  # noqa: BLE001
            print(f'# {url}: {e}', flush=True)
        time.sleep(5)
    raise SystemExit('ningún servidor de Overpass respondió')


def punto(e: dict):
    if 'lat' in e:
        return e['lat'], e['lon']
    c = e.get('center')
    return (c['lat'], c['lon']) if c else None


def numero(txt: str):
    m = re.match(r'\s*(\d+)', txt or '')
    return int(m.group(1)) if m else None


def main() -> None:
    calles = '|'.join(rx.strip('^$') for rx, _ in POR_NUMERO.values())
    nombres = '|'.join(POR_NOMBRE.values())
    q = (f'[out:json][timeout:180];('
         f'nwr["addr:street"~"^({calles})$"]["addr:housenumber"]({BBOX});'
         f'nwr["name"~"{nombres}",i]({BBOX});'
         f');out center tags;')
    els = overpass(q)['elements']
    out = {}
    for clave, (rx, n) in POR_NUMERO.items():
        r = re.compile(rx)
        dirs = []
        for e in els:
            t = e.get('tags', {})
            num = numero(t.get('addr:housenumber'))
            p = punto(e)
            if p and num is not None and r.match(t.get('addr:street', '')):
                dirs.append((num, round(p[0], 6), round(p[1], 6), t.get('addr:street'), t.get('addr:city', '')))
        mismo = sorted(d for d in dirs if d[0] % 2 == n % 2)
        exacto = [d for d in dirs if d[0] == n]
        abajo = [d for d in mismo if d[0] < n][-1:]
        arriba = [d for d in mismo if d[0] > n][:1]
        out[clave] = {'numero': n, 'exacto': exacto, 'abajo': abajo, 'arriba': arriba,
                      'cercanos': sorted(dirs, key=lambda d: abs(d[0] - n))[:6]}
    for clave, rx in POR_NOMBRE.items():
        r = re.compile(rx, re.I)
        out.setdefault(clave, {})['por_nombre'] = [
            (e['tags'].get('name'), *[round(x, 6) for x in punto(e)], e['type'] + '/' + str(e['id']),
             e['tags'].get('addr:street', ''), e['tags'].get('addr:housenumber', ''))
            for e in els if punto(e) and r.search(e.get('tags', {}).get('name', ''))][:8]
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
