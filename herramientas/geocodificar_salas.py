"""Busca en Nominatim/OSM las salas de VENUES_DIRECCIONES sin coordenadas.

Desde Claude no hay salida a Nominatim: se corrió una vez desde GitHub
Actions (13/12/2026). Para repetirlo, correrlo en una máquina con internet.

No escribe nada en el catálogo: imprime los candidatos y una persona decide
cuáles se cargan. Criterio de siempre: se acepta solo si OSM coincide en
calle y número, o en nombre y calle. Nunca se inventa ni se deduce una
coordenada.

Respeta la política de uso de Nominatim: un pedido por segundo como máximo
y un User-Agent que identifica al proyecto.

    python herramientas/geocodificar_salas.py
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(os.environ.get('MOVETE_ESPECTACULOS', AQUI.parent / 'movete-espectaculos'))))
from venues import VENUES_DIRECCIONES  # noqa: E402

UA = 'movete.info-mapa/1.0 (https://movete.info/mapa/)'
VIEWBOX = '-58.20,-34.78,-57.80,-35.05'  # Gran La Plata


def pedir(params: dict) -> list:
    params = {**params, 'format': 'jsonv2', 'limit': 3, 'addressdetails': 1,
              'countrycodes': 'ar', 'viewbox': VIEWBOX, 'bounded': 1}
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    time.sleep(1.1)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except Exception as e:  # noqa: BLE001
        return [{'error': str(e)}]


def localidad(direccion: str) -> str:
    partes = [p.strip() for p in direccion.split(',')]
    return partes[-1] if len(partes) > 1 else 'La Plata'


def calle_y_numero(direccion: str) -> str:
    primera = re.sub(r'\(.*?\)', '', direccion.split(',')[0])
    primera = re.sub(r'\b(e/|entre|esquina|esq\.?)\s.*', '', primera, flags=re.I)
    return re.sub(r'\s+', ' ', primera.replace('N°', '')).strip()


def resumen(r: dict) -> dict:
    if 'error' in r:
        return {'error': r['error']}
    a = r.get('address', {})
    return {'lat': round(float(r['lat']), 6), 'lng': round(float(r['lon']), 6),
            'tipo': f"{r.get('category', '')}/{r.get('type', '')}", 'nombre': r.get('name') or '',
            'calle': a.get('road', ''), 'numero': a.get('house_number', ''),
            'localidad': a.get('city') or a.get('town') or a.get('suburb') or '',
            'osm': f"{r.get('osm_type', '')}/{r.get('osm_id', '')}"}


def main() -> None:
    salida = []
    for clave, (nombre, direccion, _alias, *resto) in VENUES_DIRECCIONES.items():
        if resto and resto[0]:
            continue
        loc = localidad(direccion)
        salida.append({
            'clave': clave, 'nombre': nombre, 'direccion': direccion,
            'por_calle': [resumen(r) for r in pedir({'street': calle_y_numero(direccion), 'city': loc})],
            'por_nombre': [resumen(r) for r in pedir({'q': f'{nombre}, {loc}'})],
        })
    print(json.dumps(salida, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
