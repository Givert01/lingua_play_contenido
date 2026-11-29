"""Pruebas offline para la calidad A1 y la estructura del contenido 5.9."""
import datetime as dt
import pathlib
import sys
import unittest

SCRIPTS = pathlib.Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from contenido_5_9 import extender_libro, extender_arte, extender_usgs


def validar_estructura(publicacion, min_lineas=7):
    assert 7 <= len(publicacion["lectura"]) <= 12
    assert len(publicacion["preguntas"]) == 5
    assert len(publicacion["vocabulario"]) >= 5
    for q in publicacion["preguntas"]:
        assert len(q["opciones"]) == len(set(q["opciones"]))
        assert type(q["correcta"]) is int and 0 <= q["correcta"] < len(q["opciones"])
        assert q["explicacion"]


class ContenidoEditorial59Tests(unittest.TestCase):
    def libro_base(self):
        return {"id": "mv_a1_libro_ol100w", "nivel": "A1", "categoria": "Libros",
                "url": "https://openlibrary.org/works/OL100W"}

    def test_libro_dos_autores_y_preguntas(self):
        doc = {"title": "Shapes in the Sky", "author_name": ["Josepha Sherman", "Omarr Wesley"],
               "first_publish_year": 2003}
        result = extender_libro(self.libro_base(), doc)
        validar_estructura(result)
        self.assertIn("Josepha Sherman and Omarr Wesley", "\n".join(result["lectura"]))
        self.assertIn("Who is named", result["preguntas"][0]["texto"])
        self.assertEqual(result["preguntas"][2]["opciones"][1], "2003")

    def test_libro_un_autor_gramatica(self):
        doc = {"title": "A Book About Birds", "author_name": ["Jane Doe"],
               "first_publish_year": 2019}
        result = extender_libro(self.libro_base(), doc)
        validar_estructura(result)
        self.assertIn("The author is Jane Doe.", result["lectura"])
        self.assertIn("The book was first published in 2019.",
                      result["preguntas"][3]["opciones"])

    def test_libro_varios_autores_no_omite_sin_indicar(self):
        doc = {"title": "Many Stories",
               "author_name": ["Author A", "Author B", "Author C"],
               "first_publish_year": 1998}
        result = extender_libro(self.libro_base(), doc)
        validar_estructura(result)
        self.assertTrue(any("Two authors listed are" in s for s in result["lectura"]))

    def arte_base(self):
        return {"id": "mv_a1_met_1", "nivel": "A1", "categoria": "Arte",
                "url": "https://www.metmuseum.org/art/collection/search/1"}

    def test_arte_material_y_fecha(self):
        obj = {"title": "Irises", "artistDisplayName": "Vincent van Gogh",
               "objectDate": "1890", "medium": "Oil on canvas"}
        result = extender_arte(self.arte_base(), obj)
        validar_estructura(result)
        self.assertIn("The museum record gives the year 1890.", result["lectura"])
        self.assertTrue(any("oil on canvas" in x.lower() for x in result["lectura"]))
        self.assertEqual(result["preguntas"][2]["opciones"][1], "Oil paint on canvas")

    def test_arte_material_desconocido_no_inventa(self):
        obj = {"title": "Landscape", "artistDisplayName": "Artist One",
               "objectDate": "ca. 1880", "medium": "Mixed materials"}
        result = extender_arte(self.arte_base(), obj)
        validar_estructura(result)
        self.assertFalse(any("year 1880" in x for x in result["lectura"]))
        self.assertIn("Where can you read more", result["preguntas"][2]["texto"])

    def usgs_base(self):
        return {"id": "mv_a1_usgs_fake", "nivel": "A1", "categoria": "Geografía",
                "url": "https://earthquake.usgs.gov/earthquakes/eventpage/fake"}

    def usgs_feature(self, depth):
        return {"properties": {"time": int(dt.datetime(2026, 11, 28,
                                     tzinfo=dt.timezone.utc).timestamp() * 1000),
                               "place": "20 km S of Test City", "mag": 5.1},
                "geometry": {"coordinates": [-100.0, 20.0, depth]}}

    def test_usgs_con_profundidad(self):
        result = extender_usgs(self.usgs_base(), self.usgs_feature(12.5))
        validar_estructura(result)
        self.assertIn("The reported depth is about 12.5 kilometers.", result["lectura"])
        self.assertIn("NO es un aviso", result["tipo"])
        self.assertEqual(result["preguntas"][1]["opciones"][1], "5.1")

    def test_usgs_sin_profundidad_valida(self):
        result = extender_usgs(self.usgs_base(), self.usgs_feature(-5))
        validar_estructura(result)
        self.assertFalse(any("reported depth" in s for s in result["lectura"]))

    def test_sin_fuente_no_crea_contenido(self):
        self.assertIsNone(extender_libro(None, {}))
        self.assertIsNone(extender_arte(None, {}))
        self.assertIsNone(extender_usgs(None, {}))


if __name__ == "__main__":
    unittest.main()
