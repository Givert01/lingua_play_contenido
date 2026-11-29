#!/usr/bin/env python3
"""Genera un borrador A1 de una obra CC0 del Met; NASA RSS solo ideas.
Nunca publica directamente: GitHub Actions prepara una propuesta para revisión.
"""
import datetime as dt
import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

API = "https://collectionapi.metmuseum.org/public/collection"
RSS = "https://www.nasa.gov/news-release/feed/"
TEMAS = ("flowers", "birds", "garden", "trees", "sea", "city", "mountain", "fruit")

def get(url):
    assert url.startswith("https://")
    request = urllib.request.Request(url, headers={"User-Agent":"LinguaPlayEducationalEditorial/0.1"})
    with urllib.request.urlopen(request, timeout=18) as response:
        data = response.read(2_000_001)
    if len(data) > 2_000_000:
        raise ValueError("Respuesta demasiado grande")
    return data.decode("utf-8")

def simple(value, max_len=55):
    if not isinstance(value, str):
        return ""
    value = re.sub(r"\s+", " ", value).strip()
    return value if 2 <= len(value) <= max_len and not any(x in value for x in '<>{}') else ""

def adaptar(obj):
    if obj.get("isPublicDomain") is not True or obj.get("objectName") != "Painting":
        return None
    if obj.get("artistPrefix") or obj.get("artistSuffix"):
        return None
    titulo, artista = simple(obj.get("title")), simple(obj.get("artistDisplayName"))
    number = obj.get("objectID")
    if not titulo or not artista or type(number) is not int or number <= 0:
        return None
    frase = ['The Met is a museum in New York City.',
             f'The Met has a painting called "{titulo}" in its collection.',
             f'The artist is {artista}.']
    year = simple(obj.get("objectDate"), 15)
    frase.append(f'The painting was made in {year}.' if re.fullmatch(r'1[0-9]{3}|20[0-2][0-9]', year)
                 else 'You can read about the painting on the museum website.')
    return {
        "id": f"mv_a1_met_{number}", "nivel": "A1", "categoria": "Arte",
        "titulo": f"Art at The Met: {titulo}", "subtitulo": "Una obra real de un museo",
        "fuente": "The Metropolitan Museum of Art · Open Access",
        "url": f"https://www.metmuseum.org/art/collection/search/{number}",
        "tipo": "Adaptación A1 de metadatos de obra CC0. Revisar antes de publicar.",
        "lectura": frase,
        "vocabulario": [
            {"en":"museum","es":"museo"},{"en":"painting","es":"cuadro"},
            {"en":"artist","es":"artista"},{"en":"collection","es":"colección"},
            {"en":"called","es":"llamado"}],
        "preguntas": [
            {"texto":"What kind of artwork is this?","opciones":["A song","A painting","A movie"],
             "correcta":1,"explicacion":"The Met identifica la obra como pintura."},
            {"texto":"Who is the artist?","opciones":[artista,"A teacher","A singer"],
             "correcta":0,"explicacion":f"El artista registrado es {artista}."},
            {"texto":"What is the name of the painting?","opciones":["A School Day","A Blue Bus",titulo],
             "correcta":2,"explicacion":f"El título registrado es {titulo}."}
        ]
    }

def main():
    path = Path("catalogo_ejemplo.json")
    catalog = json.loads(path.read_text(encoding="utf-8"))
    assert catalog["version"] == 1
    prior = {item["id"] for item in catalog["publicaciones"]}
    if len(prior) >= 70:
        print("Catálogo al límite: no se elimina nada."); return
    start = dt.date.today().isocalendar().week % len(TEMAS)
    result = None
    evidence = None
    for i in range(2):
        tema = TEMAS[(start+i) % len(TEMAS)]
        query = urllib.parse.urlencode({"q":tema,"hasImages":"true","isHighlight":"true"})
        try:
            hits = json.loads(get(f"{API}/v1.1/search?{query}")).get("objectIDs") or []
        except Exception as err:
            print("Aviso: búsqueda no disponible:", err)
            continue
        for number in hits[:15]:
            if f"mv_a1_met_{number}" in prior:
                continue
            try:
                obj = json.loads(get(f"{API}/v1/objects/{number}"))
                candidate = adaptar(obj)
            except Exception as err:
                print("Aviso: objeto no disponible:", err)
                continue
            if candidate:
                result, evidence = candidate, {
                    "registro_met":number, "titulo":obj.get("title"),
                    "artista":obj.get("artistDisplayName"),"fecha":obj.get("objectDate"),
                    "url_api":f"{API}/v1/objects/{number}",
                    "revision":"PENDIENTE: comprobar datos, A1, respuestas y permisos"}
                break
        if result:
            break
    if result:
        catalog["publicaciones"].append(result)
        path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        Path("borradores").mkdir(exist_ok=True)
        Path(f'borradores/evidencia_{result["id"]}.json').write_text(
            json.dumps(evidence,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print("Creada propuesta:",result["id"])
    else:
        print("No se encontró una obra elegible esta semana.")
    try:
        rss = ET.fromstring(get(RSS))
        noticias = []
        for item in rss.findall(".//channel/item")[:6]:
            titulo, enlace = item.findtext("title"), item.findtext("link")
            host = urllib.parse.urlparse(enlace or "").hostname or ""
            if titulo and enlace and (host=="nasa.gov" or host.endswith(".nasa.gov")):
                noticias.append({"titulo":titulo[:150],"url":enlace,
                                 "estado":"SOLO IDEA: verificar artículo completo antes de adaptar"})
        if noticias:
            Path("borradores").mkdir(exist_ok=True)
            Path("borradores/ideas_nasa.json").write_text(
                json.dumps({"ideas":noticias},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    except Exception as err:
        print("Aviso: RSS NASA no disponible:",err)
    print("Ninguna publicación se hace visible hasta fusionar la propuesta.")

if __name__ == "__main__":
    main()
