"""Crea capturas reproducibles de la tienda para la memoria."""

import shutil
import subprocess
import tempfile
import threading
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import tienda

DESTINO = ROOT / "capturas_memoria"
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


class TiendaCapturas(tienda.Tienda):
    def iniciar_sesion(self):
        self.carrito_id = "captura_de_memoria_local_12345678"
        self.nueva_sesion = False


def main():
    DESTINO.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporal:
        carpeta = Path(temporal)
        tienda.DATABASE = carpeta / "tienda.sqlite3"
        tienda.preparar_base()
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), TiendaCapturas)
        hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
        hilo.start()
        puerto = servidor.server_port
        paginas = [("01-catalogo.png", "/"), ("02-producto.png", "/producto?id=1"),
                   ("03-carrito.png", "/carrito"), ("04-pedido.png", "/pedido?id=1"),
                   ("05-contacto.png", "/contacto")]
        try:
            for nombre, ruta in paginas:
                if nombre == "03-carrito.png":
                    for producto_id, cantidad in ((1, 2), (3, 1)):
                        datos = urlencode({"producto_id": producto_id, "cantidad": cantidad}).encode()
                        urlopen(Request(f"http://127.0.0.1:{puerto}/carrito/agregar", data=datos), timeout=5).close()
                if nombre == "04-pedido.png":
                    urlopen(Request(f"http://127.0.0.1:{puerto}/carrito/comprar", data=b""), timeout=5).close()
                perfil = carpeta / (nombre + "-perfil")
                salida = DESTINO / nombre
                comando = [str(EDGE), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                           "--no-first-run", f"--user-data-dir={perfil}",
                           "--window-size=1440,1000", f"--screenshot={salida}",
                           f"http://127.0.0.1:{puerto}{ruta}"]
                proceso = subprocess.run(comando, capture_output=True, timeout=30)
                if proceso.returncode or not salida.exists():
                    raise RuntimeError(f"No se pudo capturar {ruta}: {proceso.stderr.decode(errors='replace')[-1000:]}")
                print(salida)
        finally:
            servidor.shutdown()
            servidor.server_close()


if __name__ == "__main__":
    main()
