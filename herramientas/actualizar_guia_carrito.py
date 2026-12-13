"""Añade a la guía de defensa el recorrido del carrito."""

from pathlib import Path
from docx import Document


ruta = Path(__file__).resolve().parents[1] / "Guía de defensa TCG.docx"
documento = Document(ruta)
if any(p.text == "El carrito y la compra conjunta" for p in documento.paragraphs):
    raise SystemExit("La sección ya existe.")

documento.add_page_break()
documento.add_paragraph("El carrito y la compra conjunta", style="Title")
documento.add_paragraph(
    "La ficha de cada producto permite elegir una cantidad y añadirla al carrito. "
    "En el carrito se pueden reunir varios productos, cambiar sus cantidades, "
    "quitar artículos y consultar el total antes de confirmar. «Comprar ahora» "
    "sigue disponible cuando solo se quiere un producto."
)
documento.add_paragraph("Qué guarda cada tabla", style="Heading 2")
documento.add_paragraph(
    "Las cuatro tablas principales siguen siendo categorías, productos, pedidos "
    "y líneas de pedido. Se ha añadido carritos para conservar la selección "
    "temporal de cada visitante. El navegador recibe una cookie con un identificador "
    "aleatorio; ese identificador relaciona la visita con sus artículos en SQLite. "
    "El carrito se vacía después de una compra confirmada."
)
documento.add_paragraph("Un pedido con varios productos", style="Heading 2")
documento.add_paragraph(
    "Al confirmar el carrito, el servidor verifica que hay existencias de todos "
    "los artículos. Si las hay, descuenta las cantidades y guarda un solo pedido "
    "con una línea por producto. El total suma cantidad por precio unitario "
    "en cada línea. Si falta stock de cualquiera de ellos, no se guarda el pedido "
    "ni se descuenta ningún artículo."
)
documento.add_paragraph("Cómo explicarlo al tribunal", style="Heading 2")
documento.add_paragraph(
    "«El carrito es la lista temporal de productos que prepara el cliente. "
    "El pedido es el resultado definitivo de confirmar esa lista. Python y SQLite "
    "realizan la compra en una transacción: se completan todas las líneas o no "
    "se confirma ninguna. La demo no realiza pagos ni envíos».")
documento.save(ruta)
