"""Ajusta la guía al selector de unidades de la ficha de producto."""

from pathlib import Path
from docx import Document


ruta = Path(__file__).resolve().parents[1] / "Guía de defensa TCG.docx"
documento = Document(ruta)
cambios = {
    "La página muestra cuatro productos de ejemplo.":
        "La página muestra ocho productos Pokémon con precios y existencias de demostración. Su nombre, precio y stock vienen de la base de datos. Cada vez que abres la página, Python consulta SQLite y construye las tarjetas con los valores que hay guardados.",
    "Es una compra local de prueba de una sola unidad.":
        "El botón del catálogo abre la ficha del producto. Allí se puede elegir la cantidad antes de confirmar la compra. El catálogo y el pedido ya funcionan. Más adelante construiremos el carrito para reunir varios productos en una misma compra.",
    "Los productos de ejemplo todavía tienen nombres inventados.":
        "El catálogo ya incluye referencias de JCC Pokémon. Los precios y las unidades siguen siendo valores de demostración hasta que existan un proveedor, precios e inventario propios.",
    "Pulsa la foto o el nombre del artículo.":
        "Pulsa la foto o el nombre del artículo. Lee la información y, si está disponible, elige entre una y las unidades restantes antes de confirmar la compra. Hay un enlace para volver al catálogo.",
    "Al pulsar «Comprar una unidad», el servidor comprueba":
        "Al confirmar una compra, el servidor comprueba que queda stock suficiente. En una misma transacción de la base de datos descuenta la cantidad elegida, crea el pedido y guarda su línea con la cantidad y el precio unitario de ese momento. Después muestra una página de confirmación con el número de pedido, el producto y el total.",
    "Un pedido es la compra completa. Una línea de pedido indica":
        "Un pedido es la compra completa. Una línea de pedido indica qué producto incluye y cuántas unidades se han comprado. El catálogo abre la ficha, donde eliges la cantidad. Si compras dos unidades juntas, se crea un pedido con una línea cuya cantidad es 2. Dos compras separadas producen dos pedidos.",
    "«El navegador envía el número de producto. Python valida":
        "«El navegador envía el número de producto y la cantidad. Python valida la petición y SQLite descuenta stock y guarda el pedido en una transacción. Si no quedan suficientes unidades, no crea el pedido. Si algo falla, se deshacen los cambios. La página final consulta el pedido guardado y muestra su resumen. La compra es una demostración local: no cobra dinero ni gestiona envíos».",
}
vistos = set()
for parrafo in documento.paragraphs:
    for comienzo, nuevo in cambios.items():
        if parrafo.text.startswith(comienzo):
            parrafo.text = nuevo
            vistos.add(comienzo)
if vistos != set(cambios):
    raise SystemExit(f"No se encontraron: {set(cambios) - vistos}")
documento.save(ruta)
