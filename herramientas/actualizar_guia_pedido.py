"""Añade a la guía de defensa la explicación del resumen de compra."""

from pathlib import Path
from docx import Document


RUTA = Path(__file__).resolve().parents[1] / "Guía de defensa TCG.docx"
documento = Document(RUTA)
if any(p.text == "La confirmación de compra" for p in documento.paragraphs):
    raise SystemExit("La sección ya existe.")

documento.add_page_break()
documento.add_paragraph("La confirmación de compra", style="Title")
documento.add_paragraph(
    "Al pulsar «Comprar una unidad», el servidor comprueba que queda stock. "
    "En una misma transacción de la base de datos descuenta una unidad, crea el pedido "
    "y guarda su línea con la cantidad y el precio de ese momento. Después muestra "
    "una página de confirmación con el número de pedido, el producto y el total."
)
documento.add_paragraph("Pedido y unidades: la diferencia", style="Heading 2")
documento.add_paragraph(
    "Un pedido es la compra completa. Una línea de pedido indica qué producto "
    "incluye y cuántas unidades se han comprado. En esta versión, cada pulsación "
    "compra una unidad, por lo que crea un pedido con una línea cuya cantidad es 1. "
    "Dos compras separadas producen dos pedidos, cada uno con una unidad."
)
documento.add_paragraph("Por qué se guarda el precio en el pedido", style="Heading 2")
documento.add_paragraph(
    "La línea conserva el precio unitario aplicado al comprar. Si más adelante "
    "cambia el precio del catálogo, el importe del pedido antiguo sigue siendo correcto."
)
documento.add_paragraph("Cómo explicarlo al tribunal", style="Heading 2")
documento.add_paragraph(
    "«El navegador envía el número de producto. Python valida la petición y SQLite "
    "descuenta stock y guarda el pedido en una transacción. Si algo falla, se deshacen "
    "los cambios. La página final consulta el pedido guardado y muestra su resumen. "
    "La compra es una demostración local: no cobra dinero ni gestiona envíos»."
)
documento.save(RUTA)
