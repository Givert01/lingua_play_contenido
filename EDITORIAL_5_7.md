# Lingua Play 5.7 · Motor editorial de Mundo Vivo

La app Android 5.6 sigue funcionando sin cambios. Esta actualización solo agrega herramientas al repositorio de contenidos.

## Qué hace
- Los lunes a las 15:17 UTC, o manualmente en Actions → **Mundo Vivo - propuestas semanales** → Run workflow, intenta identificar una obra pública en The Met.
- Construye un borrador A1 de vocabulario, lectura y tres preguntas con datos de la API oficial.
- Recoge titulares NASA únicamente como ideas editoriales, nunca como lecturas ya verificadas.
- Valida el archivo con `scripts/validar.py`.
- Abre un **Pull Request** que debes revisar y fusionar manualmente. No actualiza `main` por sí solo.

## Comprobar antes de activarlo
En Settings → Actions → General habilita las acciones y la opción de que GitHub Actions pueda crear pull requests. El repositorio necesita permiso de escritura de contents y pull-requests. Si está desactivada, verás una ejecución fallida y **el catálogo seguirá intacto**.

## Revisión editorial
Abrir la ficha de la obra y confirmar el título, la autoría, la fecha, los permisos y la adecuación A1. Validar que las tres preguntas sean inequívocas. Fusionar el PR solo si todo es correcto.

## Cómo llega a la aplicación
Al fusionar en `main`, se actualiza `catalogo_ejemplo.json` sin cambiar su URL RAW. En Flutter abre **Mundo → Buscar novedades**. Las lecturas antiguas y sus resultados permanecen guardados.

## Límites
- La app 5.6 tiene un tope de 70 publicaciones y 700 KB; **nunca elimines las anteriores automáticamente**.
- La programación de Actions no garantiza ejecución puntual ni una propuesta todas las semanas.
- Por ahora el contenido generado es sencillo y puede resultar repetitivo. Es un primer piloto de generación editorial, no una IA redactora general.
- No se publican automáticamente noticias NASA porque su titular no basta para adaptar el contenido con fidelidad.
- GitHub Actions crea una rama distinta (`editorial/mundo-vivo-semanal`) solo cuando detecta cambios.
- Para probar localmente, ejecuta `python scripts/validar.py catalogo_ejemplo.json`.
