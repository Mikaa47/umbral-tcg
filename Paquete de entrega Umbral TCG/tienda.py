"""Catálogo local de la tienda TCG. Ejecutar con: python tienda.py"""

import html
import re
import secrets
import sqlite3
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


ROOT = Path(__file__).parent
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


class Tienda(BaseHTTPRequestHandler):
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
        aviso_imagen = '<span class="visual-aviso">Imagen de la expansión</span>' if producto["formato"] == "Caja" else ""
        compra = (
            f'<form method="post" action="/comprar">'
            f'<input type="hidden" name="producto_id" value="{producto_id}">'
            f'<label class="cantidad-etiqueta" for="cantidad">Unidades <span>Máximo {producto["stock"]}</span></label>'
            f'<input class="cantidad-entrada" id="cantidad" type="number" name="cantidad" min="1" max="{producto["stock"]}" value="1" required>'
            '<button type="submit" formaction="/carrito/agregar">Añadir al carrito <span aria-hidden="true">↗</span></button>'
            '<button class="boton-secundario" type="submit">Comprar ahora</button>'
            '</form>'
            if producto["stock"] else '<p class="sin-stock">Agotado</p>'
        )
        aviso = (
            '<p class="aviso aviso-error" role="alert">No quedan tantas unidades. Consulta las existencias y prueba de nuevo.</p>'
            if parametros.get("aviso", [""])[0] == "agotado" else ""
        )
        pagina = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{nombre} — Umbral TCG</title><link rel="stylesheet" href="/estilos.css"></head>
<body><header class="cabecera"><a class="marca" href="/"><img src="/imagenes/logo-umbral.png" alt="">
<span>UMBRAL<small>TCG</small></span></a><nav class="menu"><a href="/#catalogo">Catálogo</a><a href="/carrito">Carrito</a><a href="/contacto">Contacto</a></nav><span class="cabecera-estado">Tienda de demostración</span></header>
<main class="ficha"><a class="volver" href="/#catalogo">← Volver al catálogo</a>
<div class="ficha-contenido"><div class="ficha-visual producto-visual"><div class="visual-arco" aria-hidden="true"></div>
<img class="foto-producto" src="/imagenes/{imagen}" alt="{nombre}">
<span class="sello-umbral" aria-label="Umbral TCG"><img src="/imagenes/logo-umbral.png" alt=""></span>
{aviso_imagen}</div><div class="ficha-info">
<p class="eyebrow">{html.escape(producto["categoria"])}</p><h1>{nombre}</h1>
<p class="ficha-meta">{html.escape(producto["idioma"])} · {html.escape(producto["formato"])}</p>
<p class="ficha-descripcion">{html.escape(producto["descripcion"])}</p>
<div class="ficha-precio">{euros(producto["precio_centimos"])} <span>por unidad</span></div>
<p class="existencias">{"Quedan " + str(producto["stock"]) + " unidades" if producto["stock"] else "Sin existencias"}</p>
{aviso}{compra}<p class="ficha-nota">Precio y existencias de demostración.</p>
<a class="fuente" href="{html.escape(producto["fuente_url"], quote=True)}" target="_blank" rel="noopener noreferrer">Consultar ficha oficial ↗</a>
</div></div></main><footer>UMBRAL TCG <span>Proyecto de tienda online · Demostración local</span></footer></body></html>"""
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
<img src="/imagenes/{IMAGENES.get(articulo["nombre"], "")}" alt="">
<div class="carrito-producto"><h2>{html.escape(articulo["nombre"])}</h2>
<p>{euros(articulo["precio_centimos"])} por unidad · Disponibles: {articulo["stock"]}</p></div>
<form class="carrito-cantidad" method="post" action="/carrito/actualizar">
<input type="hidden" name="producto_id" value="{producto_id}">
<label for="cantidad-{producto_id}">Unidades</label>
<input id="cantidad-{producto_id}" type="number" name="cantidad" min="1" max="{articulo["stock"]}" value="{cantidad}" required>
<button type="submit">Actualizar</button></form>
<form class="carrito-quitar" method="post" action="/carrito/actualizar">
<input type="hidden" name="producto_id" value="{producto_id}">
<input type="hidden" name="cantidad" value="0"><button type="submit">Quitar</button></form>
<strong class="carrito-subtotal">{euros(articulo["precio_centimos"] * cantidad)}</strong>
</article>""")
        aviso = (
            '<p class="aviso aviso-error" role="alert">Algún artículo ya no tiene suficientes unidades. Ajusta la cantidad antes de confirmar.</p>'
            if parametros.get("aviso", [""])[0] == "stock" else ""
        )
        contenido = (
            f'{aviso}<div class="carrito-lista">{"".join(filas)}</div>'
            f'<div class="carrito-final"><p>Total <strong>{euros(total)}</strong></p>'
            '<form method="post" action="/carrito/comprar"><button type="submit">Confirmar pedido <span aria-hidden="true">↗</span></button></form>'
            '<small>Compra de demostración. No se realiza ningún pago.</small></div>'
            if filas else
            '<p class="carrito-vacio">Tu carrito está vacío. Elige un producto del catálogo para empezar.</p>'
        )
        pagina = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Carrito — Umbral TCG</title><link rel="stylesheet" href="/estilos.css"></head>
<body><header class="cabecera"><a class="marca" href="/"><img src="/imagenes/logo-umbral.png" alt="">
<span>UMBRAL<small>TCG</small></span></a><nav class="menu"><a href="/#catalogo">Catálogo</a><a href="/carrito" aria-current="page">Carrito</a><a href="/contacto">Contacto</a></nav><span class="cabecera-estado">Tienda de demostración</span></header>
<main class="carrito"><a class="volver" href="/#catalogo">← Seguir explorando</a>
<p class="eyebrow">TU SELECCIÓN</p><h1>Tu carrito</h1>{contenido}</main>
<footer>UMBRAL TCG <span>Proyecto de tienda online · Demostración local</span></footer></body></html>"""
        self.responder(200, pagina)

    def mostrar_contacto(self):
        pagina = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Contacto — Umbral TCG</title><link rel="stylesheet" href="/estilos.css"></head>
<body><header class="cabecera"><a class="marca" href="/"><img src="/imagenes/logo-umbral.png" alt="">
<span>UMBRAL<small>TCG</small></span></a><nav class="menu"><a href="/#catalogo">Catálogo</a><a href="/carrito">Carrito</a><a href="/contacto" aria-current="page">Contacto</a></nav><span class="cabecera-estado">Tienda de demostración</span></header>
<main class="contacto"><div class="contacto-intro"><a class="volver" href="/#catalogo">← Volver al catálogo</a>
<p class="eyebrow">HABLEMOS DE CARTAS</p><h1>Al otro lado del umbral.</h1>
<p>Umbral TCG es una tienda de demostración creada como proyecto de fin de ciclo. Aquí puedes explorar el catálogo y probar una compra simulada.</p></div>
<section class="contacto-tarjeta" aria-labelledby="contacto-titulo"><span class="contacto-icono" aria-hidden="true">✉</span>
<h2 id="contacto-titulo">Escríbenos</h2><p class="contacto-correo">hola@umbraltcg.example</p>
<p>Esta dirección es ficticia y solo muestra cómo sería el contacto de la futura tienda. Todavía no recibe mensajes.</p>
<div class="contacto-nota"><strong>Por ahora, una demostración.</strong><span>Los pedidos de esta web no se cobran ni se envían.</span></div></section></main>
<footer>UMBRAL TCG <span>Proyecto de tienda online · Demostración local</span></footer></body></html>"""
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
<title>Pedido {pedido_id} confirmado — Umbral TCG</title><link rel="stylesheet" href="/estilos.css"></head>
<body><header class="cabecera"><a class="marca" href="/"><img src="/imagenes/logo-umbral.png" alt="">
<span>UMBRAL<small>TCG</small></span></a><nav class="menu"><a href="/#catalogo">Catálogo</a><a href="/carrito">Carrito</a><a href="/contacto">Contacto</a></nav><span class="cabecera-estado">Tienda de demostración</span></header>
<main class="confirmacion"><div class="confirmacion-tarjeta"><span class="confirmacion-icono" aria-hidden="true">✓</span>
<p class="eyebrow">COMPRA DE DEMOSTRACIÓN</p><h1>Pedido confirmado</h1>
<p class="confirmacion-intro">Se ha guardado el pedido y se han descontado las unidades compradas del stock.</p>
<div class="resumen-pedido"><div><span>Número de pedido</span><strong>#{pedido_id}</strong></div>
{detalles}
<div class="resumen-total"><span>Total</span><strong>{euros(total)}</strong></div></div>
<p class="confirmacion-nota">Esta compra es una simulación local. No se realiza ningún pago ni envío.</p>
<a class="confirmacion-volver" href="/#catalogo">Volver al catálogo <span aria-hidden="true">↗</span></a>
</div></main><footer>UMBRAL TCG <span>Proyecto de tienda online · Demostración local</span></footer></body></html>"""
        self.responder(200, pagina)

    def do_GET(self):
        ruta = urlsplit(self.path)
        if ruta.path == "/estilos.css":
            self.responder(200, (ROOT / "estilos.css").read_text(encoding="utf-8"), "text/css; charset=utf-8")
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
            boton = (
                f'<a class="enlace-compra" href="/producto?id={producto["id"]}">'
                'Elegir unidades <span aria-hidden="true">↗</span></a>'
                if stock else '<span class="sin-stock">Agotado</span>'
            )
            tarjetas.append(
                f'<article class="tarjeta"><a class="producto-visual" href="/producto?id={producto["id"]}">'
                f'<div class="visual-arco" aria-hidden="true"></div>'
                f'<img class="foto-producto" src="/imagenes/{imagen}" alt="{descripcion_imagen}" loading="lazy">'
                f'<span class="sello-umbral" aria-label="Umbral TCG"><img src="/imagenes/logo-umbral.png" alt=""></span>'
                f'{"<span class=visual-aviso>Imagen de la expansión</span>" if producto["formato"] == "Caja" else ""}</a>'
                f'<div class="tarjeta-cuerpo"><span class="categoria">{categoria}</span>'
                f'<h3><a href="/producto?id={producto["id"]}">{nombre}</a></h3><p class="detalle">{idioma} · {formato}</p>'
                f'<p class="descripcion">{descripcion}</p>'
                f'<a class="fuente" href="{fuente}" target="_blank" rel="noopener noreferrer">Ficha oficial ↗</a>'
                f'<div class="precio">{euros(producto["precio_centimos"])}</div>'
                f'<p class="existencias">{"Quedan " + str(stock) + " unidades" if stock else "Sin existencias"}</p>'
                f'{boton}</div></article>'
            )
        pagina = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Umbral — Tienda TCG</title><link rel="stylesheet" href="/estilos.css"></head>
<body><header class="cabecera"><a class="marca" href="/"><img src="/imagenes/logo-umbral.png" alt=""><span>UMBRAL<small>TCG</small></span></a>
<span class="cabecera-texto">Cartas, colección y juego</span><nav class="menu"><a href="#catalogo">Catálogo</a><a href="/carrito">Carrito</a><a href="/contacto">Contacto</a></nav><span class="cabecera-estado">Tienda de demostración</span></header>
<main><section class="hero"><div><p class="eyebrow">TU PRÓXIMO HALLAZGO</p>
<h1>Abre la puerta a <em>otra historia.</em></h1>
<p class="hero-texto">Sobres y cajas para empezar una colección o seguir la que ya tienes.</p>
<a class="enlace-hero" href="#catalogo">Explorar catálogo <span aria-hidden="true">↘</span></a></div>
<div class="hero-arte"><div class="hero-anillo" aria-hidden="true"></div>
<img class="hero-producto" src="/imagenes/aniversario-es.png" alt="Lote de seis sobres Celebración 30.º Aniversario en español">
<span class="hero-sello" aria-label="Selección Umbral TCG"><img src="/imagenes/logo-umbral.png" alt=""><span>SELECCIÓN UMBRAL</span></span></div></section>
<section class="catalogo" id="catalogo"><div class="seccion-cabecera"><div><p class="eyebrow">LA COLECCIÓN</p>
<h2>Descubre el catálogo</h2></div><p>Precios y existencias de demostración</p></div>
{f'<p class="aviso" role="status">{aviso}</p>' if aviso else ""}
<div class="filtros-catalogo" aria-label="Buscar y filtrar productos"><label class="busqueda-catalogo">Buscar en la colección<input id="buscar-producto" type="search" placeholder="Nombre, expansión o idioma" autocomplete="off"></label><div class="filtros-categorias" id="filtros-categorias" aria-label="Filtrar por categoría"></div><p id="resultado-catalogo" aria-live="polite"></p></div>
<div class="cuadricula">{"".join(tarjetas)}</div></section></main>
<footer>UMBRAL TCG <span>Proyecto de tienda online · Demostración local</span></footer>
<script>
const tarjetasCatalogo=[...document.querySelectorAll('.tarjeta')];
const campoBusqueda=document.querySelector('#buscar-producto');
const barraFiltros=document.querySelector('#filtros-categorias');
const salidaResultados=document.querySelector('#resultado-catalogo');
let filtroActivo='Todas';
const categorias=[...new Set(tarjetasCatalogo.map(t=>t.querySelector('.categoria')?.textContent.trim()).filter(Boolean))];
['Todas',...categorias].forEach(categoria=>{{const boton=document.createElement('button');boton.type='button';boton.className='filtro-categoria';boton.textContent=categoria;boton.setAttribute('aria-pressed',categoria==='Todas'?'true':'false');boton.addEventListener('click',()=>{{filtroActivo=categoria;barraFiltros.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b===boton)));actualizarCatalogo()}});barraFiltros.append(boton)}});
function actualizarCatalogo(){{const consulta=campoBusqueda.value.trim().toLocaleLowerCase('es');let visibles=0;tarjetasCatalogo.forEach(t=>{{const categoria=t.querySelector('.categoria')?.textContent.trim()||'';const coincideCategoria=filtroActivo==='Todas'||categoria===filtroActivo;const coincideTexto=t.textContent.toLocaleLowerCase('es').includes(consulta);const mostrar=coincideCategoria&&coincideTexto;t.hidden=!mostrar;if(mostrar)visibles++}});salidaResultados.textContent=visibles===1?'1 producto':`${{visibles}} productos`}}
campoBusqueda.addEventListener('input',actualizarCatalogo);actualizarCatalogo();
</script></body></html>"""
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
                self.redirigir("/carrito")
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
    preparar_base()
    print("Tienda disponible en http://localhost:8000")
    ThreadingHTTPServer(("localhost", 8000), Tienda).serve_forever()
