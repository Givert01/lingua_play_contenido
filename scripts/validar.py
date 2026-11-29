#!/usr/bin/env python3
"""Validador de catálogos compatible con Lingua Play 5.6. Sin dependencias."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

def validar(ruta):
    data = Path(ruta).read_bytes()
    assert len(data) <= 700000, "El catálogo supera 700 KB."
    root = json.loads(data)
    assert root.get("version") == 1 and isinstance(root.get("publicaciones"), list), "Se requiere version=1 y publicaciones."
    publicaciones = root["publicaciones"]
    assert 0 < len(publicaciones) <= 70, "La app acepta entre 1 y 70 publicaciones."
    vistos = set()
    for p in publicaciones:
        id_ = p.get("id")
        assert isinstance(id_, str) and re.fullmatch(r"[a-zA-Z0-9_-]{6,64}", id_), "ID no válido."
        assert id_ not in vistos, f"ID duplicado: {id_}"
        vistos.add(id_)
        assert p.get("nivel") in ("A1", "A2", "B1", "B2", "C1", "C2"), f"Nivel inválido: {id_}"
        for campo in ("categoria", "titulo", "subtitulo", "fuente", "url"):
            assert isinstance(p.get(campo), str) and 0 < len(p[campo].strip()) <= 300, f"{id_}: falta {campo}"
        url = urlparse(p["url"])
        assert url.scheme == "https" and url.hostname and url.username is None and not url.fragment, f"Enlace inválido: {id_}"
        frases = p.get("lectura")
        assert isinstance(frases, list) and 1 <= len(frases) <= 12 and all(
            isinstance(x, str) and 0 < len(x.strip()) < 1300 for x in frases
        ), f"Lectura inválida: {id_}"
        palabras = p.get("vocabulario")
        assert isinstance(palabras, list) and 1 <= len(palabras) <= 25, f"Vocabulario inválido: {id_}"
        for v in palabras:
            assert isinstance(v, dict) and isinstance(v.get("en"), str) and bool(v["en"]) and isinstance(v.get("es"), str) and bool(v["es"]), f"Palabra inválida: {id_}"
        preguntas = p.get("preguntas")
        assert isinstance(preguntas, list) and 1 <= len(preguntas) <= 15, f"Preguntas inválidas: {id_}"
        for q in preguntas:
            assert isinstance(q, dict) and isinstance(q.get("texto"), str) and bool(q["texto"]), f"Pregunta vacía: {id_}"
            assert isinstance(q.get("explicacion"), str) and bool(q["explicacion"]), f"Explicación vacía: {id_}"
            opciones = q.get("opciones")
            assert isinstance(opciones, list) and 2 <= len(opciones) <= 5 and all(
                isinstance(x, str) and bool(x) for x in opciones
            ), f"Opciones inválidas: {id_}"
            correcta = q.get("correcta")
            assert type(correcta) is int and 0 <= correcta < len(opciones), f"Índice correcto inválido: {id_}"
    print(f"OK: {len(publicaciones)} publicaciones compatibles con Mundo Vivo 5.6")

if __name__ == "__main__":
    try:
        validar(sys.argv[1] if len(sys.argv) > 1 else "catalogo_ejemplo.json")
    except Exception as exc:
        print(f"Error de validación: {exc}", file=sys.stderr)
        sys.exit(1)
