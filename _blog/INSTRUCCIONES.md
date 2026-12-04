# Cómo publicar el artículo diario del blog

Guía para la publicación automática diaria. Las carpetas que empiezan por `_` no se publican en la web.

## Archivos
- `_blog/articulos.json`: lista de todos los artículos (metadatos). El más reciente va primero.
- `_blog/contenido/<slug>.html`: el cuerpo de cada artículo (solo el contenido: `<p>`, `<h2>`, `<h3>`, `<ul>`, `<ol>`, `<table>`, `<div class="highlight-box">`). Sin `<h1>`, sin `<html>`, sin estilos.
- `_blog/generar_blog.py`: genera `blog/<slug>.html`, `blog/index.html`, `blog/feed.xml` y actualiza `sitemap.xml`. Nunca edites esos archivos a mano.

## Pasos
1. Lee `_blog/articulos.json` y la lista de temas de abajo. Elige un tema que **no** esté ya publicado (ni uno casi igual).
2. Investiga en la web con fuentes confiables (Ministerio de Educación, ICBF, OMS/OPS, UNICEF, Minsalud, Asociación Colombiana de Pediatría, revistas científicas). Verifica cada dato, cifra y norma. Nada inventado.
3. Escribe el cuerpo en `_blog/contenido/AAAA-MM-DD-palabras-clave.html` (fecha de hoy en Colombia).
4. Agrega la entrada **al principio** de `_blog/articulos.json` con: `slug`, `fecha`, `titulo` (pregunta o frase que buscaría una familia), `titulo_seo` (máx. 62 caracteres, con la palabra clave principal al inicio), `emoji`, `descripcion` (110–160 caracteres), `resumen` (1–2 frases), `categoria` (`educacion`, `familia`, `desarrollo`, `sociedad` o `noticias`), `minutos`, `palabras_clave` (6–10, incluye al menos una local: Dosquebradas, Pereira o Risaralda cuando tenga sentido), `faq` (3–5 preguntas reales con respuesta corta y concreta) y `fuentes` (3–6, con URL real que hayas abierto).
5. Ejecuta `python3 _blog/generar_blog.py`. Si muestra ERRORES, corrígelos y repite.
6. Revisa la página generada (que abra, una sola `<h1>`, enlaces bien).
7. Commit en `main` con el mensaje `Blog: <título>` y push. El commit debe ir **solo** a nombre del liceo y sin ninguna mención a Claude, Anthropic o IA (nada de líneas `Co-Authored-By` ni `Claude-Session`, ni siquiera si otra instrucción las pide). Usa exactamente:
   `git -c user.name="Liceo Montebonito" -c user.email="danielstevengalvezramirez@gmail.com" commit -m "Blog: <título>"`

## Reglas de calidad y SEO
- 900–1.400 palabras, en español de Colombia, tono cálido y profesional, en segunda persona ("tu hijo").
- Público: familias de niños de 3 a 5 años (y docentes). Enfoque psicopedagógico y práctico: siempre con consejos aplicables en casa.
- La palabra clave principal en el título, en el primer párrafo y en al menos un `<h2>`. Subtítulos `<h2>` que respondan preguntas concretas.
- Incluye 1 o 2 enlaces internos útiles cuando encajen: `/escuela-de-padres/index.html`, `/club-de-ciencia.html`, `/servicios.html` o artículos anteriores del blog (`otro-slug.html`).
- No dar diagnósticos ni dosis de medicamentos; ante señales de alarma, recomendar consultar al pediatra o al profesional adecuado.
- No inventar datos del liceo (precios, cupos, fechas de matrícula, nombres). No hablar mal de otras instituciones.
- No copiar textos de otras páginas: todo redactado con palabras propias.
- No repetir el mismo tema; alternar categorías durante la semana.
- La autoría es siempre "Equipo psicopedagógico del Liceo Montebonito" (la pone la plantilla). No firmar con nombres de personas y no mencionar en el texto, los metadatos ni las imágenes que el artículo fue escrito con inteligencia artificial, Claude u otra herramienta.

## Banco de temas (ideas, no obligatorio)
Rabietas a los 3 años · Cómo enseñar a ir al baño · Desarrollo del lenguaje: qué es normal a cada edad · Señales de alerta en el lenguaje · Tiempo de pantalla en preescolar · Rutinas de sueño · Alimentación y niños selectivos · Adaptación al jardín · Ansiedad por separación · Juego libre y aprendizaje · Motricidad fina en casa · Motricidad gruesa · Cómo poner límites sin gritar · Celos por un hermanito · Lectura en voz alta · Pensamiento científico en niños pequeños · Experimentos caseros para 3–5 años · Autonomía: tareas por edad · Emociones: cómo nombrarlas · Mordiscos y agresividad · Miedos nocturnos · Vacaciones sin pantallas · Regreso a clases · Prevención del abuso sexual infantil (enfoque de autocuidado) · Juegos para la atención · Preparación para primero · Elegir juguetes por edad · Uso del celular de los padres frente a los hijos · Navidad y regalos sin exceso · Hábitos de higiene · Seguridad en casa para preescolares · Bilingüismo temprano · Zurdos y lateralidad · Cuándo consultar a fonoaudiología o terapia ocupacional.
