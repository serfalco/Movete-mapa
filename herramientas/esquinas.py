"""Ubica salas por las esquinas de sus calles en OpenStreetMap (Overpass).

Para las direcciones que Nominatim no encuentra con calle y número (13/12/2026,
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


def patron(calle: str) -> str:
    if calle.isdigit():
        return f'^(Calle|Avenida|Av\\\\.?|Boulevard) {calle}$'
    return calle  # nombre: se busca contenido ("Diagonal 78", "Nueva York")


def esquinas(a: str, b: str) -> list[tuple[float, float]]:
    q = f"""[out:json][timeout:60];
way["highway"]["name"~"{patron(a)}"]({BBOX})->.a;
way["highway"]["name"~"{patron(b)}"]({BBOX})->.b;
node(w.a)->.na;
node(w.b)->.nb;
node.na.nb;
out;"""
    data = urllib.parse.urlencode({'data': q}).encode()
    req = urllib.request.Request('https://overpass-api.de/api/interpreter', data=data,
                                 headers={'User-Agent': UA})
    time.sleep(2)
    for intento in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return [(round(e['lat'], 6), round(e['lon'], 6)) for e in json.load(r)['elements']]
        except Exception as e:  # noqa: BLE001
            err = str(e)
            time.sleep(10)
    return [('error', err)]


def main() -> None:
    out = {}
    for clave, (calle, cruces) in SALAS.items():
        out[clave] = {'calle': calle, 'cruces': {c: esquinas(calle, c) for c in cruces}}
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
