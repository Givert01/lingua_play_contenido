# Lingua Play 5.8 · Mundo Vivo con fuentes variadas

## Lo que cambia

La automatización semanal sigue creando un **Pull Request**, nunca publica directamente en la app.
El generador intenta incorporar **una sola publicación A1 por ejecución**, alternando categorías:

- **Libros / Open Library:** datos bibliográficos verificables de una ficha real: título, autor y año de primera publicación. No copia ninguna página del libro ni inventa su argumento.
- **Geografía / USGS:** reporte de sismo revisado de la última semana (magnitud de 4.5 a 5.8); fecha UTC, ubicación tal como figura en la fuente y magnitud. **No es un aviso de emergencias.** La revisión humana debe comprobar fecha y lugar; los datos pueden cambiar.
- **Arte / The Met:** obras de dominio público y metadatos ya soportados en la versión 5.7.
- **Ciencia / NASA:** sigue proporcionando *ideas* de publicaciones, **no** lecciones automáticas basadas solo en titulares.

La selección considera el tema de la última publicación para no repetir la misma categoría cuando hay alternativa. Si una fuente no responde, prueba otra. No garantiza la generación de una lección nueva cada semana.

## Cómo usar

1. En GitHub, **Actions → Mundo Vivo - propuestas semanales → Run workflow**.
2. Si hay nueva propuesta, abre **Pull requests** y revisa el JSON y su archivo `borradores/evidencia_*.json`.
3. Verifica autoría, años, fechas, hechos, vocabulario A1, preguntas, idioma natural y permisos.
4. Fusiona únicamente si todo está correcto. La app Android recibe la nueva publicación al pulsar **Mundo → Buscar novedades**.

Se programa un intento los lunes a las 15:17 UTC, sujeto a la disponibilidad de GitHub Actions y de las APIs externas.

## Compatibilidad y límites

- **No es necesario reemplazar archivos Flutter.** Mundo Vivo 5.6 usa el mismo formato JSON.
- Se conservan `catalogo_ejemplo.json` y los identificadores existentes. No se borran los resultados ya guardados.
- Se respeta el límite del catálogo de la app: **70 publicaciones y 700 KB**. Cuando se alcance habrá que diseñar paginación; el generador no elimina lecturas antiguas automáticamente.
- Las plantillas A1 son deliberadamente sencillas; aún requieren criterio pedagógico y revisión humana.
- El calendario no publica automáticamente: *preparar un borrador* ≠ *aprobar una lección*.

## Fuentes técnicas

- The Met: https://metmuseum.github.io/ (registros Open Access y dominio público por obra).
- Open Library: https://openlibrary.org/dev/docs/api/search (metadatos de obras).
- USGS: https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php (feeds GeoJSON de terremotos).
- NASA: https://www.nasa.gov/rss-feeds/ (ideas que necesitan lectura y revisión).

## Pruebas locales

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
python scripts/validar.py catalogo_ejemplo.json
```