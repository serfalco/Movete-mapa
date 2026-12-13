# MoVeTe · Plan del mapa cultural

Decidido con Tres el 21/11/2026. Para ejecutar desde Claude Code en la PC.

## Qué es

Un mapa interactivo de la oferta cultural de Gran La Plata (La Plata, City Bell, Gonnet, Berisso, Ensenada), pensado para el celular. Es una sección de movete.info (`/mapa/`), no reemplaza la home. En la home se suma un botón grande **"Qué hay cerca tuyo"**. La primera vista y la suscripción al newsletter no se tocan.

En la PC se acomoda solo: mapa a la izquierda, lista a la derecha. No hace falta nada más.

## Repos

- **Repo nuevo `serfalco/Movete-mapa`**, ya creado (https://github.com/serfalco/Movete-mapa). Sigue el patrón de `movete-cine` y `movete-espectaculos`: genera `/mapa/` y las páginas por zona dentro de `Movete-info`, y lo llama el workflow de publicación.
- **Las coordenadas van en `movete-espectaculos/venues.py`**, dentro de `VENUES_DIRECCIONES`, porque las usan también las páginas de sala y el JSON-LD. `Movete-mapa` las lee de ahí.
- **La lista de lugares fijos** (museos, bibliotecas, centros culturales sin evento esa semana) vive en `Movete-mapa`.

## Datos

1. **Geocodificar las salas una sola vez** con Nominatim/OSM y guardar lat/lng. Las dudosas se le preguntan a Tres. **Nunca se inventa ni se deduce una coordenada.**
2. **Lugares fijos:** arrancar con las ~50 salas existentes y sumar museos, bibliotecas populares y centros culturales (gba.gob.ar/cultura, 0221, alternativateatral). Las dudas se le pasan a Tres antes de cargarlas.
3. **Gratis / a la gorra:** se detecta en el texto ("gratis", "entrada libre", "a la gorra"). El filtro se llama **"Gratis (confirmados)"**. Que falten algunos no importa: solo se muestran los confirmados. El formulario `/sumar/` no se toca.
4. **Sala nueva sin coordenadas** (por ejemplo, cargada desde `/sumar/`): el evento sale igual en la lista, sin pin. La sala queda anotada y entra en el chequeo de los martes para que Tres la confirme.

## Mapa

- **Librería y fondo:** Leaflet con fondo de OpenFreeMap (gratis, sin registro). Fondo claro de día y oscuro de noche. No usar los servidores de tiles de OSM, porque su política no permite tráfico de un sitio en producción.
- **Por default se ven los eventos.** El toggle **"Ver también lugares"** suma los fijos.
- **Pines:**
  - Un pin por sala, con color e icono del rubro (los colores actuales del sitio y un set libre tipo Lucide, todo del mismo estilo).
  - Si la sala tiene varios shows, el pin muestra el icono de lo próximo y un numerito con la cantidad de la semana.
  - Los lugares fijos van con un pin gris o de otra forma, con su horario si lo tenemos.
  - Una sala con eventos esa semana se muestra como evento, sin duplicarse.
- **"Activaciones":** el pin late si algo empieza en las próximas 2 horas y se apaga si ya terminó. Hay un modo "esta noche".
- **Filtros:** hoy / finde / semana, franja horaria, rubro, Gratis (confirmados).
- **Geolocalización:**
  - Con permiso del visitante, se calcula todo en el teléfono: la ubicación no llega a MoVeTe, y la página lo dice.
  - Muestra **"Cerca tuyo ahora"** ordenado por distancia, en **cuadras**.
  - Cada show tiene un botón **"Cómo llegar"** que abre Google Maps.
  - Si no da permiso, elige un punto de partida (Plaza Moreno, Meridiano V, City Bell, etc.).
- **Botón "Sorprendeme":** un show al azar que empieza pronto y queda cerca.
- **Un botón "Sumá tu evento"** que lleva a `/sumar/`.

## Aviso de Tres Empanadas

- **Va siempre abajo.** Es dinámico: muestra la próxima fecha real y, si hay ubicación, la distancia ("Tres Empanadas · sáb 21:30 · a 8 cuadras"). Sin fecha próxima, dice "Ver próximas fechas".
- **Etiqueta visible "De la casa".** El pin de TE lleva borde dorado o una estrellita.
- **Un solo link,** con la marca como texto ("Tres Empanadas"), nunca "stand up en La Plata": MoVeTe no compite con TE en búsquedas genéricas.
- **El resto del mapa queda neutral.** Club de Comedia y el resto aparecen como cualquier sala: no se esconde ni se reordena nada.

## SEO

- **Lista indexable debajo del mapa**, porque el mapa en JS casi no lo lee Google.
- **Páginas por zona:** casco, Meridiano V, Tolosa, City Bell, Gonnet, Berisso y Ensenada ("qué hacer esta semana en City Bell"). Entran en el sitemap y en el enlazado interno.
- **Coordenadas (`geo`) en el JSON-LD** de cada sala y evento.

## Orden de trabajo

1. Geocodificar las salas en `venues.py`, con las dudas para Tres. Es la base de todo.
2. Armar `Movete-mapa` con el mapa básico: pines, colores e iconos, filtros y geolocalización.
3. Sumar las páginas por zona y el `geo` en el JSON-LD.
4. Agregar el aviso de TE, "Sorprendeme" y "Gratis (confirmados)".
5. Cargar los lugares fijos y activar el toggle.

## Para después, si hay ganas

- Encadenar la noche ("después de esto, a 5 cuadras, a las 22:30…").
- Botón "Agendar", que genera un `.ics`.
- Favoritos guardados en el teléfono, sin cuentas.
- Links que guardan el filtro, para mandarlos por WhatsApp.
- Imagen semanal del mapa para las publicaciones automáticas de IG y Facebook.

## Reglas que siguen valiendo

- Ante una duda chica, preguntarle a Tres: no dejar el ítem afuera ni inventarlo.
- No tocar los User-Agent de los scrapers.
- Los PRs los mergea Tres.
