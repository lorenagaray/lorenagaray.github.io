#!/usr/bin/env python3
"""Arma el sitio de Lorena Garay a partir de datos/proyectos.json y fotos/<slug>/.

Uso:  python3 scripts/generar.py            -> genera la carpeta _site/
GitHub Actions lo corre solo en cada cambio (ver .github/workflows/publicar.yml).
"""
import html, json, math, shutil, sys
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "_site"
URL = "https://lorenagaray.github.io/"
TEL = "595972962070"
EXT_FOTO = {".jpg", ".jpeg", ".png", ".webp"}

try:
    from PIL import Image, ImageOps
except ImportError:  # sin Pillow las fotos se copian tal cual
    Image = None

e = lambda s: html.escape(str(s), quote=True)


def slug_zona(z):
    import unicodedata
    t = unicodedata.normalize("NFKD", z).encode("ascii", "ignore").decode().lower()
    return "-".join("".join(c if c.isalnum() else " " for c in t).split())


def gs(n):
    return "Gs. " + f"{int(n):,}".replace(",", ".")


# ---------- fotos ----------
def procesar_fotos(p, destino):
    """Optimiza las fotos del proyecto. Devuelve (galeria, portada, og) como rutas relativas."""
    carpeta = RAIZ / "fotos" / p["slug"]
    archivos = sorted(f for f in carpeta.glob("*") if f.suffix.lower() in EXT_FOTO) if carpeta.exists() else []
    tapa = next((f for f in archivos if f.stem.lower() == "portada"), None)
    galeria_src = [f for f in archivos if f is not tapa]
    tapa = tapa or (galeria_src[0] if galeria_src else None)
    (destino / "fotos").mkdir(parents=True, exist_ok=True)
    galeria = []
    for i, f in enumerate(galeria_src, 1):
        nombre = f"{i:02d}.webp" if Image else f"{i:02d}{f.suffix.lower()}"
        if Image:
            im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
            ancho = 1080 if p.get("galeria") == "flyers" else 1400
            if im.width > ancho:
                im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
            im.save(destino / "fotos" / nombre, "WEBP", quality=80, method=6)
            galeria.append((f"fotos/{nombre}", im.width, im.height))
        else:
            shutil.copy(f, destino / "fotos" / nombre)
            galeria.append((f"fotos/{nombre}", 1200, 900))
    portada = og = None
    if tapa and Image:
        im = ImageOps.exif_transpose(Image.open(tapa)).convert("RGB")
        ImageOps.fit(im, (800, 600), Image.LANCZOS).save(destino / "portada.webp", "WEBP", quality=78)
        ImageOps.fit(im, (1200, 630), Image.LANCZOS).save(destino / "og.jpg", "JPEG", quality=82)
        portada, og = "portada.webp", "og.jpg"
    elif tapa:
        shutil.copy(tapa, destino / ("portada" + tapa.suffix.lower()))
        portada = "portada" + tapa.suffix.lower()
    return galeria, portada, og


def portada_dibujada(p):
    """Tapa provisoria para proyectos sin fotos: casa en líneas de plano con el nombre."""
    oro = "#B89142"

    def ln(x1, y1, x2, y2, s=10):
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
        return f'<line x1="{x1-ux*s:.1f}" y1="{y1-uy*s:.1f}" x2="{x2+ux*s:.1f}" y2="{y2+uy*s:.1f}"/>'
    casa = ln(250, 210, 400, 95) + ln(400, 95, 550, 210) + ln(550, 210, 550, 420) + ln(250, 420, 550, 420) + ln(250, 240, 250, 420, 0)
    return (f'<svg class="tapa-dibujada" viewBox="0 0 800 600" role="img" aria-label="{e(p["nombre"])}">'
            f'<rect width="800" height="600" fill="#1B1A16"/><g stroke="{oro}" stroke-width="3" fill="none">{casa}</g>'
            f'<text x="400" y="505" text-anchor="middle" fill="#F2ECE0" font-family="Libre Baskerville, Georgia, serif" font-size="40">{e(p["nombre"])}</text>'
            f'<text x="400" y="550" text-anchor="middle" fill="#C9BFAE" font-family="Work Sans, sans-serif" font-size="22" letter-spacing="3">{e(p["zona"].upper())}</text></svg>')


# ---------- piezas comunes ----------
WA_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 3.5A11 11 0 0 0 3.6 17.3L2 22l4.8-1.6A11 11 0 1 0 20.5 3.5Zm-8.5 17a9 9 0 0 1-4.6-1.3l-.3-.2-3.2 1 1-3.1-.2-.3A9 9 0 1 1 12 20.5Zm5-6.7c-.3-.1-1.6-.8-1.8-.9-.2-.1-.4-.1-.6.1-.2.3-.7.9-.8 1-.2.2-.3.2-.5.1-.3-.1-1.2-.4-2.2-1.4-.8-.7-1.4-1.6-1.5-1.9-.2-.3 0-.4.1-.6l.4-.5c.1-.1.2-.3.2-.4.1-.2 0-.3 0-.5s-.6-1.5-.9-2c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.2.3-.9.9-.9 2.1s1 2.5 1.1 2.6c.1.2 2 3 4.7 4.2.7.3 1.2.5 1.6.6.7.2 1.3.2 1.8.1.5-.1 1.6-.7 1.9-1.3.2-.6.2-1.1.2-1.3-.1-.1-.3-.2-.6-.3Z"/></svg>')


def cabeza(titulo, desc, url, og, rel):
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(og)}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1B1A16">
<link rel="icon" href="{rel}assets/marca/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Libre+Baskerville&family=Work+Sans:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel}assets/estilo.css">
</head>'''


def logo(rel, tipo, extra=""):
    return (f'<picture><source srcset="{rel}assets/marca/{tipo}-oscuro.svg" media="(prefers-color-scheme: dark)">'
            f'<img src="{rel}assets/marca/{tipo}.svg" alt="Lorena Garay, asesora inmobiliaria"{extra}></picture>')


def cta(msg, texto="Escribime por WhatsApp"):
    return (f'<div class="cta-barra"><a class="cta" data-msg="{e(msg)}" href="https://wa.me/{TEL}?text={quote(msg)}" '
            f'target="_blank" rel="noopener">{WA_SVG}{texto}</a></div>')


def precio_linea(p):
    if p.get("cuota_desde"):
        return f"Cuotas desde {gs(p['cuota_desde'])}"
    if p.get("precio_desde"):
        return f"Desde {gs(p['precio_desde'])}"
    return ""


def tarjeta(p, rel):
    img = (f'<img src="{rel}{p["slug"]}/{p["_portada"]}" alt="{e(p["nombre"])}" loading="lazy" width="800" height="600">'
           if p["_portada"] else portada_dibujada(p))
    precio = precio_linea(p)
    return (f'<li class="tarjeta" data-depto="{e(p.get("departamento", ""))}" data-cuota="{p.get("cuota_desde") or p.get("precio_desde") or 0}">'
            f'<a href="{rel}{p["slug"]}/">{img}<div class="datos"><h3>{e(p["nombre"])}</h3>'
            f'<p class="zona">{e(p["tipo"])} en {e(p["zona"])}</p>'
            + (f'<p class="precio">{precio}</p>' if precio else "") + '</div></a></li>')


# ---------- páginas ----------
def pagina_proyecto(p, todos, actualizado):
    rel = "../"
    url = URL + p["slug"] + "/"
    og = url + p["_og"] if p["_og"] else URL + "assets/marca/preview-links.png"
    desc = p.get("resumen") or p.get("descripcion", "")[:150]
    agencia = p.get("agencia") or ""
    lugar = f'{p["zona"]}, {p["departamento"]}' if p.get("departamento") else p["zona"]

    # ficha técnica (rótulo de plano)
    rotulo = p.get("rotulo") or [r for r in [
        ["Ubicación", lugar],
        ["Tipo", p["tipo"]],
        ["Lotes desde", p.get("lotes_desde")],
        ["Cuotas desde" if p.get("cuota_desde") else ("Precio desde" if p.get("precio_desde") else "Cuotas"),
         gs(p["cuota_desde"]) if p.get("cuota_desde") else (gs(p["precio_desde"]) if p.get("precio_desde") else "Consultá")],
    ] if r[1]]
    rot_html = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in rotulo)
    aviso_precio = ('<p class="aviso">Precios referenciales, sujetos a cambios. '
                    'Escribime y te paso el valor actualizado y los lotes disponibles.</p>'
                    if (p.get("cuota_desde") or p.get("precio_desde")) else "")

    if p["_portada"]:
        tapa = f'<img class="tapa" src="{p["_portada"]}" alt="{e(p["nombre"])}" width="800" height="600">'
    else:
        tapa = portada_dibujada(p)

    caract = ""
    if p.get("caracteristicas"):
        items = "".join(f"<li><h3>{e(t)}</h3><p>{e(x)}</p></li>" for t, x in p["caracteristicas"])
        caract = f'<section class="bloque"><div class="contenedor"><h2>Qué tiene</h2><ul class="caracteristicas">{items}</ul></div></section>'

    galeria = ""
    if p["_galeria"]:
        alts = p.get("alts", [])
        clase = "galeria-flyers" if p.get("galeria") == "flyers" else "galeria-fotos"
        imgs = "".join(
            f'<img src="{src}" alt="{e(alts[i] if i < len(alts) else p["nombre"])}" width="{w}" height="{h}" loading="lazy" decoding="async">'
            for i, (src, w, h) in enumerate(p["_galeria"]))
        galeria = f'<section class="{clase}" aria-label="Imágenes del proyecto">{imgs}</section>'
    else:
        galeria = ('<section class="bloque"><div class="contenedor"><p class="sin-fotos">Pronto vas a ver acá fotos del proyecto. '
                   'Si querés, te las mando por WhatsApp.</p></div></section>')

    mapa = ""
    if p.get("ubicacion"):
        lat, lng = p["ubicacion"]
        mapa = (f'<a class="boton-linea" href="https://www.google.com/maps/search/?api=1&query={lat}%2C{lng}" '
                f'target="_blank" rel="noopener">Ver ubicación en el mapa</a>')

    comercializa = (f'<p class="comercializa">Comercializa junto a {e(agencia)}</p>'
                    if agencia and p.get("mostrar_agencia") else "")

    # otras propuestas: primero misma zona/departamento, después el resto
    otros = [o for o in todos if o["slug"] != p["slug"]]
    otros.sort(key=lambda o: (o["zona"] != p["zona"], o.get("departamento") != p.get("departamento")))
    otras = ""
    if otros:
        tarjetas = "".join(tarjeta(o, rel) for o in otros[:3])
        otras = (f'<section class="otras"><div class="contenedor"><h2>Otras propuestas</h2>'
                 f'<p class="guia">Si buscás otra zona u otra cuota, mirá estas opciones.</p>'
                 f'<ul class="tarjetas">{tarjetas}</ul><a class="ver-todas" href="{rel}">Ver todas las propuestas</a></div></section>')

    msg = f'Hola Lorena, me interesa {p["nombre"]} en {p["zona"]}' + (f" ({agencia})" if agencia else "") + "."
    return cabeza(f'{p["nombre"]} · {p["tipo"]} en {p["zona"]}', desc, url, og, rel) + f'''
<body>
<header class="cabecera"><div class="contenedor">
  <a href="{rel}">{logo(rel, "logo-horizontal")}</a>
  <a class="volver" href="{rel}">Ver propuestas</a>
</div></header>
<main>
  <div class="hero">{tapa}</div>
  <section class="intro"><div class="contenedor">
    <h1>{e(p["nombre"])}</h1>
    <p class="bajada">{e(p["tipo"])} en {e(lugar)}</p>
    {comercializa}
    <dl class="rotulo plano">{rot_html}</dl>
    {aviso_precio}
    <p class="descripcion">{e(p.get("descripcion", ""))}</p>
    {mapa}
    <a class="ver-zona" href="{rel}zonas/{slug_zona(p["zona"])}/">Ver todas las opciones en {e(p["zona"])}</a>
  </div></section>
  {caract}
  {galeria}
  <section class="consulta"><div class="contenedor">
    <h2>¿Te interesa {e(p["nombre"])}?</h2>
    <p>Escribime y te paso los lotes disponibles, precios y formas de pago, y coordinamos una visita.</p>
    <label for="lote">¿Te interesa algún lote en particular? <span>(opcional)</span></label>
    <input id="lote" type="text" inputmode="text" placeholder="Ej.: lote 14, manzana B" data-lote data-prefijo="Consulto por:">
  </div></section>
  {otras}
</main>
<footer class="pie"><div class="contenedor">{logo(rel, "logo-vertical")}</div></footer>
{cta(msg)}
<script src="{rel}assets/app.js"></script>
</body>
</html>'''


def fila_zona(z, rel):
    meta = z["departamento"] + f' · {z["n"]} loteamiento' + ("s" if z["n"] != 1 else "")
    precio = f'<span class="precio">desde {gs(z["min"])}</span>' if z["min"] else ""
    return (f'<li class="zona-fila" data-depto="{e(z["departamento"])}"><a href="{rel}zonas/{z["slug"]}/">'
            f'<span class="nombre">{e(z["zona"])}</span><span class="meta">{e(meta)}</span>{precio}</a></li>')


def pagina_zona(z):
    rel = "../../"
    url = URL + "zonas/" + z["slug"] + "/"
    rotulo = [["Zona", f'{z["zona"]}, {z["departamento"]}'], ["Loteamientos", str(z["n"])]]
    if z["min"]:
        rotulo.append(["Cuotas desde", gs(z["min"])])
    rot_html = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in rotulo)
    fichas = ""
    if z["fichas"]:
        fichas = ('<section class="otras"><div class="contenedor"><h2>Proyectos en ' + e(z["zona"]) + '</h2>'
                  '<ul class="tarjetas">' + "".join(tarjeta(p, rel) for p in z["fichas"]) + '</ul></div></section>')
    lista = ""
    if z["otros"]:
        filas = []
        for x in sorted(z["otros"], key=lambda x: (x.get("cuota_desde") or 10**12, x["nombre"])):
            m = f'Hola Lorena, me interesa {x["nombre"]} en {z["zona"]}' + (f' ({x["agencia"]})' if x.get("agencia") else "") + "."
            c = f'<span class="precio">desde {gs(x["cuota_desde"])}</span>' if x.get("cuota_desde") else '<span class="precio">consultá</span>'
            filas.append(f'<li><span class="nombre">{e(x["nombre"])}</span>{c}'
                         f'<a class="consultar" data-msg="{e(m)}" href="https://wa.me/{TEL}?text={quote(m)}" target="_blank" rel="noopener">Consultar</a></li>')
        titulo = "Más loteamientos en la zona" if z["fichas"] else f'Loteamientos en {e(z["zona"])}'
        lista = (f'<section class="bloque"><div class="contenedor"><h2>{titulo}</h2>'
                 f'<ul class="lista-lotes">{"".join(filas)}</ul></div></section>')
    texto_otros = ""
    ag = sorted(z["agencias"])
    msg = f'Hola Lorena, busco terreno en {z["zona"]}' + (f' ({" / ".join(ag)})' if ag else "") + "."
    return cabeza(f'Terrenos en {z["zona"]} · Lorena Garay', f'Lotes y loteamientos en {z["zona"]}, {z["departamento"]}. Cuotas accesibles, consultá las opciones disponibles hoy.',
                  url, URL + "assets/marca/preview-links.png", rel) + f'''
<body>
<header class="cabecera"><div class="contenedor">
  <a href="{rel}">{logo(rel, "logo-horizontal")}</a>
  <a class="volver" href="{rel}">Ver propuestas</a>
</div></header>
<main>
  <section class="intro"><div class="contenedor">
    <h1>Terrenos en {e(z["zona"])}</h1>
    <p class="bajada">{e(z["departamento"])}</p>
    <dl class="rotulo plano">{rot_html}</dl>
    <p class="aviso">Precios referenciales, sujetos a cambios.</p>
    <p class="descripcion">En {e(z["zona"])} trabajo con varios loteamientos. Elegí uno para consultarme directo,
      o contame qué estás buscando y te paso las opciones que hay hoy, con precios y lotes disponibles.</p>
  </div></section>
  {fichas}
  {lista}
  <section class="consulta"><div class="contenedor">
    <h2>¿Qué estás buscando?</h2>
    <p>Así te mando directamente las opciones que te sirven.</p>
    <label for="lote">Contame un poco <span>(opcional)</span></label>
    <input id="lote" type="text" placeholder="Ej.: para construir, hasta Gs. 400.000" data-lote data-prefijo="Detalle:">
  </div></section>
</main>
<footer class="pie"><div class="contenedor">{logo(rel, "logo-vertical")}</div></footer>
{cta(msg)}
<script src="{rel}assets/app.js"></script>
</body>
</html>'''


def pagina_catalogo(todos, zonas):
    rel = "./"
    orden_deptos = ["Central", "Cordillera", "Paraguarí", "Alto Paraná", "Caaguazú", "Canindeyú", "Boquerón"]
    deptos = sorted({z["departamento"] for z in zonas}, key=lambda d: (orden_deptos.index(d) if d in orden_deptos else 99, d))
    chips = '<button class="chip activo" data-depto="" aria-pressed="true">Todas</button>' + "".join(
        f'<button class="chip" data-depto="{e(d)}" aria-pressed="false">{e(d)}</button>' for d in deptos)
    filas = "".join(fila_zona(z, rel) for z in zonas)
    # primero los proyectos que ya tienen fotos
    tarjetas = "".join(tarjeta(p, rel) for p in sorted(todos, key=lambda p: not p["_portada"]))
    return cabeza("Propuestas · Lorena Garay, asesora inmobiliaria",
                  "Lotes, loteamientos y barrios cerrados en Paraguay. Elegí una zona o contame qué estás buscando.",
                  URL, URL + "assets/marca/preview-links.png", rel) + f'''
<body>
<header class="cabecera"><div class="contenedor">{logo(rel, "logo-horizontal")}</div></header>
<main>
  <section class="catalogo"><div class="contenedor">
    <h1>¿Dónde querés tu terreno?</h1>
    <p class="guia">Trabajo con loteamientos en {len(zonas)} zonas del país. Elegí una y te muestro las opciones que hay hoy.</p>
    <div class="filtros" role="group" aria-label="Filtrar por departamento">{chips}</div>
    <ul class="zonas" data-filtrable>{filas}</ul>
  </div></section>
  <section class="otras"><div class="contenedor">
    <h2>Proyectos destacados</h2>
    <div class="orden"><label for="orden">Ordenar</label>
      <select id="orden"><option value="">Destacados</option><option value="cuota">Cuota más baja</option></select></div>
    <ul class="tarjetas" data-catalogo data-filtrable>{tarjetas}</ul>
    <p class="vacio" hidden>No hay proyectos destacados en ese departamento. Mirá las zonas de arriba o escribime.</p>
  </div></section>
</main>
<footer class="pie"><div class="contenedor">{logo(rel, "logo-vertical")}</div></footer>
{cta("Hola Lorena, quiero conocer las propuestas que tenés disponibles.", "Contame qué estás buscando")}
<script src="{rel}assets/app.js"></script>
</body>
</html>'''


def main():
    datos = json.loads((RAIZ / "datos" / "proyectos.json").read_text(encoding="utf-8"))
    mapa_zonas = datos.get("zonas", {})
    todos = [p for p in datos["proyectos"] if p.get("activo", True)]
    listado = [x for x in datos.get("listado", []) if x.get("activo", True)]
    for x in todos + listado:
        x["departamento"] = mapa_zonas.get(x["zona"]) or x.get("departamento") or ""
        if not x["departamento"]:
            print(f'Aviso: la zona "{x["zona"]}" no tiene departamento en "zonas"')
    slugs = [p["slug"] for p in todos]
    if len(slugs) != len(set(slugs)):
        sys.exit("Hay dos proyectos con el mismo slug en datos/proyectos.json")
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    shutil.copytree(RAIZ / "assets", SALIDA / "assets")
    (SALIDA / ".nojekyll").touch()
    for p in todos:
        destino = SALIDA / p["slug"]
        destino.mkdir(parents=True)
        p["_galeria"], p["_portada"], p["_og"] = procesar_fotos(p, destino)
    for p in todos:
        (SALIDA / p["slug"] / "index.html").write_text(pagina_proyecto(p, todos, datos.get("actualizado")), encoding="utf-8")
    zonas = {}
    for x in todos + listado:
        z = zonas.setdefault(x["zona"], {"zona": x["zona"], "slug": slug_zona(x["zona"]), "departamento": x["departamento"],
                                         "fichas": [], "otros": [], "agencias": set(), "n": 0, "min": None})
        z["n"] += 1
        (z["fichas"] if x in todos else z["otros"]).append(x)
        if x.get("agencia"):
            z["agencias"].add(x["agencia"])
        c = x.get("cuota_desde") or x.get("precio_desde")
        if c and (z["min"] is None or c < z["min"]):
            z["min"] = c
    zonas = sorted(zonas.values(), key=lambda z: z["zona"])
    for z in zonas:
        (SALIDA / "zonas" / z["slug"]).mkdir(parents=True, exist_ok=True)
        (SALIDA / "zonas" / z["slug"] / "index.html").write_text(pagina_zona(z), encoding="utf-8")
    (SALIDA / "index.html").write_text(pagina_catalogo(todos, zonas), encoding="utf-8")
    print(f"Listo: {len(todos)} fichas y {len(zonas)} zonas en {SALIDA}")


if __name__ == "__main__":
    main()
