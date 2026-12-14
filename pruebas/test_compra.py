"""Comprueba la compra completa con una base de datos temporal."""

import tempfile
import threading
import unittest
from contextlib import closing
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.parse import urlencode
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener, urlopen
from http.server import ThreadingHTTPServer

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tienda


class CompraCompleta(unittest.TestCase):
    def test_carrito_reune_productos_en_un_pedido(self):
        with tempfile.TemporaryDirectory() as carpeta:
            base_original = tienda.DATABASE
            tienda.DATABASE = Path(carpeta) / "tienda.sqlite3"
            servidor = None
            try:
                tienda.preparar_base()
                with closing(tienda.conectar()) as conexion:
                    productos = conexion.execute(
                        "SELECT id, nombre, stock, precio_centimos FROM productos "
                        "WHERE visible = 1 ORDER BY id LIMIT 2"
                    ).fetchall()
                servidor = ThreadingHTTPServer(("127.0.0.1", 0), tienda.Tienda)
                threading.Thread(target=servidor.serve_forever, daemon=True).start()
                url = f"http://127.0.0.1:{servidor.server_port}"
                navegador = build_opener(HTTPCookieProcessor(CookieJar()))

                def enviar(ruta, datos):
                    return navegador.open(Request(
                        url + ruta, data=urlencode(datos).encode(), method="POST"
                    ))

                for producto, cantidad in zip(productos, (2, 1)):
                    enviar("/carrito/agregar", {
                        "producto_id": producto["id"], "cantidad": cantidad,
                    })
                carrito = navegador.open(url + "/carrito").read().decode()
                self.assertIn(productos[0]["nombre"], carrito)
                self.assertIn("Confirmar pedido", carrito)
                with closing(tienda.conectar()) as conexion:
                    conexion.execute(
                        "UPDATE productos SET stock = 0 WHERE id = ?", (productos[1]["id"],)
                    )
                    conexion.commit()
                fallo = enviar("/carrito/comprar", {})
                self.assertIn("no tiene suficientes unidades", fallo.read().decode())
                with closing(tienda.conectar()) as conexion:
                    self.assertEqual(conexion.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0], 0)
                    self.assertEqual(conexion.execute(
                        "SELECT stock FROM productos WHERE id = ?", (productos[0]["id"],)
                    ).fetchone()[0], productos[0]["stock"])
                    conexion.execute(
                        "UPDATE productos SET stock = ? WHERE id = ?",
                        (productos[1]["stock"], productos[1]["id"]),
                    )
                    conexion.commit()
                respuesta = enviar("/carrito/comprar", {})
                contenido = respuesta.read().decode()
                self.assertIn("Pedido confirmado", contenido)
                self.assertIn("2 unidades", contenido)
                self.assertEqual(respuesta.url.count("/pedido?id="), 1)
                with closing(tienda.conectar()) as conexion:
                    lineas = conexion.execute(
                        "SELECT producto_id, cantidad FROM lineas_pedido ORDER BY producto_id"
                    ).fetchall()
                    self.assertEqual(conexion.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0], 1)
                    self.assertEqual(conexion.execute("SELECT COUNT(*) FROM carritos").fetchone()[0], 0)
                    for producto, cantidad in zip(productos, (2, 1)):
                        self.assertEqual(conexion.execute(
                            "SELECT stock FROM productos WHERE id = ?", (producto["id"],)
                        ).fetchone()[0], producto["stock"] - cantidad)
                self.assertEqual([(x["producto_id"], x["cantidad"]) for x in lineas],
                                 [(productos[0]["id"], 2), (productos[1]["id"], 1)])
            finally:
                if servidor:
                    servidor.shutdown()
                    servidor.server_close()
                tienda.DATABASE = base_original

    def test_pedido_guarda_una_linea_y_descuenta_la_cantidad_elegida(self):
        with tempfile.TemporaryDirectory() as carpeta:
            base_original = tienda.DATABASE
            tienda.DATABASE = Path(carpeta) / "tienda.sqlite3"
            servidor = None
            try:
                tienda.preparar_base()
                with closing(tienda.conectar()) as conexion:
                    producto = conexion.execute(
                        "SELECT id, stock FROM productos WHERE visible = 1 ORDER BY id LIMIT 1"
                    ).fetchone()
                servidor = ThreadingHTTPServer(("127.0.0.1", 0), tienda.Tienda)
                hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
                hilo.start()
                url = f"http://127.0.0.1:{servidor.server_port}"
                catalogo = urlopen(url).read().decode()
                self.assertEqual(catalogo.count('class="compra-rapida"'), 8)
                with closing(tienda.conectar()) as conexion:
                    disponibles = conexion.execute(
                        "SELECT id, stock FROM productos WHERE visible = 1"
                    ).fetchall()
                for articulo in disponibles:
                    ficha = urlopen(url + f"/producto?id={articulo['id']}").read().decode()
                    self.assertIn('name="cantidad"', ficha)
                    self.assertIn(f'max="{articulo["stock"]}"', ficha)
                peticion = Request(
                    url + "/comprar",
                    data=urlencode({"producto_id": producto["id"], "cantidad": 2}).encode(),
                    method="POST",
                )
                respuesta = urlopen(peticion)
                self.assertEqual(respuesta.status, 200)
                contenido = respuesta.read().decode()
                self.assertIn("Pedido confirmado", contenido)
                self.assertIn("2 unidades", contenido)
                self.assertIn("/pedido?id=", respuesta.url)
                with closing(tienda.conectar()) as conexion:
                    stock_final = conexion.execute(
                        "SELECT stock FROM productos WHERE id = ?", (producto["id"],)
                    ).fetchone()[0]
                    lineas = conexion.execute(
                        "SELECT pedido_id, cantidad, precio_unitario_centimos "
                        "FROM lineas_pedido"
                    ).fetchall()
                self.assertEqual(stock_final, producto["stock"] - 2)
                self.assertEqual(len(lineas), 1)
                self.assertEqual(lineas[0]["cantidad"], 2)
                self.assertGreater(lineas[0]["precio_unitario_centimos"], 0)
                sin_stock = Request(
                    url + "/comprar",
                    data=urlencode({"producto_id": producto["id"], "cantidad": stock_final + 1}).encode(),
                    method="POST",
                )
                respuesta = urlopen(sin_stock)
                self.assertIn("No quedan tantas unidades", respuesta.read().decode())
                with closing(tienda.conectar()) as conexion:
                    self.assertEqual(conexion.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0], 1)
                    self.assertEqual(conexion.execute(
                        "SELECT stock FROM productos WHERE id = ?", (producto["id"],)
                    ).fetchone()[0], stock_final)
                with self.assertRaises(HTTPError) as error:
                    urlopen(url + "/pedido?id=999999")
                self.assertEqual(error.exception.code, 404)
                error.exception.close()
            finally:
                if servidor:
                    servidor.shutdown()
                    servidor.server_close()
                tienda.DATABASE = base_original


class CarritoValidaciones(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.base_original = tienda.DATABASE
        tienda.DATABASE = Path(self.carpeta.name) / "tienda.sqlite3"
        tienda.preparar_base()
        self.servidor = ThreadingHTTPServer(("127.0.0.1", 0), tienda.Tienda)
        threading.Thread(target=self.servidor.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.servidor.server_port}"
        self.a = build_opener(HTTPCookieProcessor(CookieJar()))
        self.b = build_opener(HTTPCookieProcessor(CookieJar()))

    def tearDown(self):
        self.servidor.shutdown()
        self.servidor.server_close()
        tienda.DATABASE = self.base_original
        self.carpeta.cleanup()

    def enviar(self, navegador, ruta, **datos):
        with navegador.open(Request(self.url + ruta, data=urlencode(datos).encode())) as r:
            return r.read().decode()

    def test_sesiones_separadas_actualizar_eliminar_y_carrito_vacio(self):
        ficha = self.enviar(self.a, "/carrito/agregar", producto_id=1, cantidad=1, origen="ficha")
        self.assertIn("Añadido al carrito", ficha)
        with self.b.open(self.url + "/carrito") as r:
            self.assertIn("Tu carrito está esperando", r.read().decode())
        self.enviar(self.a, "/carrito/actualizar", producto_id=1, cantidad=2)
        with closing(tienda.conectar()) as c:
            self.assertEqual(c.execute("SELECT cantidad FROM carritos").fetchone()[0], 2)
        self.enviar(self.a, "/carrito/actualizar", producto_id=1, cantidad=0)
        self.enviar(self.a, "/carrito/comprar")
        with closing(tienda.conectar()) as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0], 0)
            self.assertEqual(c.execute("SELECT COUNT(*) FROM carritos").fetchone()[0], 0)

    def test_cantidades_invalidas_no_generan_pedidos(self):
        with closing(tienda.conectar()) as c:
            stock = c.execute("SELECT stock FROM productos WHERE id=1").fetchone()[0]
        for cantidad in (-1, 0, 100, "abc", "1.5"):
            with self.subTest(cantidad=cantidad):
                try:
                    self.enviar(self.a, "/comprar", producto_id=1, cantidad=cantidad)
                except HTTPError as error:
                    self.assertEqual(error.code, 400)
                    error.close()
                else:
                    self.fail("La cantidad inválida fue aceptada")
        with closing(tienda.conectar()) as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0], 0)
            self.assertEqual(c.execute("SELECT stock FROM productos WHERE id=1").fetchone()[0], stock)


if __name__ == "__main__":
    unittest.main()
