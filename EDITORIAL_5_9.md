# Lingua Play 5.9 · Lecturas con más contenido y preguntas más útiles

## Objetivo

Mejorar la **calidad pedagógica** de Mundo Vivo sin modificar Android Studio, los audios
ni las estadísticas. La app 5.6 sigue recibiendo el mismo JSON del repositorio.

### Cambios visibles en las lecciones NUEVAS

- Pasan de ~4 a **7–9 frases** cortas, cuando la fuente contiene suficientes datos.
- Pasan de 3 a **5 preguntas** por publicación.
- Incluyen comprensión global, datos, vocabulario contextual y una pregunta de
  gramática que se explica **al terminar** el ejercicio.
- Se amplía el vocabulario de apoyo a ~7 elementos, incluyendo expresiones.
- Se evita describir la trama de un libro o los elementos visuales de un cuadro
  sin que aparezcan realmente en los registros de su fuente.
- Se cuida la singularidad/pluralidad de la autoría; en Open Library, el primer
  nombre no siempre es el único autor.
- Las fichas USGS son educativas y **no son alertas oficiales**.

## Fuentes

Se conservan los tres adaptadores: The Metropolitan Museum of Art (arte de dominio
público), Open Library (datos bibliográficos) y USGS (datos sísmicos revisados).
NASA permanece como ideas, no como noticias publicadas automáticamente.

## Cómo utilizarlo

La automatización de GitHub Actions sigue buscando una propuesta cada lunes, o
puedes ejecutar manualmente **Actions → Mundo Vivo - propuestas semanales → Run workflow**.

1. El generador selecciona una publicación que todavía no está en el catálogo.
2. Crea una **propuesta de Pull Request**.
3. En el archivo de evidencia se indica qué datos deben comprobarse.
4. Revisa **todas** las frases, preguntas y explicaciones con la ficha original.
5. Solo después de aprobar y fusionar el PR, Mundo Vivo podrá descargar la nueva
   lectura con **Buscar novedades**.

## Lo que NO se ha implementado

- No se han modificado las seis lecturas ya descargadas por tu aplicación.
- No hay aún un motor lingüístico capaz de redactar textos periodísticos A1 a
  partir de noticias largas; esta versión utiliza plantillas basadas en datos.
- No hay actualización automática de APK ni publicación sin revisión.
- No hay un nuevo panel dedicado a gramática en Flutter: la explicación se
  presenta en la respuesta final, que ya soporta el esquema JSON.
- Esta versión NO demuestra dominio del nivel A1: son ejercicios de práctica.

## Pruebas

Se ejecutarán tanto en las propuestas de modificación del código como
en la automatización semanal:

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
python scripts/validar.py catalogo_ejemplo.json
```

Si el archivo JSON o las preguntas no cumplen el esquema actual, el proceso
debe detenerse antes de abrir una propuesta.

## Límites vigentes

El catálogo de Mundo Vivo 5.6 tiene un límite de **70 publicaciones / 700 KB**.
Esta versión no elimina lecturas antiguas y conserva los IDs usados para
guardar resultados. Para crecer mucho más habrá que introducir paginación.

La programación semanal depende de GitHub Actions y de la disponibilidad de
servicios externos, por lo que no garantiza una publicación cada lunes.
