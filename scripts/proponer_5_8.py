#!/usr/bin/env python3
"""Lingua Play 5.8: prepara UNA propuesta A1 por ejecución, con fuentes variadas.

No publica directamente: GitHub Actions abre un Pull Request sujeto a revisión.
No usa textos protegidos: solo hechos/metadatos públicos redactados de nuevo.
"""
import datetime as dt
import json
import re
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path

from proponer import API as MET_API, RSS as NASA_RSS, TEMAS as MET_TEMAS, adaptar as met_adaptar, get

CATALOGO = Path("catalogo_ejemplo.json")
LIMITE = 70
ASUNTOS_LIBROS = ("nature", "ocean", "astronomy", "gardens", "birds", "space")
USGS = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_week.geojson"


def limpia(value, max_len=70):
    if not isinstance(value, str):
        return ""
    value = re.sub(r"\s+", " ", value).strip()
    # Para el primer piloto se prefieren nombres simples y legibles por principiantes.
    if not 2 <= len(value) <= max_len or any(x in value for x in "<>{}[]\n\r\t"):
        return ""
    return value


def libro_desde_metadatos(doc, existentes):
    """Convierte solo título, autor y año verificables. No reproduce texto del libro."""
    key = doc.get("key", "")
    match = re.fullmatch(r"(?:/works/)?(OL\d+W)", key) if isinstance(key, str) else None
    if not match:
        return None
    nombre_id = match.group(1)
    identificador = f"mv_a1_libro_{nombre_id.lower()}"
    if identificador in existentes:
        return None
    titulo = limpia(doc.get("title"), 52)
    autores = doc.get("author_name", [])
    autor = limpia(autores[0], 52) if isinstance(autores, list) and autores else ""
    anio = doc.get("first_publish_year")
    if not titulo or not autor or type(anio) is not int or not (1600 <= anio <= dt.date.today().year):
        return None
    # No traducimos ni inventamos contenido del libro a partir del título.
    return {
        "id": identificador, "nivel": "A1", "categoria": "Libros",
        "titulo": f"A Book: {titulo}", "subtitulo": "Conoce un libro real a través de su ficha",
        "fuente": "Open Library · Datos bibliográficos",
        "url": f"https://openlibrary.org/works/{nombre_id}",
        "tipo": "Adaptación A1 de metadatos: título, autor y primera publicación. Revisión pendiente.",
        "lectura": [
            f'The book is called "{titulo}".',
            f"The author is {autor}.",
            f"The book was first published in {anio}.",
            "Open Library has information about this book."
        ],
        "vocabulario": [
            {"en": "book", "es": "libro"}, {"en": "author", "es": "autor"},
            {"en": "title", "es": "título"}, {"en": "published", "es": "publicado"},
            {"en": "library", "es": "biblioteca"}
        ],
        "preguntas": [
            {"texto": "Who is the author?", "opciones": ["A teacher", autor, "A driver"], "correcta": 1,
             "explicacion": f"La ficha de Open Library indica que el autor es {autor}."},
            {"texto": "When was this book first published?", "opciones": [str(anio), "Today", "Yesterday"], "correcta": 0,
             "explicacion": f"La fecha de primera publicación registrada es {anio}."},
            {"texto": "Where can you find information about the book?", "opciones": ["At the airport", "On a bus", "In Open Library"], "correcta": 2,
             "explicacion": "El texto dice que Open Library tiene información sobre el libro."}
        ]
    }


def terremoto_desde_datos(feature, existentes):
    """Usa eventos revisados. Es una ficha educativa, no un aviso de emergencias."""
    if not isinstance(feature, dict):
        return None
    event_id = feature.get("id")
    if not isinstance(event_id, str) or not re.fullmatch(r"[a-z0-9]{5,26}", event_id):
        return None
    identificador = f"mv_a1_usgs_{event_id}"
    if identificador in existentes:
        return None
    p = feature.get("properties", {})
    if not isinstance(p, dict) or p.get("type") != "earthquake" or p.get("status") != "reviewed":
        return None
    magnitud = p.get("mag")
    fecha_ms = p.get("time")
    lugar = limpia(p.get("place"), 78)
    if type(magnitud) not in (float, int) or not 4.5 <= magnitud <= 5.8:
        return None
    if type(fecha_ms) is not int or not lugar or p.get("tsunami") not in (None, 0):
        return None
    fecha = dt.datetime.fromtimestamp(fecha_ms / 1000, dt.timezone.utc).date()
    if not (dt.date.today() - dt.timedelta(days=9) <= fecha <= dt.date.today()):
        return None
    fuente_url = p.get("url", "")
    parsed = urllib.parse.urlparse(fuente_url)
    if parsed.scheme != "https" or parsed.hostname != "earthquake.usgs.gov":
        return None
    fecha_en = fecha.strftime("%d %B %Y")
    numero = f"{magnitud:.1f}"
    return {
        "id": identificador, "nivel": "A1", "categoria": "Geografía",
        "titulo": f"Earthquake Report: {fecha.isoformat()}",
        "subtitulo": "Un registro real del USGS",
        "fuente": "U.S. Geological Survey · Earthquake Hazards Program",
        "url": fuente_url,
        "tipo": "Resumen educativo basado en un registro USGS. No es un aviso de seguridad; datos sujetos a revisión.",
        "lectura": [
            "The USGS reports an earthquake.",
            f"The date is {fecha_en} (UTC).",
            f'The USGS lists this location: "{lugar}".',
            f"The earthquake had a magnitude of {numero}."
        ],
        "vocabulario": [
            {"en": "earthquake", "es": "terremoto"}, {"en": "date", "es": "fecha"},
            {"en": "location", "es": "ubicación"}, {"en": "report", "es": "informe"},
            {"en": "magnitude", "es": "magnitud"}
        ],
        "preguntas": [
            {"texto": "What does the USGS report?", "opciones": ["A museum", "A new book", "An earthquake"], "correcta": 2,
             "explicacion": "USGS informa de un terremoto."},
            {"texto": "What is the magnitude?", "opciones": [numero, "100", "0"], "correcta": 0,
             "explicacion": f"El registro indica magnitud {numero}."},
            {"texto": "Which date appears in the report?", "opciones": ["1 January 2000", fecha_en, "No date"], "correcta": 1,
             "explicacion": f"El registro presenta la fecha {fecha_en} (UTC)."}
        ]
    }


def buscar_libros(existentes, hoy):
    start = hoy.isocalendar().week % len(ASUNTOS_LIBROS)
    for n in range(2):
        asunto = ASUNTOS_LIBROS[(start + n) % len(ASUNTOS_LIBROS)]
        q = urllib.parse.urlencode({"q": f"subject:{asunto}",
                                    "fields": "key,title,author_name,first_publish_year",
                                    "limit": 30})
        data = json.loads(get(f"https://openlibrary.org/search.json?{q}"))
        for doc in data.get("docs", []):
            candidate = libro_desde_metadatos(doc, existentes)
            if candidate:
                return candidate, {"fuente": "Open Library", "tema": asunto,
                                   "datos": {k: doc.get(k) for k in ("key", "title", "author_name", "first_publish_year")},
                                   "url_consulta": f"https://openlibrary.org/search.json?{q}"}
    return None, None


def buscar_usgs(existentes, hoy):
    data = json.loads(get(USGS))
    for feature in data.get("features", [])[:70]:
        candidate = terremoto_desde_datos(feature, existentes)
        if candidate:
            p = feature["properties"]
            return candidate, {"fuente": "USGS", "id": feature.get("id"),
                               "magnitud": p.get("mag"), "lugar": p.get("place"),
                               "fecha_ms": p.get("time"), "url_consulta": USGS}
    return None, None


def buscar_met(existentes, hoy):
    start = hoy.isocalendar().week % len(MET_TEMAS)
    for n in range(2):
        tema = MET_TEMAS[(start + n) % len(MET_TEMAS)]
        q = urllib.parse.urlencode({"q": tema, "hasImages": "true", "isHighlight": "true"})
        hits = json.loads(get(f"{MET_API}/v1.1/search?{q}")).get("objectIDs") or []
        for number in hits[:15]:
            if f"mv_a1_met_{number}" in existentes:
                continue
            try:
                obj = json.loads(get(f"{MET_API}/v1/objects/{number}"))
            except (ValueError, OSError, TimeoutError):
                continue
            candidate = met_adaptar(obj)
            if candidate:
                return candidate, {"fuente": "The Met", "id": number,
                                   "titulo": obj.get("title"), "artista": obj.get("artistDisplayName"),
                                   "fecha": obj.get("objectDate"),
                                   "url_consulta": f"{MET_API}/v1/objects/{number}"}
    return None, None


def ideas_nasa():
    """Titulares como ideas, no como hechos suficientes para una lección."""
    rss = ET.fromstring(get(NASA_RSS))
    noticias = []
    for item in rss.findall(".//channel/item")[:7]:
        titulo, link = item.findtext("title"), item.findtext("link")
        host = urllib.parse.urlparse(link or "").hostname or ""
        if titulo and link and (host == "nasa.gov" or host.endswith(".nasa.gov")):
            noticias.append({"titulo": titulo[:145], "url": link,
                             "estado": "IDEA: leer el artículo completo y comprobar la información"})
    return {"ideas": noticias}


def elegir_candidata(existentes, ultima_categoria, hoy, buscadores):
    nombres = ("libros", "usgs", "met")
    categorias = {"libros": "Libros", "usgs": "Geografía", "met": "Arte"}
    indice = hoy.isocalendar().week % len(nombres)
    orden = list(nombres[indice:] + nombres[:indice])
    # Evita ofrecer dos veces seguidas el mismo tema, salvo que no haya alternativas.
    orden.sort(key=lambda nombre: categorias[nombre] == ultima_categoria)
    for nombre in orden:
        try:
            candidate, evidencia = buscadores[nombre](existentes, hoy)
            if candidate:
                return candidate, evidencia, nombre
        except (ValueError, OSError, TimeoutError, KeyError, TypeError) as exc:
            print(f"AVISO: {nombre} no disponible esta semana: {exc}")
    return None, None, None


def main():
    hoy = dt.date.today()
    catalogo = json.loads(CATALOGO.read_text(encoding="utf-8"))
    if catalogo.get("version") != 1 or not isinstance(catalogo.get("publicaciones"), list):
        raise ValueError("El catálogo no tiene el formato esperado")
    publicaciones = catalogo["publicaciones"]
    if len(publicaciones) >= LIMITE:
        print("Catálogo al límite; no se eliminan ni sustituyen publicaciones.")
        return
    anteriores = {p["id"] for p in publicaciones}
    ultimo = publicaciones[-1].get("categoria") if publicaciones else ""
    candidata, evidencia, source = elegir_candidata(
        anteriores, ultimo, hoy, {"libros": buscar_libros, "usgs": buscar_usgs, "met": buscar_met})
    if candidata is None:
        print("No se pudo generar ninguna propuesta basada en datos verificables.")
        return
    publicaciones.append(candidata)
    evidencia.update({"id": candidata["id"], "categoria": candidata["categoria"],
                      "estado": "REVISION HUMANA OBLIGATORIA; NO ES PUBLICACIÓN",
                      "lista_verificacion": ["Fuente original", "Datos exactos", "A1 natural",
                                              "Preguntas con una respuesta inequívoca", "Permisos"]})
    carpeta = Path("borradores")
    carpeta.mkdir(exist_ok=True)
    # NASA no bloquea la publicación si su feed está temporalmente caído.
    try:
        rss = ideas_nasa()
        if rss["ideas"]:
            (carpeta / "ideas_nasa.json").write_text(
                json.dumps(rss, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (ValueError, OSError, TimeoutError, ET.ParseError) as exc:
        print("Aviso: NASA solo ideas no disponible:", exc)
    (carpeta / f'evidencia_{candidata["id"]}.json').write_text(
        json.dumps(evidencia, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    CATALOGO.write_text(json.dumps(catalogo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Propuesta preparada: {candidata['id']} ({source}). Requiere revisión humana.")


if __name__ == "__main__":
    main()
