"""Pruebas sin internet de los transformadores y la selección editorial 5.8."""
import datetime as dt
import importlib.util
import pathlib
import sys
import types
import unittest

DIR = pathlib.Path(__file__).resolve().parents[1]
# Stub mínimo: los tests no descargan contenido externo.
if "proponer" not in sys.modules:
    anterior = types.ModuleType("proponer")
    anterior.API = "https://collectionapi.metmuseum.org/public/collection"
    anterior.RSS = "https://www.nasa.gov/news-release/feed/"
    anterior.TEMAS = ("flowers", "sea")
    anterior.adaptar = lambda obj: None
    anterior.get = lambda url: (_ for _ in ()).throw(AssertionError("No se debe acceder a internet"))
    sys.modules["proponer"] = anterior
spec = importlib.util.spec_from_file_location("proponer_5_8", DIR / "scripts/proponer_5_8.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class TestPropuestas(unittest.TestCase):
    def test_libro_y_formato(self):
        book = mod.libro_desde_metadatos({
            "key": "/works/OL123456W", "title": "A Day at Sea",
            "author_name": ["Jane Smith"], "first_publish_year": 2012
        }, set())
        self.assertEqual(book["id"], "mv_a1_libro_ol123456w")
        self.assertEqual(book["categoria"], "Libros")
        self.assertEqual(book["preguntas"][1]["opciones"][0], "2012")
        self.assertEqual(book["url"], "https://openlibrary.org/works/OL123456W")
        self.assertIsNone(mod.libro_desde_metadatos({
            "key": "/works/OL123456W", "title": "A Day at Sea", "author_name": ["Jane Smith"],
            "first_publish_year": 2012}, {book["id"]}))

    def test_libro_incompleto_no_se_publica(self):
        self.assertIsNone(mod.libro_desde_metadatos({"key":"/works/OL33W", "title":"Forest"}, set()))
        self.assertIsNone(mod.libro_desde_metadatos({"key":"/works/OL33W", "title":"Forest", "author_name":["Unknown"], "first_publish_year": "2000"}, set()))

    def evento(self):
        ts = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
        return {"id":"us987xyz", "properties": {"type":"earthquake", "status":"reviewed",
                "mag":5.2, "time":ts, "place":"16 km S of Test Bay, Country",
                "url":"https://earthquake.usgs.gov/earthquakes/eventpage/us987xyz", "tsunami":0}}

    def test_usgs_revisado(self):
        report = mod.terremoto_desde_datos(self.evento(), set())
        self.assertEqual(report["id"], "mv_a1_usgs_us987xyz")
        self.assertEqual(report["categoria"], "Geografía")
        self.assertEqual(len(report["preguntas"]), 3)
        self.assertEqual(report["preguntas"][1]["opciones"][0], "5.2")
        self.assertIsNone(mod.terremoto_desde_datos(self.evento(), {report["id"]}))

    def test_usgs_pendiente_no(self):
        f = self.evento()
        f["properties"]["status"] = "automatic"
        self.assertIsNone(mod.terremoto_desde_datos(f, set()))

    def test_orden_prioriza_variedad(self):
        llamadas = []
        def fuente(nombre, cat):
            def f(ids, hoy):
                llamadas.append(nombre)
                return {"id": nombre, "categoria": cat}, {"fuente":nombre}
            return f
        buscar = {"libros": fuente("libros", "Libros"),
                  "usgs": fuente("usgs", "Geografía"),
                  "met": fuente("met", "Arte")}
        value, evidence, name = mod.elegir_candidata(set(), "Libros", dt.date(2026,11,28), buscar)
        self.assertNotEqual(name, "libros")
        self.assertEqual(value["categoria"], "Geografía")

    def test_fuente_caida_fallback(self):
        def error(ids, hoy):
            raise OSError("Servicio no disponible")
        def ok(ids, hoy):
            return {"id":"ok", "categoria":"Arte"}, {"fuente":"met"}
        x = mod.elegir_candidata(set(), "", dt.date(2026, 11, 28),
                                {"libros": error, "usgs": error, "met": ok})
        self.assertEqual(x[0]["id"], "ok")


if __name__ == "__main__":
    unittest.main()
