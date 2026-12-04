#!/usr/bin/env python3
"""Generador del blog del Liceo Montebonito.

Lee _blog/articulos.json y _blog/contenido/<slug>.html y genera:
  - blog/<slug>.html        (cada artículo nuevo, con SEO completo)
  - blog/index.html         (listado con enlaces reales y datos estructurados)
  - blog/feed.xml           (RSS)
  - sitemap.xml             (entradas del blog con fecha de modificación)

Uso:  python3 _blog/generar_blog.py
Sale con error si algún artículo no cumple las reglas de SEO.
"""
import html
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "_blog" / "articulos.json"
CONTENIDO = RAIZ / "_blog" / "contenido"
PLANTILLA_INDICE = RAIZ / "_blog" / "plantilla_indice.html"
BLOG = RAIZ / "blog"
SITEMAP = RAIZ / "sitemap.xml"

SITIO = "https://liceomontebonito.com"
NOMBRE = "Liceo Psicopedagógico Montebonito"
LOGO = SITIO + "/logo.png"
WHATSAPP = "573178728659"

CATEGORIAS = {
    "educacion": ("🎓", "Educación"),
    "familia": ("👨‍👩‍👧‍👦", "Familia y crianza"),
    "desarrollo": ("🧠", "Desarrollo infantil"),
    "sociedad": ("🏛️", "Sociedad"),
    "noticias": ("📰", "Noticias"),
}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

e = lambda t: html.escape(str(t), quote=True)


def fecha_larga(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} de {MESES[d.month - 1]}, {d.year}"


def url_articulo(a):
    return f"{SITIO}/blog/{a['slug']}.html"


def validar(arts):
    errores = []
    slugs = set()
    for a in arts:
        s = a.get("slug", "?")
        for campo in ("slug", "fecha", "titulo", "descripcion", "categoria", "resumen", "minutos", "emoji"):
            if not a.get(campo):
                errores.append(f"{s}: falta '{campo}'")
        if s in slugs:
            errores.append(f"{s}: slug repetido")
        slugs.add(s)
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-[a-z0-9-]+", s):
            errores.append(f"{s}: el slug debe ser AAAA-MM-DD-palabras-en-minuscula")
        if a.get("categoria") not in CATEGORIAS:
            errores.append(f"{s}: categoría no válida ({a.get('categoria')})")
        if a.get("existente"):
            continue
        t = a.get("titulo_seo") or a.get("titulo", "")
        if len(t) > 62:
            errores.append(f"{s}: titulo_seo de {len(t)} caracteres (máx. 62)")
        d = a.get("descripcion", "")
        if not 110 <= len(d) <= 160:
            errores.append(f"{s}: descripción de {len(d)} caracteres (debe tener 110-160)")
        cuerpo = CONTENIDO / f"{s}.html"
        if not cuerpo.exists():
            errores.append(f"{s}: falta el archivo {cuerpo.relative_to(RAIZ)}")
        else:
            texto = re.sub(r"<[^>]+>", " ", cuerpo.read_text(encoding="utf-8"))
            palabras = len(texto.split())
            if palabras < 700:
                errores.append(f"{s}: el cuerpo tiene {palabras} palabras (mínimo 700)")
            if "<h1" in cuerpo.read_text(encoding="utf-8"):
                errores.append(f"{s}: el cuerpo no debe tener <h1> (lo pone la plantilla)")
        if len(a.get("faq", [])) < 3:
            errores.append(f"{s}: necesita al menos 3 preguntas frecuentes")
        if not a.get("fuentes"):
            errores.append(f"{s}: necesita fuentes")
    if errores:
        print("ERRORES:\n  - " + "\n  - ".join(errores))
        sys.exit(1)


def jsonld(obj):
    return ('<script type="application/ld+json">\n'
            + json.dumps(obj, ensure_ascii=False, indent=2).replace("</", "<\\/")
            + "\n</script>")


def barra_sitio(activo="blog"):
    enlaces = [("inicio", "/index.html", "Inicio"), ("blog", "/blog/index.html", "Blog"),
               ("matriculas", "/matriculas.html", "Matrículas 2027"),
               ("club", "/club-de-ciencia.html", "Club de Ciencia"),
               ("escuela", "/escuela-de-padres/index.html", "Escuela de Padres"),
               ("contacto", "/contacto.html", "Contacto")]
    nav = "\n".join(
        f'        <a href="{h}"{" class=\"activo\"" if k == activo else ""}>{t}</a>' for k, h, t in enlaces)
    return f"""  <header class="barra-sitio">
    <div class="interior">
      <a class="marca" href="/index.html"><img src="/logo.png" alt="Logo Liceo Montebonito" width="44" height="44">Liceo Montebonito</a>
      <nav aria-label="Menú principal">
{nav}
      </nav>
    </div>
  </header>"""


def relacionados(a, arts):
    otros = [x for x in arts if x["slug"] != a["slug"]]
    otros.sort(key=lambda x: (x["categoria"] != a["categoria"], x["fecha"]), reverse=False)
    misma = [x for x in otros if x["categoria"] == a["categoria"]]
    resto = [x for x in otros if x["categoria"] != a["categoria"]]
    misma.sort(key=lambda x: x["fecha"], reverse=True)
    resto.sort(key=lambda x: x["fecha"], reverse=True)
    return (misma + resto)[:3]


def pagina_articulo(a, arts):
    url = url_articulo(a)
    titulo_seo = a.get("titulo_seo") or a["titulo"]
    title_tag = f"{titulo_seo} | Liceo Montebonito" if len(titulo_seo) <= 42 else titulo_seo
    emoji_cat, nombre_cat = CATEGORIAS[a["categoria"]]
    modificado = a.get("modificado", a["fecha"])
    cuerpo = (CONTENIDO / f"{a['slug']}.html").read_text(encoding="utf-8").strip()
    claves = ", ".join(a.get("palabras_clave", []))

    faq_html = "\n".join(
        f"      <details>\n        <summary>{e(q['pregunta'])}</summary>\n        <p>{e(q['respuesta'])}</p>\n      </details>"
        for q in a["faq"])
    fuentes_html = "\n".join(
        f'        <li><a href="{e(f["url"])}" rel="noopener" target="_blank">{e(f["titulo"])}</a></li>'
        for f in a["fuentes"])
    rel_html = "\n".join(
        f'        <a href="{r["slug"]}.html" class="related-card">\n          <h3>{e(r["emoji"])} {e(r["titulo"])}</h3>\n          <p>{e(r["resumen"])}</p>\n        </a>'
        for r in relacionados(a, arts))

    datos = [
        {
            "@context": "https://schema.org",
            "@type": "BlogPosting",
            "headline": a["titulo"][:110],
            "description": a["descripcion"],
            "image": [a.get("imagen", LOGO)],
            "datePublished": a["fecha"] + "T06:00:00-05:00",
            "dateModified": modificado + "T06:00:00-05:00",
            "inLanguage": "es-CO",
            "keywords": claves,
            "articleSection": nombre_cat,
            "mainEntityOfPage": {"@type": "WebPage", "@id": url},
            "author": {"@type": "Organization", "name": "Equipo psicopedagógico del Liceo Montebonito", "url": SITIO + "/nosotros.html"},
            "publisher": {"@type": "EducationalOrganization", "name": NOMBRE, "url": SITIO,
                          "logo": {"@type": "ImageObject", "url": LOGO}},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Inicio", "item": SITIO + "/index.html"},
                {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITIO + "/blog/index.html"},
                {"@type": "ListItem", "position": 3, "name": nombre_cat, "item": f"{SITIO}/blog/index.html?category={a['categoria']}"},
                {"@type": "ListItem", "position": 4, "name": a["titulo"], "item": url},
            ],
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q["pregunta"],
                            "acceptedAnswer": {"@type": "Answer", "text": q["respuesta"]}} for q in a["faq"]],
        },
    ]

    texto_compartir = f"{a['titulo']} — Blog del Liceo Montebonito"
    from urllib.parse import quote
    u, t = quote(url, safe=""), quote(texto_compartir, safe="")

    return f"""<!DOCTYPE html>
<html lang="es-CO">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title_tag)}</title>
  <meta name="description" content="{e(a['descripcion'])}">
  <meta name="keywords" content="{e(claves)}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <meta name="author" content="Liceo Montebonito">
  <link rel="canonical" href="{url}">
  <link rel="alternate" type="application/rss+xml" title="Blog Liceo Montebonito" href="{SITIO}/blog/feed.xml">
  <meta property="og:title" content="{e(a['titulo'])}">
  <meta property="og:description" content="{e(a['descripcion'])}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{e(a.get('imagen', LOGO))}">
  <meta property="og:type" content="article">
  <meta property="og:locale" content="es_CO">
  <meta property="og:site_name" content="{NOMBRE}">
  <meta property="article:published_time" content="{a['fecha']}T06:00:00-05:00">
  <meta property="article:modified_time" content="{modificado}T06:00:00-05:00">
  <meta property="article:section" content="{e(nombre_cat)}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{e(a['titulo'])}">
  <meta name="twitter:description" content="{e(a['descripcion'])}">
  <link rel="icon" href="/favicon.ico">
  <link rel="stylesheet" href="estilos.css">
  {jsonld(datos[0])}
  {jsonld(datos[1])}
  {jsonld(datos[2])}
</head>
<body>
{barra_sitio()}

  <main class="container">
    <nav class="breadcrumb" aria-label="Ruta de navegación">
      <ol>
        <li><a href="/index.html">Inicio</a></li>
        <li><a href="index.html">Blog</a></li>
        <li><a href="index.html?category={a['categoria']}">{e(nombre_cat)}</a></li>
        <li aria-current="page">{e(a['titulo'])}</li>
      </ol>
    </nav>

    <article>
      <header class="article-header">
        <h1 class="article-title">{e(a['emoji'])} {e(a['titulo'])}</h1>
        <div class="article-meta">
          <span>📅 <time datetime="{a['fecha']}">{fecha_larga(a['fecha'])}</time></span>
          <span>👤 Equipo psicopedagógico</span>
          <span>⏱️ {a['minutos']} min de lectura</span>
          <a class="category-badge" href="index.html?category={a['categoria']}">{emoji_cat} {e(nombre_cat)}</a>
        </div>
        <p class="lead">{e(a['resumen'])}</p>
      </header>

      <div class="article-content">
{cuerpo}
      </div>

      <section class="faq" aria-labelledby="faq-titulo">
        <h2 id="faq-titulo">Preguntas frecuentes</h2>
{faq_html}
      </section>

      <section class="cta">
        <h2>¿Buscas jardín infantil en Dosquebradas o Pereira?</h2>
        <p>En el Liceo Psicopedagógico Montebonito acompañamos a niños de 3 a 5 años con un enfoque psicopedagógico, grupos pequeños y jornadas de mañana o tarde.</p>
        <a href="https://wa.me/{WHATSAPP}?text={quote('Hola, leí el blog y quiero información sobre el Liceo Montebonito', safe='')}" rel="noopener" target="_blank">💬 Escríbenos por WhatsApp</a>
        <a href="/matriculas.html">🎒 Ver matrículas 2027</a>
      </section>

      <div class="autor">
        <img src="/logo.png" alt="Liceo Montebonito" width="60" height="60" loading="lazy">
        <p><strong>Equipo psicopedagógico del Liceo Montebonito.</strong> Jardín infantil en el barrio Montebonito, Dosquebradas (Risaralda), dirigido por profesionales en psicología y pedagogía infantil. Este artículo es informativo y no reemplaza la valoración de un profesional de la salud o de la educación.</p>
      </div>

      <section class="fuentes">
        <h2>Fuentes consultadas</h2>
        <ul>
{fuentes_html}
        </ul>
      </section>
    </article>

    <section class="share-section">
      <h2>📤 Comparte este artículo</h2>
      <div class="share-buttons">
        <a class="share-btn share-whatsapp" href="https://wa.me/?text={t}%20{u}" rel="noopener" target="_blank">💬 WhatsApp</a>
        <a class="share-btn share-facebook" href="https://www.facebook.com/sharer/sharer.php?u={u}" rel="noopener" target="_blank">📘 Facebook</a>
        <a class="share-btn share-x" href="https://twitter.com/intent/tweet?url={u}&amp;text={t}" rel="noopener" target="_blank">✖️ X</a>
        <a class="share-btn share-linkedin" href="https://www.linkedin.com/sharing/share-offsite/?url={u}" rel="noopener" target="_blank">💼 LinkedIn</a>
      </div>
    </section>

    <section class="related-posts">
      <h2>📚 También te puede interesar</h2>
      <div class="related-grid">
{rel_html}
      </div>
    </section>

    <div class="navigation">
      <a href="index.html" class="btn btn-primary">← Volver al blog</a>
      <a href="/index.html" class="btn btn-secondary">🏠 Inicio</a>
    </div>
  </main>

  <footer class="pie">
    {NOMBRE} · Manzana 35, Casa 2, barrio Montebonito, Dosquebradas, Risaralda · <a href="tel:+573178728659">317 872 8659</a>
  </footer>
</body>
</html>
"""


def pagina_indice(arts):
    plantilla = PLANTILLA_INDICE.read_text(encoding="utf-8")
    desc = ("Blog del Liceo Montebonito, jardín infantil en Dosquebradas: crianza, desarrollo infantil, "
            "preescolar y educación para familias de niños de 3 a 5 años.")
    url = SITIO + "/blog/index.html"
    head = f"""<title>Blog de crianza y educación infantil | Liceo Montebonito</title>
  <meta name="description" content="{e(desc)}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="canonical" href="{url}">
  <link rel="alternate" type="application/rss+xml" title="Blog Liceo Montebonito" href="{SITIO}/blog/feed.xml">
  <meta property="og:title" content="Blog de crianza y educación infantil | Liceo Montebonito">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{LOGO}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="es_CO">
  <meta property="og:site_name" content="{NOMBRE}">
  <meta name="twitter:card" content="summary">
  <link rel="icon" href="../favicon.ico">"""

    usadas = [c for c in CATEGORIAS if any(a["categoria"] == c for a in arts)]
    cats = ['        <span class="category-tag active" data-category="todos">📋 Todos</span>']
    cats += [f'        <span class="category-tag" data-category="{c}">{CATEGORIAS[c][0]} {CATEGORIAS[c][1]}</span>' for c in usadas]

    tarjetas = []
    for a in arts:
        claves = " ".join(a.get("palabras_clave", [])).lower()
        tarjetas.append(f"""      <a class="post-card" href="{a['slug']}.html" data-category="{a['categoria']}" data-title="{e(a['titulo'].lower())}" data-content="{e((a['resumen'] + ' ' + claves).lower())}">
        <div class="post-meta">
          <div class="post-date"><span>📅</span><time datetime="{a['fecha']}">{fecha_larga(a['fecha'])}</time></div>
          <span class="post-category">{e(CATEGORIAS[a['categoria']][1])}</span>
        </div>
        <h2 class="post-title">{e(a['emoji'])} {e(a['titulo'])}</h2>
        <p class="post-excerpt">{e(a['resumen'])}</p>
        <div class="post-footer">
          <span class="read-more">Leer artículo →</span>
          <span class="read-time">⏱️ {a['minutos']} min</span>
        </div>
      </a>""")

    datos = {
        "@context": "https://schema.org",
        "@type": "Blog",
        "name": "Blog del Liceo Montebonito",
        "url": url,
        "inLanguage": "es-CO",
        "description": desc,
        "publisher": {"@type": "EducationalOrganization", "name": NOMBRE, "url": SITIO,
                      "logo": {"@type": "ImageObject", "url": LOGO}},
        "blogPost": [{"@type": "BlogPosting", "headline": a["titulo"][:110], "url": url_articulo(a),
                      "datePublished": a["fecha"]} for a in arts[:30]],
    }
    return (plantilla.replace("{{HEAD_SEO}}", head)
            .replace("{{CATEGORIAS}}", "\n".join(cats))
            .replace("{{TARJETAS}}", "\n\n".join(tarjetas))
            .replace("{{JSONLD}}", "  " + jsonld(datos)))


def rss(arts):
    def rfc822(iso):
        return datetime.fromisoformat(iso + "T06:00:00-05:00").strftime("%a, %d %b %Y %H:%M:%S -0500")
    items = "\n".join(f"""    <item>
      <title>{e(a['titulo'])}</title>
      <link>{url_articulo(a)}</link>
      <guid isPermaLink="true">{url_articulo(a)}</guid>
      <pubDate>{rfc822(a['fecha'])}</pubDate>
      <category>{e(CATEGORIAS[a['categoria']][1])}</category>
      <description>{e(a['descripcion'])}</description>
    </item>""" for a in arts[:30])
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Blog del Liceo Montebonito</title>
    <link>{SITIO}/blog/index.html</link>
    <atom:link href="{SITIO}/blog/feed.xml" rel="self" type="application/rss+xml" />
    <description>Crianza, desarrollo infantil y educación preescolar para familias de niños de 3 a 5 años.</description>
    <language>es-co</language>
    <lastBuildDate>{rfc822(arts[0]['fecha'])}</lastBuildDate>
{items}
  </channel>
</rss>
"""


def actualizar_sitemap(arts):
    s = SITEMAP.read_text(encoding="utf-8")
    lineas = [l for l in s.splitlines() if "/blog/" not in l]
    s = "\n".join(lineas)
    hoy = max(a.get("modificado", a["fecha"]) for a in arts)
    nuevas = [f"  <url><loc>{SITIO}/blog/index.html</loc><lastmod>{hoy}</lastmod><changefreq>daily</changefreq><priority>0.8</priority></url>"]
    nuevas += [f"  <url><loc>{url_articulo(a)}</loc><lastmod>{a.get('modificado', a['fecha'])}</lastmod><priority>0.6</priority></url>" for a in arts]
    s = s.replace("</urlset>", "\n".join(nuevas) + "\n</urlset>")
    SITEMAP.write_text(s + ("\n" if not s.endswith("\n") else ""), encoding="utf-8")


def main():
    arts = json.loads(DATOS.read_text(encoding="utf-8"))
    validar(arts)
    arts.sort(key=lambda a: (a["fecha"], a["slug"]), reverse=True)
    nuevos = 0
    for a in arts:
        if a.get("existente"):
            continue
        (BLOG / f"{a['slug']}.html").write_text(pagina_articulo(a, arts), encoding="utf-8")
        nuevos += 1
    (BLOG / "index.html").write_text(pagina_indice(arts), encoding="utf-8")
    (BLOG / "feed.xml").write_text(rss(arts), encoding="utf-8")
    actualizar_sitemap(arts)
    print(f"OK: {len(arts)} artículos en el índice, {nuevos} páginas generadas. Más reciente: {arts[0]['slug']}")


if __name__ == "__main__":
    main()
