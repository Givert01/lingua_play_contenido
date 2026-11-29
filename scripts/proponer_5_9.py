#!/usr/bin/env python3
"""Lingua Play 5.9: mejora editorial sobre el selector probado en 5.8.

Elige una única obra/ficha/evento real y enriquece el contenido ANTES
de escribir el catálogo. La publicación sigue requiriendo Pull Request.
"""
import proponer_5_8 as base
from contenido_5_9 import extender_libro, extender_arte, extender_usgs

_original_libro = base.libro_desde_metadatos
_original_usgs = base.terremoto_desde_datos
_original_met = base.met_adaptar
_original_elegir = base.elegir_candidata


def nuevo_libro(doc, existentes):
    return extender_libro(_original_libro(doc, existentes), doc)


def nuevo_usgs(feature, existentes):
    return extender_usgs(_original_usgs(feature, existentes), feature)


def nuevo_met(obj):
    return extender_arte(_original_met(obj), obj)


def nueva_seleccion(existentes, ultima_categoria, hoy, buscadores):
    candidato, evidencia, nombre = _original_elegir(
        existentes, ultima_categoria, hoy, buscadores)
    if candidato is not None and evidencia is not None:
        evidencia["version_editorial"] = "5.9"
        evidencia["revision_pedagogica"] = [
            "Revisar que no se invente información ausente en la ficha.",
            "Comprobar todas las frases A1 y la traducción de vocabulario.",
            "Verificar las 5 preguntas y que las alternativas sean inequívocas.",
            "Comprobar que la explicación gramatical corresponde al ejemplo.",
            "Confirmar licencia, fuente y fecha antes de aprobar."
        ]
    return candidato, evidencia, nombre


base.libro_desde_metadatos = nuevo_libro
base.terremoto_desde_datos = nuevo_usgs
base.met_adaptar = nuevo_met
base.elegir_candidata = nueva_seleccion

if __name__ == "__main__":
    base.main()
