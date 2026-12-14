"""Catálogo local de la tienda TCG. Ejecutar con: python tienda.py"""

import html
import hashlib
import errno
import os
import re
import secrets
import sqlite3
import sys
import traceback
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


ROOT = Path(__file__).parent
SOURCE_HASH = hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper()
DATABASE = ROOT / "datos" / "tienda.sqlite3"
PRODUCTOS_INICIALES = (
    ("30.º aniversario", "Celebración 30.º Aniversario · Lote de 6 sobres", "Español",
     "Lote de sobres", "Seis sobres de la expansión conmemorativa del 30.º aniversario de Pokémon.", 3490, 5,
     "https://www.pokemon.com/es/jcc-pokemon/galeria-de-productos/lote-de-sobres-de-mejora-de-celebracion-30-o-aniversario"),
    ("30.º aniversario", "30th Celebration · Booster Bundle", "Inglés",
     "Lote de sobres", "Seis sobres de la edición inglesa de la expansión del 30.º aniversario.", 3990, 4,
     "https://www.pokemon.com/us/pokemon-tcg/product-gallery/30th-celebration-booster-bundle"),
    ("Cajas japonesas", "MEGA Dream ex · Caja japonesa", "Japonés",
     "Caja", "Caja sellada de la expansión japonesa MEGA Dream ex. Su versión de sobre es de clase alta.", 8990, 3,
     "https://www.pokemon-card.com/ex/m2a/"),
    ("Cajas japonesas", "Ninja Spinner · Caja japonesa", "Japonés",
     "Caja", "Caja sellada de Ninja Spinner, expansión japonesa protagonizada por Mega-Greninja ex.", 7490, 3,
     "https://www.pokemon-card.com/ex/m4/"),
    ("Cajas japonesas", "The Glory of Team Rocket · Caja japonesa", "Japonés",
     "Caja", "Caja sellada de la expansión japonesa centrada en los Pokémon del Team Rocket.", 7990, 3,
     "https://www.pokemon-card.com/ex/sv10/"),
    ("Sobres japoneses", "MEGA Dream ex · Sobre japonés", "Japonés",
     "Sobre", "Sobre individual de MEGA Dream ex con 10 cartas aleatorias.", 850, 12,
     "https://www.pokemon-card.com/ex/m2a/"),
    ("Sobres japoneses", "Ninja Spinner · Sobre japonés", "Japonés",
     "Sobre", "Sobre individual de Ninja Spinner con 5 cartas aleatorias.", 450, 20,
     "https://www.pokemon-card.com/ex/m4/"),
    ("Sobres japoneses", "The Glory of Team Rocket · Sobre japonés", "Japonés",
     "Sobre", "Sobre individual de The Glory of Team Rocket con 5 cartas aleatorias.", 490, 20,
     "https://www.pokemon-card.com/ex/sv10/"),
)
IMAGENES = {
    "Celebración 30.º Aniversario · Lote de 6 sobres": "aniversario-es.png",
    "30th Celebration · Booster Bundle": "aniversario-en.png",
    "MEGA Dream ex · Caja japonesa": "mega-dream.png",
    "Ninja Spinner · Caja japonesa": "ninja-spinner.png",
    "The Glory of Team Rocket · Caja japonesa": "team-rocket.png",
    "MEGA Dream ex · Sobre japonés": "mega-dream.png",
    "Ninja Spinner · Sobre japonés": "ninja-spinner.png",
    "The Glory of Team Rocket · Sobre japonés": "team-rocket.png",
}
IMAGENES_MARCA = {"logo-umbral.png"}


def conectar():
    conexion = sqlite3.connect(DATABASE, timeout=10)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def preparar_base():
    DATABASE.parent.mkdir(exist_ok=True)
    conexion = conectar()
    try:
        if not conexion.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'productos'").fetchone():
            conexion.executescript((ROOT / "datos" / "esquema.sql").read_text(encoding="utf-8"))
        columnas = {fila["name"] for fila in conexion.execute("PRAGMA table_info(productos)")}
        with conexion:
            conexion.execute(
                "CREATE TABLE IF NOT EXISTS carritos ("
                "sesion_id TEXT NOT NULL, "
                "producto_id INTEGER NOT NULL REFERENCES productos(id), "
                "cantidad INTEGER NOT NULL CHECK (cantidad > 0), "
                "PRIMARY KEY (sesion_id, producto_id))"
            )
            for columna in ("descripcion", "idioma", "formato", "fuente_url"):
                if columna not in columnas:
                    conexion.execute(f"ALTER TABLE productos ADD COLUMN {columna} TEXT NOT NULL DEFAULT ''")
            if "visible" not in columnas:
                conexion.execute("ALTER TABLE productos ADD COLUMN visible INTEGER NOT NULL DEFAULT 1")
                conexion.execute("UPDATE productos SET visible = 0")
            for categoria, nombre, idioma, formato, descripcion, precio, stock, fuente in PRODUCTOS_INICIALES:
                conexion.execute("INSERT OR IGNORE INTO categorias (nombre) VALUES (?)", (categoria,))
                categoria_id = conexion.execute(
                    "SELECT id FROM categorias WHERE nombre = ?", (categoria,)
                ).fetchone()["id"]
                if not conexion.execute("SELECT 1 FROM productos WHERE nombre = ?", (nombre,)).fetchone():
                    conexion.execute(
                        "INSERT INTO productos "
                        "(categoria_id, nombre, precio_centimos, stock, idioma, formato, descripcion, fuente_url) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (categoria_id, nombre, precio, stock, idioma, formato, descripcion, fuente),
                    )
    finally:
        conexion.close()


def euros(centimos):
    return f"{centimos / 100:.2f}".replace(".", ",") + " €"


class ServidorTienda(ThreadingHTTPServer):
    # En Windows, reutilizar la dirección permite que varias copias compartan el puerto.
    allow_reuse_address = False
    allow_reuse_port = False


class Tienda(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Umbral-Version", "2026-12-14")
        self.send_header("X-Umbral-Source", SOURCE_HASH)
        super().end_headers()

    def iniciar_sesion(self):
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
            sesion = cookie["umbral_carrito"].value
        except (KeyError, ValueError):
            sesion = ""
        if re.fullmatch(r"[A-Za-z0-9_-]{32}", sesion):
            self.carrito_id = sesion
            self.nueva_sesion = False
        else:
            self.carrito_id = secrets.token_urlsafe(24)
            self.nueva_sesion = True

    def enviar_cookie(self):
        if getattr(self, "nueva_sesion", False):
            self.send_header(
                "Set-Cookie",
                f"umbral_carrito={self.carrito_id}; Path=/; HttpOnly; SameSite=Lax",
            )

    def cabecera_tienda(self):
        conexion = conectar()
        try:
            cantidad = conexion.execute(
                "SELECT COALESCE(SUM(cantidad), 0) FROM carritos WHERE sesion_id = ?",
                (self.carrito_id,),
            ).fetchone()[0]
        finally:
            conexion.close()
        consulta = html.escape(parse_qs(urlsplit(self.path).query).get("q", [""])[0], quote=True)
        return f"""<div class="barra-anuncio"><span>UMBRAL TCG</span><span>Una selección para descubrir tu próxima carta favorita</span><span>Proyecto académico · Demo local</span></div>
<header class="cabecera"><a class="marca" href="/" aria-label="Umbral TCG, inicio"><img src="/imagenes/logo-umbral.png" alt=""><span>UMBRAL<small>TCG · CARTAS Y COLECCIÓN</small></span></a>
<form class="busqueda-global" action="/#catalogo" method="get" role="search"><label class="solo-lectores" for="buscar-cabecera">Buscar en Umbral TCG</label><input id="buscar-cabecera" type="search" name="q" value="{consulta}" placeholder="Busca una expansión, caja o sobre…" autocomplete="off"><button type="submit" aria-label="Buscar">⌕</button></form>
<nav class="acciones-cabecera" aria-label="Acciones principales"><a class="enlace-contacto" href="/contacto">Contacto</a><a class="enlace-carrito" href="/carrito" aria-label="Abrir carrito, {cantidad} artículos"><svg class="icono-carrito" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 4h2l2.2 11.1a2 2 0 0 0 2 1.6h8.5a2 2 0 0 0 1.9-1.4L21 9H7"/><circle cx="10" cy="20" r="1.2"/><circle cx="18" cy="20" r="1.2"/></svg><span class="solo-lectores">Carrito</span><span class="contador-carrito">{cantidad}</span></a></nav></header>
<nav class="navegacion-categorias" aria-label="Categorías de la tienda"><a href="/#catalogo">Pokémon TCG</a><a href="/?categoria=30.%C2%BA%20aniversario#catalogo" data-categoria="30.º aniversario">30.º aniversario</a><a href="/?categoria=Cajas%20japonesas#catalogo" data-categoria="Cajas japonesas">Cajas japonesas</a><a href="/?categoria=Sobres%20japoneses#catalogo" data-categoria="Sobres japoneses">Sobres japoneses</a><a href="/contacto">Sobre Umbral</a></nav>"""

    @staticmethod
    def pie_tienda():
        return """<footer class="pie-tienda"><div class="pie-marca"><a class="marca" href="/"><img src="/imagenes/logo-umbral.png" alt=""><span>UMBRAL<small>TCG · CARTAS Y COLECCIÓN</small></span></a><p>Un proyecto de tienda para quienes disfrutan descubriendo, coleccionando y compartiendo cartas.</p></div><div><h2>Explorar</h2><a href="/#catalogo">Catálogo</a><a href="/?categoria=30.%C2%BA%20aniversario#catalogo">30.º aniversario</a><a href="/?categoria=Cajas%20japonesas#catalogo">Cajas japonesas</a><a href="/?categoria=Sobres%20japoneses#catalogo">Sobres japoneses</a></div><div><h2>Umbral TCG</h2><a href="/contacto">Contacto</a><span>Demo local · Sin pagos ni envíos</span></div><div class="pie-final"><span>© Umbral TCG · Proyecto académico</span><span>Los precios y el stock son datos de demostración.</span></div></footer>
<script src="/recursos_web/interacciones.js" defer></script>"""

    def redirigir(self, destino):
        self.send_response(303)
        self.send_header("Location", destino)
        self.enviar_cookie()
        self.end_headers()

    def responder(self, codigo, contenido, tipo="text/html; charset=utf-8"):
        cuerpo = contenido.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.enviar_cookie()
        self.end_headers()
        self.wfile.write(cuerpo)

    def mostrar_producto(self, parametros):
        try:
            producto_id = int(parametros.get("id", [""])[0])
        except ValueError:
            self.responder(404, "<h1>Producto no encontrado</h1>")
            return
        conexion = conectar()
        try:
            producto = conexion.execute(
                "SELECT productos.id, productos.nombre, productos.precio_centimos, "
                "productos.stock, productos.descripcion, productos.idioma, productos.formato, "
                "productos.fuente_url, categorias.nombre AS categoria "
                "FROM productos JOIN categorias ON categorias.id = productos.categoria_id "
                "WHERE productos.id = ? AND productos.visible = 1",
                (producto_id,),
            ).fetchone()
        finally:
            conexion.close()
        if producto is None:
            self.responder(404, "<h1>Producto no encontrado</h1>")
            return
        nombre = html.escape(producto["nombre"])
        imagen = IMAGENES.get(producto["nombre"], "")
        compra = (
            f'<form class="compra-ficha" method="post" action="/comprar">'
            f'<input type="hidden" name="producto_id" value="{producto_id}">'
            '<input type="hidden" name="origen" value="ficha">'
            f'<label class="cantidad-etiqueta" for="cantidad">Unidades <span>Máximo {producto["stock"]}</span></label>'
            f'<div class="selector-unidades"><button type="button" data-cambio="-1" aria-label="Quitar una unidad">−</button><input class="cantidad-entrada" id="cantidad" type="number" name="cantidad" min="1" max="{producto["stock"]}" value="1" required><button type="button" data-cambio="1" aria-label="Añadir una unidad">+</button></div>'
            '<button type="submit" formaction="/carrito/agregar">Añadir al carrito <span aria-hidden="true">↗</span></button>'
            '<button class="boton-secundario" type="submit">Comprar ahora</button>'
            '</form>'
            if producto["stock"] else '<p class="sin-stock">Agotado</p>'
        )
        aviso = (
            '<p class="aviso aviso-error" role="alert">No quedan tantas unidades. Consulta las existencias y prueba de nuevo.</p>'
            if parametros.get("aviso", [""])[0] == "agotado" else
            '<p class="aviso" role="status">Añadido al carrito. <a href="/carrito">Ver carrito →</a></p>'
            if parametros.get("aviso", [""])[0] == "anadido" else ""
        )
        pagina = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{nombre} — Umbral TCG</title><link rel="stylesheet" href="/recursos_web/estilos.css"></head>
<body>{self.cabecera_tienda()}
<main class="ficha"><a class="volver" href="/#catalogo">← Volver al catálogo</a>
<div class="ficha-contenido"><div class="ficha-visual producto-visual"><div class="visual-arco" aria-hidden="true"></div>
<img class="foto-producto" src="/imagenes/{imagen}" alt="{nombre}">
<span class="sello-umbral" aria-label="Umbral TCG"><img src="/imagenes/logo-umbral.png" alt=""></span>
{'<p class="imagen-aclaracion">Imagen de la expansión · Producto: caja sellada</p>' if producto["formato"] == "Caja" else ""}
</div><div class="ficha-info">
<p class="eyebrow">{html.escape(producto["categoria"])}</p><h1>{nombre}</h1>
<p class="ficha-meta">{html.escape(producto["idioma"])} · {html.escape(producto["formato"])}</p>
<p class="ficha-descripcion">{html.escape(producto["descripcion"])}</p>
<div class="ficha-precio">{euros(producto["precio_centimos"])} <span>por unidad</span></div>
<p class="existencias">{"Quedan " + str(producto["stock"]) + " unidades" if producto["stock"] else "Sin existencias"}</p>
{aviso}{compra}<p class="ficha-nota">Precio y existencias de demostración.</p>
<a class="fuente" href="{html.escape(producto["fuente_url"], quote=True)}" target="_blank" rel="noopener noreferrer">Consultar ficha oficial ↗</a>
</div></div></main>{self.pie_tienda()}</body></html>"""
        self.responder(200, pagina)

    def mostrar_carrito(self, parametros):
        conexion = conectar()
        try:
            articulos = conexion.execute(
                "SELECT productos.id, productos.nombre, productos.precio_centimos, "
                "productos.stock, carritos.cantidad "
                "FROM carritos JOIN productos ON productos.id = carritos.producto_id "
                "WHERE carritos.sesion_id = ? AND productos.visible = 1 "
                "ORDER BY productos.id",
                (self.carrito_id,),
            ).fetchall()
        finally:
            conexion.close()
        filas = []
        total = 0
        for articulo in articulos:
            producto_id = articulo["id"]
            cantidad = articulo["cantidad"]
            total += articulo["precio_centimos"] * cantidad
            filas.append(f"""<article class="carrito-fila">
<a class="carrito-imagen" href="/producto?id={producto_id}"><img src="/imagenes/{IMAGENES.get(articulo["nombre"], "")}" alt="{html.escape(articulo["nombre"])}"></a>
<div class="carrito-producto"><span class="categoria">{html.escape(articulo["nombre"].split(" · ")[0])}</span><h2><a href="/producto?id={producto_id}">{html.escape(articulo["nombre"])}</a></h2>
<p>{euros(articulo["precio_centimos"])} por unidad · {articulo["stock"]} disponibles</p></div>
<form class="carrito-cantidad" method="post" action="/carrito/actualizar" aria-label="Cambiar unidades de {html.escape(articulo["nombre"])}">
<input type="hidden" name="producto_id" value="{producto_id}">
<button type="submit" name="cantidad" value="{cantidad - 1}" aria-label="Quitar una unidad" {"disabled" if cantidad <= 1 else ""}>−</button>
<output>{cantidad}</output>
<button type="submit" name="cantidad" value="{cantidad + 1}" aria-label="Añadir una unidad" {"disabled" if cantidad >= articulo["stock"] else ""}>+</button></form>
<form class="carrito-quitar" method="post" action="/carrito/actualizar">
<input type="hidden" name="producto_id" value="{producto_id}">
<input type="hidden" name="cantidad" value="0"><button type="submit">Eliminar</button></form>
<strong class="carrito-subtotal">{euros(articulo["precio_centimos"] * cantidad)}</strong>
</article>""")
        aviso = (
            '<p class="aviso aviso-error" role="alert">Algún artículo ya no tiene suficientes unidades. Ajusta la cantidad antes de confirmar.</p>'
            if parametros.get("aviso", [""])[0] == "stock" else ""
        )
        contenido = (
            f'{aviso}<div class="cart-layout"><div class="carrito-lista">{"".join(filas)}</div>'
            f'<aside class="carrito-final"><span class="eyebrow">RESUMEN DEL PEDIDO</span><p><span>Subtotal</span><strong>{euros(total)}</strong></p>'
            '<div class="linea-resumen"><span>Envío</span><span>No disponible en la demo</span></div>'
            '<form method="post" action="/carrito/comprar"><button type="submit">Confirmar pedido <span aria-hidden="true">↗</span></button></form>'
            '<small>La compra es una simulación. No se realiza ningún pago ni envío.</small></aside></div>'
            if filas else
            '<div class="carrito-vacio"><span class="vacio-icono" aria-hidden="true"><svg class="icono-carrito" viewBox="0 0 24 24"><path d="M3 4h2l2.2 11.1a2 2 0 0 0 2 1.6h8.5a2 2 0 0 0 1.9-1.4L21 9H7"/><circle cx="10" cy="20" r="1.2"/><circle cx="18" cy="20" r="1.2"/></svg></span><h2>Tu carrito está esperando.</h2><p>Añade una caja o un sobre y aparecerá aquí.</p><a class="boton-principal" href="/#catalogo">Explorar catálogo <span aria-hidden="true">↗</span></a></div>'
        )
        pagina = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Carrito — Umbral TCG</title><link rel="stylesheet" href="/recursos_web/estilos.css"></head>
<body>{self.cabecera_tienda()}
<main class="carrito"><a class="volver" href="/#catalogo">← Seguir explorando</a>
<p class="eyebrow">TU SELECCIÓN</p><h1>Tu carrito</h1><p class="carrito-intro">Revisa las unidades seleccionadas antes de confirmar el pedido de demostración.</p>{contenido}</main>
{self.pie_tienda()}</body></html>"""
        self.responder(200, pagina)

    def mostrar_contacto(self):
        pagina = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Contacto — Umbral TCG</title><link rel="stylesheet" href="/recursos_web/estilos.css"></head>
<body>{self.cabecera_tienda()}
<main class="contacto"><div class="contacto-intro"><a class="volver" href="/#catalogo">← Volver al catálogo</a>
<p class="eyebrow">HABLEMOS DE CARTAS</p><h1>Al otro lado del umbral.</h1>
<p>Umbral TCG es una tienda de demostración creada como proyecto de fin de ciclo. Aquí puedes explorar el catálogo y probar una compra simulada.</p></div>
<section class="contacto-tarjeta" aria-labelledby="contacto-titulo"><span class="contacto-icono" aria-hidden="true">✉</span>
<h2 id="contacto-titulo">Escríbenos</h2><p class="contacto-correo">hola@umbraltcg.example</p>
<p>Esta dirección es ficticia y solo muestra cómo sería el contacto de la futura tienda. Todavía no recibe mensajes.</p>
<div class="contacto-nota"><strong>Por ahora, una demostración.</strong><span>Los pedidos de esta web no se cobran ni se envían.</span></div></section></main>
{self.pie_tienda()}</body></html>"""
        self.responder(200, pagina)

    def mostrar_pedido(self, parametros):
        try:
            pedido_id = int(parametros.get("id", [""])[0])
        except ValueError:
            self.responder(404, "<h1>Pedido no encontrado</h1>")
            return
        conexion = conectar()
        try:
            lineas = conexion.execute(
                "SELECT pedidos.id, pedidos.creado_en, productos.nombre, "
                "lineas_pedido.cantidad, lineas_pedido.precio_unitario_centimos "
                "FROM pedidos JOIN lineas_pedido ON lineas_pedido.pedido_id = pedidos.id "
                "JOIN productos ON productos.id = lineas_pedido.producto_id "
                "WHERE pedidos.id = ? ORDER BY productos.id",
                (pedido_id,),
            ).fetchall()
        finally:
            conexion.close()
        if not lineas:
            self.responder(404, "<h1>Pedido no encontrado</h1>")
            return
        total = sum(linea["cantidad"] * linea["precio_unitario_centimos"] for linea in lineas)
        detalles = "".join(
            f'<div><span>{html.escape(linea["nombre"])}<br>'
            f'{linea["cantidad"]} {"unidad" if linea["cantidad"] == 1 else "unidades"} × '
            f'{euros(linea["precio_unitario_centimos"])}'
            f'</span><strong>{euros(linea["cantidad"] * linea["precio_unitario_centimos"])}</strong></div>'
            for linea in lineas
        )
        pagina = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pedido {pedido_id} confirmado — Umbral TCG</title><link rel="stylesheet" href="/recursos_web/estilos.css"></head>
<body>{self.cabecera_tienda()}
<main class="confirmacion"><div class="confirmacion-tarjeta"><span class="confirmacion-icono" aria-hidden="true">✓</span>
<p class="eyebrow">COMPRA DE DEMOSTRACIÓN</p><h1>Pedido confirmado</h1>
<p class="confirmacion-intro">Se ha guardado el pedido y se han descontado las unidades compradas del stock.</p>
<div class="resumen-pedido"><div><span>Número de pedido</span><strong>#{pedido_id}</strong></div>
{detalles}
<div class="resumen-total"><span>Total</span><strong>{euros(total)}</strong></div></div>
<p class="confirmacion-nota">Esta compra es una simulación local. No se realiza ningún pago ni envío.</p>
<a class="confirmacion-volver" href="/#catalogo">Volver al catálogo <span aria-hidden="true">↗</span></a>
</div></main>{self.pie_tienda()}</body></html>"""
        self.responder(200, pagina)

    def do_GET(self):
        ruta = urlsplit(self.path)
        if ruta.path in ("/recursos_web/estilos.css", "/recursos_web/interacciones.js"):
            nombre_archivo = ruta.path.rsplit("/", 1)[-1]
            tipo = "text/css; charset=utf-8" if nombre_archivo.endswith(".css") else "text/javascript; charset=utf-8"
            self.responder(200, (ROOT / "recursos_web" / nombre_archivo).read_text(encoding="utf-8"), tipo)
            return
        imagen = ruta.path.removeprefix("/imagenes/")
        if ruta.path.startswith("/imagenes/") and imagen in set(IMAGENES.values()) | IMAGENES_MARCA:
            datos = (ROOT / "imagenes" / imagen).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(datos)))
            self.end_headers()
            self.wfile.write(datos)
            return
        self.iniciar_sesion()
        if ruta.path == "/contacto":
            self.mostrar_contacto()
            return
        if ruta.path == "/carrito":
            self.mostrar_carrito(parse_qs(ruta.query))
            return
        if ruta.path == "/producto":
            self.mostrar_producto(parse_qs(ruta.query))
            return
        if ruta.path == "/pedido":
            self.mostrar_pedido(parse_qs(ruta.query))
            return
        if ruta.path != "/":
            self.responder(404, "<h1>Página no encontrada</h1>")
            return

        conexion = conectar()
        try:
            productos = conexion.execute(
                "SELECT productos.id, productos.nombre, productos.precio_centimos, "
                "productos.stock, productos.descripcion, productos.idioma, productos.formato, "
                "productos.fuente_url, categorias.nombre AS categoria "
                "FROM productos JOIN categorias ON categorias.id = productos.categoria_id "
                "WHERE productos.visible = 1 ORDER BY productos.id"
            ).fetchall()
        finally:
            conexion.close()
        aviso = {
            "ok": "Pedido confirmado. El stock se ha actualizado.",
            "agotado": "Ese producto se ha agotado.",
            "anadido": "Añadido al carrito. Tu selección ya está actualizada.",
        }.get(parse_qs(ruta.query).get("aviso", [""])[0], "")
        tarjetas = []
        for producto in productos:
            nombre = html.escape(producto["nombre"])
            categoria = html.escape(producto["categoria"])
            descripcion = html.escape(producto["descripcion"])
            idioma = html.escape(producto["idioma"])
            formato = html.escape(producto["formato"])
            fuente = html.escape(producto["fuente_url"], quote=True)
            imagen = IMAGENES.get(producto["nombre"], "")
            descripcion_imagen = f"Imagen de la expansión {nombre}" if producto["formato"] == "Caja" else nombre
            stock = producto["stock"]
            estado_stock = f'<span class="stock-chip">{stock} disponibles</span>' if stock else '<span class="stock-chip agotado">Agotado</span>'
            boton = (
                f'<form class="compra-rapida" method="post" action="/carrito/agregar">'
                f'<input type="hidden" name="producto_id" value="{producto["id"]}"><input type="hidden" name="origen" value="catalogo">'
                f'<label class="solo-lectores" for="cantidad-{producto["id"]}">Unidades de {nombre}</label>'
                f'<input id="cantidad-{producto["id"]}" class="cantidad-entrada" type="number" name="cantidad" min="1" max="{stock}" value="1" required>'
                f'<button type="submit" aria-label="Añadir {nombre} al carrito">Añadir <span aria-hidden="true">＋</span></button></form>'
                if stock else '<span class="sin-stock">Agotado</span>'
            )
            insignia = "30.º aniversario" if "aniversario" in categoria.casefold() else ("Colección japonesa" if idioma == "Japonés" else "Edición especial")
            tarjetas.append(
                f'<article class="tarjeta" data-reveal><div class="producto-visual">'
                f'<a class="enlace-visual" href="/producto?id={producto["id"]}" aria-label="Ver {nombre}">'
                f'<div class="visual-arco" aria-hidden="true"></div>'
                f'<img class="foto-producto" src="/imagenes/{imagen}" alt="{descripcion_imagen}" loading="lazy"></a>'
                f'<span class="etiqueta-producto">{html.escape(insignia)}</span><button class="favorito" type="button" data-favorito="{producto["id"]}" aria-label="Guardar {nombre}" aria-pressed="false">♡</button></div>'
                f'<div class="tarjeta-cuerpo"><div class="tarjeta-meta"><span class="categoria">{categoria}</span>{estado_stock}</div>'
                f'<h3><a href="/producto?id={producto["id"]}">{nombre}</a></h3><p class="detalle">{idioma} <span aria-hidden="true">·</span> {formato}</p>'
                f'<p class="descripcion">{descripcion}</p>'
                + ('<p class="imagen-nota">Imagen de la expansión; producto: caja.</p>' if formato == 'Caja' else '') +
                f'<div class="tarjeta-pie"><div class="precio">{euros(producto["precio_centimos"])}<small>por unidad</small></div>'
                f'<a class="ver-detalle" href="/producto?id={producto["id"]}" aria-label="Ver detalles de {nombre}">Detalles <span aria-hidden="true">↗</span></a></div>'
                f'{boton}</div></article>'
            )
        pagina = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Umbral — Tienda TCG</title><link rel="stylesheet" href="/recursos_web/estilos.css"></head>
<body>{self.cabecera_tienda()}
<main><section class="hero" aria-labelledby="titulo-portada"><div class="hero-contenido"><p class="eyebrow"><span class="punto-vivo" aria-hidden="true"></span> COLECCIONA LO QUE TE MUEVE</p>
<h1 id="titulo-portada">Hay historias que empiezan <em>con una carta.</em></h1>
<p class="hero-texto">Descubre sobres y cajas Pokémon TCG elegidos para quienes disfrutan cada hallazgo, cada idioma y cada colección.</p>
<div class="hero-acciones"><a class="boton-principal" href="#catalogo">Explorar productos <span aria-hidden="true">↘</span></a><a class="enlace-hero" href="#selecciones">Ver colecciones</a></div>
<div class="hero-confianza"><span>✦ Selección para coleccionistas</span><span>✦ Stock de demostración</span></div></div>
<div class="hero-arte" aria-label="Identidad de Umbral TCG"><div class="hero-emblema">
<span class="hero-orbita" aria-hidden="true"></span><img class="hero-logo" src="/imagenes/logo-umbral.png" alt="">
<span class="hero-marca">UMBRAL <b>TCG</b></span><span class="hero-lema">CARTAS · COLECCIÓN · DESCUBRIMIENTO</span>
</div></div></section>
<section class="beneficios" aria-label="Información de compra"><div data-reveal><span aria-hidden="true">◈</span><p><strong>Catálogo cuidado</strong><small>Ocho productos seleccionados</small></p></div><div data-reveal><span aria-hidden="true">◉</span><p><strong>Stock visible</strong><small>Unidades de demostración</small></p></div><div data-reveal><span aria-hidden="true">◇</span><p><strong>Compra simulada</strong><small>Sin pagos ni envíos reales</small></p></div></section>
<section class="selecciones" id="selecciones"><div class="seccion-cabecera"><div><p class="eyebrow">EXPLORA A TU MANERA</p><h2>Busca tu siguiente<br><em>hallazgo.</em></h2></div><p>Elige una colección<br>y empieza a descubrir.</p></div>
<div class="colecciones-grid"><a href="/?categoria=30.%C2%BA%20aniversario#catalogo" data-categoria="30.º aniversario" class="coleccion-tarjeta coleccion-aniversario" data-reveal><span class="coleccion-index">01 / CELEBRACIÓN</span><span class="coleccion-icono" aria-hidden="true">✦</span><h3>30.º aniversario</h3><span class="coleccion-enlace">Explorar colección <b aria-hidden="true">↗</b></span></a><a href="/?categoria=Cajas%20japonesas#catalogo" data-categoria="Cajas japonesas" class="coleccion-tarjeta coleccion-cajas" data-reveal><span class="coleccion-index">02 / JAPÓN</span><span class="coleccion-icono" aria-hidden="true">月</span><h3>Cajas japonesas</h3><span class="coleccion-enlace">Ver booster boxes <b aria-hidden="true">↗</b></span></a><a href="/?categoria=Sobres%20japoneses#catalogo" data-categoria="Sobres japoneses" class="coleccion-tarjeta coleccion-sobres" data-reveal><span class="coleccion-index">03 / SOBRES</span><span class="coleccion-icono" aria-hidden="true">✧</span><h3>Sobres japoneses</h3><span class="coleccion-enlace">Encontrar sobres <b aria-hidden="true">↗</b></span></a></div></section>
<section class="catalogo" id="catalogo"><div class="seccion-cabecera"><div><p class="eyebrow">UMBRAL SELECCIONA</p>
<h2>Descubre el catálogo.</h2></div><p>Productos, idiomas y formatos<br>para coleccionar a tu ritmo.</p></div>
{f'<p class="aviso" role="status">{aviso}</p>' if aviso else ""}
<div class="filtros-catalogo" aria-label="Buscar y filtrar productos"><div class="filtros-intro"><span>FILTRAR POR</span><div class="filtros-categorias" id="filtros-categorias" aria-label="Filtrar por categoría"></div></div><label class="busqueda-catalogo"><span class="solo-lectores">Buscar en la colección</span><input id="buscar-producto" type="search" placeholder="Filtrar productos…" autocomplete="off"><span aria-hidden="true">⌕</span></label><p id="resultado-catalogo" aria-live="polite"></p></div>
<div class="cuadricula">{"".join(tarjetas)}</div></section></main>
<section class="nota-tienda"><div><span class="eyebrow">UN PROYECTO HECHO CON CARIÑO</span><h2>Lo bonito está en<br><em>seguir descubriendo.</em></h2></div><p>Umbral TCG nace de una afición por coleccionar Pokémon y del interés por el mundo de las tiendas TCG. Explora el catálogo, prueba el carrito y descubre cómo funciona esta tienda local de demostración.</p><a href="/contacto">Conoce Umbral <span aria-hidden="true">↗</span></a></section>
{self.pie_tienda()}
</body></html>"""
        self.responder(200, pagina)

    def do_POST(self):
        ruta = urlsplit(self.path).path
        if ruta not in ("/comprar", "/carrito/agregar", "/carrito/actualizar", "/carrito/comprar"):
            self.responder(404, "<h1>Página no encontrada</h1>")
            return
        self.iniciar_sesion()
        try:
            largo = int(self.headers.get("Content-Length", "0"))
            if largo < 0 or largo > 1024:
                raise ValueError
            datos = parse_qs(self.rfile.read(largo).decode("utf-8"))
            origen = datos.get("origen", [""])[0]
            if ruta != "/carrito/comprar":
                producto_id = int(datos["producto_id"][0])
                cantidad = int(datos.get("cantidad", ["1"])[0])
                if cantidad < 0 or cantidad > 99 or (cantidad == 0 and ruta != "/carrito/actualizar"):
                    raise ValueError
        except (ValueError, KeyError, IndexError, UnicodeDecodeError):
            self.responder(400, "<h1>Producto inválido</h1>")
            return
        conexion = conectar()
        try:
            conexion.execute("BEGIN IMMEDIATE")
            if ruta == "/carrito/agregar":
                producto = conexion.execute(
                    "SELECT stock FROM productos WHERE id = ? AND visible = 1", (producto_id,)
                ).fetchone()
                actual = conexion.execute(
                    "SELECT cantidad FROM carritos WHERE sesion_id = ? AND producto_id = ?",
                    (self.carrito_id, producto_id),
                ).fetchone()
                nueva_cantidad = cantidad + (actual["cantidad"] if actual else 0)
                if producto is None or nueva_cantidad > producto["stock"]:
                    conexion.rollback()
                    self.redirigir(f"/producto?id={producto_id}&aviso=agotado")
                    return
                conexion.execute(
                    "INSERT INTO carritos (sesion_id, producto_id, cantidad) VALUES (?, ?, ?) "
                    "ON CONFLICT (sesion_id, producto_id) DO UPDATE SET cantidad = excluded.cantidad",
                    (self.carrito_id, producto_id, nueva_cantidad),
                )
                conexion.commit()
                self.redirigir(
                    f"/producto?id={producto_id}&aviso=anadido" if origen == "ficha"
                    else "/?aviso=anadido#catalogo"
                )
                return
            if ruta == "/carrito/actualizar":
                if cantidad == 0:
                    conexion.execute(
                        "DELETE FROM carritos WHERE sesion_id = ? AND producto_id = ?",
                        (self.carrito_id, producto_id),
                    )
                else:
                    producto = conexion.execute(
                        "SELECT stock FROM productos WHERE id = ? AND visible = 1", (producto_id,)
                    ).fetchone()
                    if producto is None or cantidad > producto["stock"]:
                        conexion.rollback()
                        self.redirigir("/carrito?aviso=stock")
                        return
                    conexion.execute(
                        "UPDATE carritos SET cantidad = ? WHERE sesion_id = ? AND producto_id = ?",
                        (cantidad, self.carrito_id, producto_id),
                    )
                conexion.commit()
                self.redirigir("/carrito")
                return
            if ruta == "/carrito/comprar":
                articulos = conexion.execute(
                    "SELECT carritos.producto_id, carritos.cantidad, productos.precio_centimos "
                    "FROM carritos JOIN productos ON productos.id = carritos.producto_id "
                    "WHERE carritos.sesion_id = ? AND productos.visible = 1",
                    (self.carrito_id,),
                ).fetchall()
                if not articulos:
                    conexion.rollback()
                    self.redirigir("/carrito")
                    return
                for articulo in articulos:
                    cambio = conexion.execute(
                        "UPDATE productos SET stock = stock - ? "
                        "WHERE id = ? AND stock >= ? AND visible = 1",
                        (articulo["cantidad"], articulo["producto_id"], articulo["cantidad"]),
                    )
                    if not cambio.rowcount:
                        conexion.rollback()
                        self.redirigir("/carrito?aviso=stock")
                        return
                pedido = conexion.execute("INSERT INTO pedidos DEFAULT VALUES")
                conexion.executemany(
                    "INSERT INTO lineas_pedido "
                    "(pedido_id, producto_id, cantidad, precio_unitario_centimos) "
                    "VALUES (?, ?, ?, ?)",
                    [(pedido.lastrowid, a["producto_id"], a["cantidad"], a["precio_centimos"])
                     for a in articulos],
                )
                conexion.execute("DELETE FROM carritos WHERE sesion_id = ?", (self.carrito_id,))
                conexion.commit()
                self.redirigir(f"/pedido?id={pedido.lastrowid}")
                return
            cambio = conexion.execute(
                "UPDATE productos SET stock = stock - ? "
                "WHERE id = ? AND stock >= ? AND visible = 1",
                (cantidad, producto_id, cantidad),
            )
            if not cambio.rowcount:
                conexion.rollback()
                self.redirigir(f"/producto?id={producto_id}&aviso=agotado")
                return
            pedido = conexion.execute("INSERT INTO pedidos DEFAULT VALUES")
            conexion.execute(
                "INSERT INTO lineas_pedido "
                "(pedido_id, producto_id, cantidad, precio_unitario_centimos) "
                "SELECT ?, id, ?, precio_centimos FROM productos WHERE id = ?",
                (pedido.lastrowid, cantidad, producto_id),
            )
            conexion.commit()
            self.redirigir(f"/pedido?id={pedido.lastrowid}")
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()


if __name__ == "__main__":
    # pythonw no tiene consola: el servidor HTTP necesita un destino para sus registros.
    if sys.stderr is None:
        sys.stderr = open(ROOT / "servidor_tienda_error.log", "a", encoding="utf-8")
    if sys.stdout is None:
        sys.stdout = open(ROOT / "servidor_tienda.log", "a", encoding="utf-8")
    try:
        preparar_base()
        puerto = int(os.environ.get("UMBRAL_PORT", "8000"))
        servidor = ServidorTienda(("127.0.0.1", puerto), Tienda)
    except OSError as error:
        if error.errno == errno.EADDRINUSE or getattr(error, "winerror", None) == 10048:
            mensaje = f"El puerto {puerto} ya está ocupado."
        else:
            mensaje = str(error)
        (ROOT / "servidor_tienda_error.log").write_text(mensaje + "\n", encoding="utf-8")
        sys.exit(1)
    except Exception:
        (ROOT / "servidor_tienda_error.log").write_text(traceback.format_exc(), encoding="utf-8")
        sys.exit(1)
    (ROOT / "servidor_tienda_error.log").write_text("", encoding="utf-8")
    (ROOT / "servidor_tienda.log").write_text(f"Tienda disponible en http://127.0.0.1:{puerto}\n", encoding="utf-8")
    servidor.serve_forever()

