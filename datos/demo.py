"""Ejemplo de compra que se puede repetir sin modificar el catálogo real."""

import sqlite3
from pathlib import Path


def main():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(Path(__file__).with_name("esquema.sql").read_text(encoding="utf-8"))
    with db:
        db.execute("INSERT INTO categorias (nombre) VALUES ('Sobres')")
        db.execute(
            "INSERT INTO productos (categoria_id, nombre, precio_centimos, stock) "
            "VALUES (1, 'Sobre de prueba', 450, 2)"
        )

    for intento in (1, 2):
        with db:
            cambio = db.execute(
                "UPDATE productos SET stock = stock - 1 WHERE id = 1 AND stock >= 1"
            )
            if cambio.rowcount == 0:
                print(f"Intento {intento}: producto agotado.")
                continue
            pedido = db.execute("INSERT INTO pedidos DEFAULT VALUES")
            db.execute(
                "INSERT INTO lineas_pedido "
                "(pedido_id, producto_id, cantidad, precio_unitario_centimos) "
                "SELECT ?, id, 1, precio_centimos FROM productos WHERE id = 1",
                (pedido.lastrowid,),
            )
        print(f"Intento {intento}: pedido confirmado.")

    stock = db.execute("SELECT stock FROM productos WHERE id = 1").fetchone()[0]
    pedidos = db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
    print(f"Stock final: {stock}. Pedidos guardados: {pedidos}.")
    db.close()


if __name__ == "__main__":
    main()
