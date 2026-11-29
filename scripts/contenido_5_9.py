"""Lingua Play 5.9: enriquecimiento de lecciones A1 basado en hechos verificables.

Mantiene exactamente el esquema que acepta la app 5.6.
No afirma conocer el argumento de un libro, la imagen de una obra o
consecuencias de un terremoto sin evidencia de la fuente.
"""
import datetime as dt
import re


def pregunta(texto, opciones, correcta, explicacion):
    assert len(opciones) == len(set(opciones)), "Opciones repetidas"
    assert 0 <= correcta < len(opciones)
    return {"texto": texto, "opciones": opciones, "correcta": correcta,
            "explicacion": explicacion}


def extender_libro(publicacion, doc):
    """Solo título, autores y año que constan en el registro bibliográfico."""
    if publicacion is None:
        return None
    titulo = doc["title"].strip()
    anio = doc["first_publish_year"]
    autores = []
    for a in doc.get("author_name", []):
        if isinstance(a, str):
            a = re.sub(r"\s+", " ", a).strip()
            if 2 <= len(a) <= 52 and not any(c in a for c in '<>{}') and a not in autores:
                autores.append(a)
    if not autores:
        return None
    principal = autores[0]
    if len(autores) == 1:
        autores_linea = f"The author is {principal}."
        detalle = "The word author means a person who writes a book."
        frase_autores = "The author is"
    elif len(autores) == 2:
        autores_linea = f"The authors are {autores[0]} and {autores[1]}."
        detalle = "Authors are people who write books."
        frase_autores = "The authors are"
    else:
        autores_linea = f"Two authors listed are {autores[0]} and {autores[1]}."
        detalle = "A book can have more than one author."
        frase_autores = "Two authors listed are"

    base = dict(publicacion)
    base["tipo"] = "Lectura A1 original a partir de metadatos bibliográficos; requiere revisión editorial."
    base["lectura"] = [
        "Open Library has information about a real book.",
        f'The title is "{titulo}".',
        "A title is the name of a book.",
        autores_linea,
        detalle,
        f"The book was first published in {anio}.",
        "First published means the year a book first appeared.",
        "The title, author names and year help us identify the book."
    ]
    base["vocabulario"] = [
        {"en": "book", "es": "libro"},
        {"en": "title", "es": "título"},
        {"en": "author", "es": "autor"},
        {"en": "first published", "es": "publicado por primera vez"},
        {"en": "year", "es": "año"},
        {"en": "information", "es": "información"},
        {"en": "identify", "es": "identificar"}
    ]
    base["preguntas"] = [
        pregunta("Who is named as an author in the text?",
                 ["A bus driver", principal, "A museum"],
                 1, f"El texto incluye a {principal} entre los autores de la ficha."),
        pregunta("What does 'first published' mean?",
                 ["The year a book first appeared", "The price of a book",
                  "The number of pages in a book"],
                 0, "First published se refiere a la primera publicación, no al precio ni a las páginas."),
        pregunta("Which year is given in the text?",
                 [str(anio - 1), str(anio), str(anio + 1)],
                 1, f"La lectura dice que fue publicado por primera vez en {anio}."),
        pregunta("Which sentence uses the past form of 'be' correctly?",
                 [f"The book are first published in {anio}.",
                  f"The book was first published in {anio}.",
                  f"The book am first published in {anio}."],
                 1, "Was es el pasado de is cuando el sujeto es singular, como the book."),
        pregunta("What is the main purpose of this text?",
                 ["To describe the whole plot of the book",
                  "To list a restaurant menu",
                  "To give basic facts about a book"],
                 2, "Se presentan título, autores y año, pero no se explica el argumento del libro.")
    ]
    return base


def extender_arte(publicacion, obj):
    """Se apoya en los campos de ficha; no inventa qué aparece pintado."""
    if publicacion is None:
        return None
    titulo = obj.get("title", "").strip()
    artista = obj.get("artistDisplayName", "").strip()
    fecha = obj.get("objectDate", "")
    if not titulo or not artista:
        return None
    anio = fecha if isinstance(fecha, str) and re.fullmatch(r"(?:1[0-9]{3}|20[0-2][0-9])", fecha) else None
    medio = (obj.get("medium") or "").strip().lower()
    materiales = {
        "oil on canvas": ("The museum describes the medium as oil on canvas.",
                          "Oil paint on canvas"),
        "oil on wood": ("The museum describes the medium as oil on wood.",
                        "Oil paint on wood"),
        "oil on panel": ("The museum describes the medium as oil on panel.",
                         "Oil paint on a panel"),
        "watercolor on paper": ("The museum describes the medium as watercolor on paper.",
                               "Watercolor on paper")
    }
    medio_sentence = materiales.get(medio)
    base = dict(publicacion)
    base["tipo"] = "Lectura A1 original a partir de ficha de una obra de dominio público; requiere revisión."
    texto = [
        "The Met is a museum in New York City.",
        "It has a collection of works of art.",
        f'One painting is called "{titulo}".',
        f"The artist is {artista}.",
        "An artist is a person who makes art."
    ]
    if anio:
        texto.append(f"The museum record gives the year {anio}.")
    if medio_sentence:
        texto.append(medio_sentence[0])
    texto.extend([
        "A collection is a group of objects or works of art.",
        "The museum website has a record of this painting."
    ])
    base["lectura"] = texto
    base["vocabulario"] = [
        {"en": "museum", "es": "museo"},
        {"en": "painting", "es": "pintura o cuadro"},
        {"en": "artist", "es": "artista"},
        {"en": "collection", "es": "colección"},
        {"en": "called", "es": "llamado"},
        {"en": "work of art", "es": "obra de arte"},
        {"en": "record", "es": "ficha o registro"}
    ]
    detalle_q = (pregunta("Which material is recorded for the painting?",
                          ["A plastic bottle", medio_sentence[1], "A metal chair"],
                          1, f"La ficha del museo indica: {medio}.")
                 if medio_sentence else
                 pregunta("Where can you read more about this painting?",
                          ["On the museum website", "On a bus ticket", "On a food menu"],
                          0, "La lectura menciona que el museo conserva una ficha en su sitio web."))
    base["preguntas"] = [
        pregunta("What is this text mainly about?",
                 ["A painting in a museum", "A flight to a city", "A type of food"],
                 0, "La lectura presenta una pintura y los datos de su ficha."),
        pregunta("Who is the artist?",
                 ["A bus driver", "A scientist", artista],
                 2, f"El artista registrado es {artista}."),
        detalle_q,
        pregunta("What does 'collection' mean in this text?",
                 ["Only one ticket", "A group of works of art", "A type of paint"],
                 1, "En el contexto de un museo, collection es un conjunto de obras u objetos."),
        pregunta("Which sentence correctly uses 'is'?",
                 [f"The artist are {artista}.",
                  f"The artist is {artista}.",
                  f"The artist am {artista}."],
                 1, "The artist es singular, por eso se utiliza is en presente.")
    ]
    return base


def extender_usgs(publicacion, feature):
    """Una ficha de datos revisados. Sin interpretaciones de riesgos o víctimas."""
    if publicacion is None:
        return None
    props = feature["properties"]
    fecha = dt.datetime.fromtimestamp(props["time"]/1000, dt.timezone.utc).date()
    fecha_en = fecha.strftime("%d %B %Y")
    lugar = props["place"].strip()
    mag = f'{props["mag"]:.1f}'
    coords = feature.get("geometry", {}).get("coordinates", [])
    profundidad = (coords[2] if isinstance(coords, list) and len(coords) >= 3
                   and type(coords[2]) in (float, int) and 0 <= coords[2] <= 700 else None)
    base = dict(publicacion)
    base["tipo"] = ("Lectura A1 basada en un evento USGS revisado. Solo para practicar inglés; "
                    "NO es un aviso sísmico ni información de seguridad.")
    texto = [
        "The USGS collects information about earthquakes.",
        "An earthquake is a movement in the ground.",
        "This report is about one earthquake.",
        f"The date in the report is {fecha_en} (UTC).",
        f'The location is listed as "{lugar}".',
        f"The magnitude in the report is {mag}.",
        "Magnitude is a number used to describe the size of an earthquake."
    ]
    if profundidad is not None:
        texto.append(f"The reported depth is about {profundidad:.1f} kilometers.")
    texto.append("The date, place and number come from a USGS record.")
    base["lectura"] = texto
    base["vocabulario"] = [
        {"en": "earthquake", "es": "terremoto"},
        {"en": "report", "es": "informe"},
        {"en": "location", "es": "ubicación"},
        {"en": "date", "es": "fecha"},
        {"en": "magnitude", "es": "magnitud"},
        {"en": "ground", "es": "suelo"},
        {"en": "depth", "es": "profundidad"}
    ]
    base["preguntas"] = [
        pregunta("What is this report about?",
                 ["A book", "An earthquake", "A painting"],
                 1, "El USGS informa sobre un terremoto registrado."),
        pregunta("Which number is the magnitude?",
                 ["100", mag, "0"],
                 1, f"La magnitud indicada en el registro es {mag}."),
        pregunta("What does 'location' tell us?",
                 ["The place of the event", "The name of an artist", "The price of a book"],
                 0, "Location se refiere al lugar, tal como aparece en el informe."),
        pregunta("Which sentence is correct in the simple present?",
                 ["The USGS report an earthquake.",
                  "The USGS are report an earthquake.",
                  "The USGS reports an earthquake."],
                 2, "En esta oración, USGS funciona como sujeto singular y reports lleva -s."),
        pregunta("Why does this text give a date?",
                 ["To show when the earthquake happened",
                  "To show how to paint a picture",
                  "To show a person's birthday"],
                 0, f"La fecha {fecha_en} indica cuándo ocurrió el evento registrado.")
    ]
    return base
