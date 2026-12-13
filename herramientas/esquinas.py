"""Ubica salas por las esquinas de sus calles en OpenStreetMap (Overpass).

Se corrió una vez desde GitHub Actions; para repetirlo, correrlo en una máquina
con internet. Para las direcciones que Nominatim no encuentra con calle y número (13/12/2026,
pedido de Tres: "tenés todas las direcciones"). Una dirección "X y Y" o
"X esquina Y" es la esquina; "X entre A y B" es el punto medio de la cuadra,
entre las esquinas X-A y X-B. Imprime JSON con lo que encontró: un humano (o
Claude) decide qué carga en venues.py.

    python herramientas/esquinas.py
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request

UA = 'movete.info-mapa/1.0 (https://movete.info/mapa/)'
BBOX = '-35.05,-58.20,-34.78,-57.80'  # Gran La Plata (s,w,n,e)

# clave de venues.py -> (calle, [cruces]). Un cruce = esquina; dos = cuadra.
SALAS = {
    'los_hornos_1103': ('66', ['173']),
    'teatro_abierto': ('38', ['20', '21']),
    'teatro_discepolo': ('12', ['62', '63']),
    'teatro_el_escape': ('44', ['23', '24']),
    'teatro_la_lechuza': ('58', ['10', '11']),
    'telon_negro': ('13', ['32', '33']),
    'proyecciones_terrestres': ('3', ['66', '67']),
    'jardin_botanico': ('66', ['13']),
    'refugio_62': ('10', ['62']),
    'la_maga': ('1', ['35', '36']),
    'altillo_del_sur': ('1', ['67']),
    'pura_vida': ('Diagonal 78', ['8', '61']),
    'comunidad_raices': ('139', ['40', '41']),
    'la_hormiguera': ('8', ['61', '62']),
    'tcb_berisso': ('Nueva York', ['Marsella']),
    'blondie_cultural': ('11', ['54', '55']),
    'comunidad_ferroviaria': ('3', ['526']),
    'distrito_arte_cultura': ('46', ['19', '20']),
    'puerta_b': ('Montevideo', ['25 de Mayo', '18']),
}


ENDPOINTS = ['https://overpass-api.de/api/interpreter',
             'https://overpass.kumi.systems/api/interpreter',
             'https://overpass.private.coffee/api/interpreter']


def regex_nombre(calle: str) -> str:
    if calle.isdigit():
        return f'(Calle|Avenida|Boulevard) {calle}'
    return calle


def bajar_calles() -> dict[str, list[list[int]]]:
    """Un solo pedido con todas las calles que hacen falta: nombre -> listas
    de ids de nodo (una por tramo)."""
    nombres = sorted({regex_nombre(x) for calle, cruces in SALAS.values() for x in [calle, *cruces]})
    rx = '^(' + '|'.join(nombres) + ')$'
    q = f'[out:json][timeout:180];way["highway"]["name"~"{rx}"]({BBOX});out body;>;out skel qt;'
    data = urllib.parse.urlencode({'data': q}).encode()
    for url in ENDPOINTS:
        try:
            req = urllib.request.Request(url, data=data, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=200) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            print(f'# {url}: {e}', flush=True)
            time.sleep(5)
    raise SystemExit('ningún servidor de Overpass respondió')


def main() -> None:
    import re
    data = bajar_calles()
    nodos = {e['id']: (round(e['lat'], 6), round(e['lon'], 6)) for e in data['elements'] if e['type'] == 'node'}
    ways = [e for e in data['elements'] if e['type'] == 'way']

    def nodos_de(calle: str) -> set[int]:
        rx = re.compile('^(' + regex_nombre(calle) + ')$')
        return {n for w in ways if rx.match(w.get('tags', {}).get('name', '')) for n in w['nodes']}

    out = {}
    for clave, (calle, cruces) in SALAS.items():
        base = nodos_de(calle)
        out[clave] = {'calle': calle,
                      'cruces': {c: sorted({nodos[n] for n in base & nodos_de(c) if n in nodos}) for c in cruces}}
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
