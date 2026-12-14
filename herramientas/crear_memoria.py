"""Completa la memoria del PFC a partir de la plantilla del centro."""

from pathlib import Path
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
ORIGEN = ROOT / "Memoria Umbral TCG - borrador.docx"
DESTINO = ROOT / "Memoria Umbral TCG.docx"
d = Document(ORIGEN)

# La plantilla coloca demasiados renglones vacíos entre el título y el autor.
# Conservar algunos mantiene su diseño sin desplazar los datos a otra hoja.
for p in list(d.paragraphs)[19:29]:
    p._element.getparent().remove(p._element)

# Se conserva la portada original de la plantilla y se quitan las indicaciones
# destinadas al alumno a partir del índice de la plantilla.
ancla = next(p._element for p in d.paragraphs if "Autor:" in p.text)
for elemento in list(d._element.body):
    if elemento is ancla:
        break
for elemento in list(ancla.itersiblings()):
    if elemento.tag != qn("w:sectPr"):
        d._element.body.remove(elemento)

for p in d.paragraphs:
    if "Autor:" in p.text:
        p.runs[0].text = "Autor: Pablo Vázquez Uría\nTutor: José Antonio"
        for r in p.runs[1:]:
            r.text = ""

normal = d.styles["Normal"]
normal.font.name = "Arial"
normal.font.size = Pt(12)
normal.paragraph_format.line_spacing = 1.15
normal.paragraph_format.space_after = Pt(14)
normal.paragraph_format.first_line_indent = Cm(0.65)
for sn in ("Text body", "Standard"):
    s = d.styles[sn]
    s.font.name = "Arial"
    s.font.size = Pt(12)
    s.paragraph_format.line_spacing = 1.15
    s.paragraph_format.space_after = Pt(14)
    s.paragraph_format.first_line_indent = Cm(0.65)
for sn in ("Heading 1", "Heading 2", "Heading 3"):
    s = d.styles[sn]
    s.font.name = "Arial"
    s.font.color.rgb = RGBColor(22, 58, 52)
    s.paragraph_format.keep_with_next = True
d.styles["Heading 1"].paragraph_format.space_after = Pt(18)
d.styles["Heading 1"].paragraph_format.space_before = Pt(30)
d.styles["Heading 1"].paragraph_format.left_indent = Cm(0.35)
d.styles["Heading 1"].font.size = Pt(25)
d.styles["Heading 1"].font.bold = True
d.styles["Heading 1"].font.color.rgb = RGBColor(17, 74, 63)
d.styles["Heading 2"].font.size = Pt(16)
d.styles["Heading 2"].font.bold = True
d.styles["Heading 2"].font.color.rgb = RGBColor(63, 105, 92)
d.styles["Heading 2"].paragraph_format.space_before = Pt(23)
d.styles["Heading 2"].paragraph_format.space_after = Pt(13)
d.styles["Heading 2"].font.underline = True
d.styles["Heading 2"].paragraph_format.first_line_indent = Cm(0)
d.styles["Heading 3"].paragraph_format.space_before = Pt(13)
d.styles["Heading 3"].paragraph_format.space_after = Pt(7)
d.styles["Heading 3"].font.underline = True
d.styles["Caption"].font.name = "Arial"
d.styles["Caption"].font.size = Pt(10)
d.styles["Caption"].paragraph_format.space_before = Pt(9)
d.styles["Caption"].paragraph_format.space_after = Pt(15)


def h1(t):
    p = d.add_paragraph(style="Heading 1")
    p.add_run(t)
    p.paragraph_format.page_break_before = True
    p.paragraph_format.keep_together = True
    p.paragraph_format.left_indent = Cm(0.35)
    pPr = p._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "28")
    left.set(qn("w:space"), "12")
    left.set(qn("w:color"), "C19A52")
    borders.append(left)
    pPr.append(borders)
    return p


def h2(t):
    p = d.add_paragraph(style="Heading 2")
    p.add_run(t)
    p.paragraph_format.space_before = Pt(23)
    p.paragraph_format.space_after = Pt(13)
    p.paragraph_format.left_indent = Cm(0.55)
    p.paragraph_format.keep_with_next = True
    for run in p.runs:
        run.font.color.rgb = RGBColor(63, 105, 92)
        run.font.underline = True
    pPr = p._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "5")
    bottom.set(qn("w:space"), "6")
    bottom.set(qn("w:color"), "B7CBBE")
    borders.append(bottom)
    pPr.append(borders)
    return p


def para(t):
    p = d.add_paragraph(style="Text body")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.keep_together = True
    p.add_run(t)
    return p


def referencia(t):
    p = d.add_paragraph(style="Text body")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.first_line_indent = Cm(-0.7)
    p.add_run(t)
    return p


def bullet(t):
    p = d.add_paragraph(style="Text body")
    p.add_run("• " + t)
    p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.first_line_indent = Cm(-0.4)
    return p


def numbered(t):
    p = d.add_paragraph(style="Text body")
    p.add_run("— " + t)
    p.paragraph_format.first_line_indent = Cm(0)
    return p


def figure(name, caption, width=15.5):
    path = ROOT / "capturas_memoria" / name
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width))
    c = d.add_paragraph(caption, style="Caption")
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.keep_with_next = False


numero_tabla = 0


def table(headers, rows, widths=None, source=True):
    global numero_tabla
    t = d.add_table(rows=1, cols=len(headers))
    t.style = "Normal Table"
    t.autofit = False
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, head in enumerate(headers):
        t.rows[0].cells[i].text = head
        if widths:
            t.columns[i].width = Cm(widths[i])
    for row in rows:
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if widths:
        for row in t.rows:
            for i, cell in enumerate(row.cells):
                cell.width = Cm(widths[i])
    header_properties = t.rows[0]._tr.get_or_add_trPr()
    repeated = OxmlElement("w:tblHeader")
    repeated.set(qn("w:val"), "true")
    header_properties.append(repeated)
    for cell in t.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "173B35")
        tcPr.append(shd)
        for p in cell.paragraphs:
            for r in p.runs:
                r.font.bold = True
                r.font.color.rgb = RGBColor(255, 255, 255)
    for row_index, row in enumerate(t.rows):
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            margins = OxmlElement("w:tcMar")
            for side, value in (("top", "150"), ("bottom", "150"), ("left", "110"), ("right", "110")):
                edge = OxmlElement(f"w:{side}")
                edge.set(qn("w:w"), value)
                edge.set(qn("w:type"), "dxa")
                margins.append(edge)
            tcPr.append(margins)
            if row_index > 0 and row_index % 2 == 0:
                shade = OxmlElement("w:shd")
                shade.set(qn("w:fill"), "EDF2EC")
                tcPr.append(shade)
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.1
                for r in p.runs:
                    r.font.size = Pt(10.5)
    if source:
        numero_tabla += 1
        nota = d.add_paragraph(style="Caption")
        nota.add_run(f"Tabla {numero_tabla}. Elaboración propia.").italic = True
        nota.paragraph_format.space_before = Pt(9)
        nota.paragraph_format.space_after = Pt(17)
        nota.paragraph_format.keep_together = True
        for r in nota.runs:
            r.font.color.rgb = RGBColor(83, 106, 98)
    else:
        d.add_paragraph()
    return t


# Índice con campos actualizables en Word.
h1("Índice")
table(["Apartado", "Pág."], [
    ("Resumen", "4"), ("Abstract", "5"), ("Palabras clave", "6"),
    ("1. Introducción y motivación", "7"), ("2. Objetivos", "8"),
    ("3. Estado del arte", "10"), ("4. Caso de estudio", "13"),
    ("5. Desarrollo del proyecto", "15"), ("6. Manual del administrador", "20"),
    ("7. Manual del usuario", "22"), ("8. Viabilidad tecno-económica", "27"),
    ("9. Líneas de investigación y mejoras futuras", "30"),
    ("10. Conclusiones", "31"), ("11. Biblioteca de recursos y referencias", "32"),
    ("12. Anexos", "34")], [14, 2], source=False)

h1("Resumen")
para("Umbral TCG es una tienda online de demostración dedicada a productos del juego de cartas coleccionables Pokémon. El proyecto nace de una idea personal: disponer de una base técnica y visual para una futura tienda real. En esta fase se ha construido una aplicación local que permite consultar un catálogo, abrir la ficha de cada producto, seleccionar unidades, reunir varios artículos en un carrito y confirmar un pedido simulado.")
para("La solución utiliza Python para atender peticiones HTTP, HTML y CSS para la interfaz y SQLite para conservar categorías, productos, carritos, pedidos y líneas de pedido. Al confirmar una compra se verifica el stock y se ejecutan juntos el descuento de existencias y el registro del pedido. Si alguna línea no puede completarse, la operación se revierte. Este comportamiento se ha comprobado mediante pruebas automatizadas con una base de datos aislada.")
para("La identidad visual combina un logotipo propio de Umbral TCG con fotografías de productos reales en composiciones creadas para la tienda. Se distingue de forma visible la naturaleza de demostración del proyecto: precios y existencias son ejemplos y no existe pasarela de pago ni envío. La memoria explica las decisiones técnicas, los límites del prototipo y el procedimiento necesario para instalarlo, usarlo y comprobar sus resultados.")

h1("Abstract")
para("ABSTRACT · ENGLISH SUMMARY").runs[0].bold = True
para(" ")
para("Umbral TCG is a demonstration online store for Pokémon Trading Card Game products. The project is based on a personal goal: creating a technical and visual foundation for a possible future business. This version runs locally and lets visitors browse a catalogue, view product details, choose quantities, add different items to a cart and confirm a simulated order.")
para("The application uses Python to handle HTTP requests, HTML and CSS for the interface, and SQLite to store categories, products, carts, orders and order lines. Checkout checks available stock and commits the stock reduction and order records as one transaction. If an item cannot be supplied, the whole operation is rolled back. Automated integration tests use a separate temporary database to verify this behaviour.")
para("The design combines an original Umbral TCG logo with real product photographs placed on store specific backgrounds. The interface clearly states that prices and stock are illustrative and that no payment or shipping takes place. This report describes the implementation, the main design choices, the current limitations, and the steps needed to install, use and evaluate the prototype.")

h1("Palabras clave")
para("TÉRMINOS PRINCIPALES · KEYWORDS").runs[0].bold = True
para(" ")
table(["Término", "Descripción breve"], [
    ("Comercio electrónico", "Presentación y selección de productos mediante una interfaz web."),
    ("Python", "Lenguaje empleado para la lógica del servidor y el tratamiento de peticiones."),
    ("SQLite", "Base de datos relacional almacenada en un archivo local."),
    ("HTTP", "Protocolo que conecta el navegador con el servidor de la tienda."),
    ("Carrito", "Conjunto temporal de artículos y cantidades antes de confirmar el pedido."),
    ("Transacción", "Grupo de cambios de base de datos que se confirma o se revierte en conjunto."),
    ("Stock", "Número de unidades disponibles de cada producto."),
    ("TCG", "Trading Card Game; juego de cartas coleccionables.")], [4, 12])

h1("1. Introducción y motivación")
para("Desde pequeño me han gustado las cartas de Pokémon y he seguido coleccionándolas. Con el tiempo también me he interesado por el mercado de cartas en general. Ya he vendido algunos productos online por mi cuenta y mantengo contacto con una tienda, por lo que he podido conocer parte de su funcionamiento desde dentro. Todavía no tengo una tienda propia, pero me gustaría crearla en el futuro. Elegí este proyecto porque une ese interés personal con una aplicación que puedo explicar y ampliar.")
para("Una tienda muestra una relación muy clara entre interfaz, servidor y base de datos. El usuario ve un producto y su disponibilidad; el servidor recibe la selección; la base de datos conserva las existencias y el pedido. Esta cadena permite aplicar conocimientos del ciclo de Administración de Sistemas Informáticos en Red a un caso visible y fácil de demostrar. También obliga a resolver problemas reales: persistencia, integridad de los datos, rutas web, archivos estáticos, pruebas y documentación.")
para("He limitado el alcance a una demostración local. El catálogo contiene una selección breve de productos para que todas las funciones puedan revisarse con claridad. No se piden datos personales, no se realiza un cobro y no se simula un envío real. Esta decisión hace posible concentrar el trabajo en la coherencia del flujo de compra y en explicar por qué cada dato se guarda donde corresponde.")
para("El nombre Umbral TCG y su identidad visual expresan la idea de entrar en una nueva colección. Las fichas combinan información legible, fotografía de la expansión, fondo propio y una pequeña marca de la tienda. La presentación no sustituye el funcionamiento: un producto debe poder seleccionarse, un carrito debe conservar cantidades y una confirmación debe reflejar exactamente lo guardado en la base de datos.")

h1("2. Objetivos")
h2("2.1 Objetivo general")
para("Diseñar e implementar un prototipo local de tienda online de TCG que presente un catálogo atractivo y permita completar una compra simulada con persistencia de pedidos y control correcto de existencias.")
h2("2.2 Objetivos específicos")
for t in [
    "Construir un catálogo de productos con nombre, categoría, idioma, formato, descripción, precio, imagen y stock.",
    "Permitir la consulta de una ficha individual y la selección de una cantidad válida de unidades.",
    "Implementar un carrito capaz de reunir productos distintos, modificar cantidades y eliminar líneas.",
    "Guardar cada confirmación como un pedido con una o varias líneas, conservando el precio unitario del momento de la compra.",
    "Evitar existencias negativas y revertir toda la compra si una de sus líneas no tiene suficiente stock.",
    "Crear una identidad visual propia y mantener la interfaz utilizable en diferentes tamaños de pantalla.",
    "Ofrecer una página de contacto que explique la naturaleza de demostración sin publicar datos personales.",
    "Documentar instalación, uso, estructura de datos, pruebas, costes, límites y posibles mejoras." ]:
    bullet(t)
h2("2.3 Criterios de comprobación")
para("Los objetivos se comprueban observando el catálogo y las fichas, realizando una compra de varias unidades, revisando el total del carrito, confirmando el pedido y comparando las existencias antes y después. Además, las pruebas automáticas verifican que el pedido y sus líneas se guardan y que una compra que supera el stock no deja cambios parciales. La aplicación no se presenta como comercio electrónico listo para producción: esa distinción también es un criterio de honestidad del proyecto.")

h1("3. Estado del arte")
h2("3.1 Funciones habituales de una tienda especializada")
para("Las tiendas de productos coleccionables suelen organizar los artículos por expansión, idioma y formato. Una ficha útil indica qué se compra, cuánto cuesta, si hay unidades disponibles y cómo se incorpora al carrito. Para el comprador, la claridad entre una caja sellada, un lote y un sobre individual es tan importante como la imagen. Estas observaciones guiaron la separación entre catálogo, ficha y carrito en Umbral TCG.")
para("Umbral TCG incorpora una búsqueda de texto en las tarjetas y filtros por categoría para localizar artículos dentro de sus ocho productos. En un comercio real se necesitarían además pagos, cuentas de clientes, direcciones, devoluciones, seguimiento de envíos y herramientas de administración. La versión actual mantiene el alcance acotado al recorrido de compra simulado: elegir, reunir, confirmar y descontar stock.")
h2("3.2 Referentes de comercio TCG")
para("Como referentes concretos se revisaron Cardmarket y TCGplayer. Cardmarket organiza Pokémon por productos, expansiones y categorías como sobres, cajas y cartas individuales [10]. TCGplayer permite buscar productos sellados y acotar, por ejemplo, idioma y tipo [11]. Sus catálogos extensos muestran la utilidad de una clasificación clara, pero también evidencian que una tienda pequeña necesita evitar que demasiadas opciones dificulten encontrar un artículo. Esta valoración se refiere al alcance de Umbral TCG y no pretende evaluar globalmente esas plataformas.")
table(["Referente", "Punto fuerte observado", "Decisión para Umbral TCG"], [
    ("Cardmarket [10]", "Amplio catálogo y navegación por tipos y expansiones.", "Seleccionar pocos productos y describir idioma y formato en cada ficha."),
    ("TCGplayer [11]", "Búsqueda de productos sellados con filtros comerciales.", "Añadir una búsqueda sencilla por texto y filtros por categoría, adecuados al catálogo pequeño.")], [3.4, 6.1, 6.5])
para("No se reproduce la compraventa entre usuarios ni la gestión de múltiples vendedores. El proyecto representa el catálogo de una sola tienda. Esta diferencia evita añadir procesos de reputación, comisiones y resolución de incidencias que no se pueden demostrar con rigor en la versión local. Sí se toma como referencia la necesidad de que el producto, su condición de sellado, idioma y precio se entiendan antes de confirmar.")
h2("3.3 Alternativas tecnológicas")
table(["Alternativa", "Ventaja para este proyecto", "Límite observado"], [
    ("Python con biblioteca estándar", "Código compacto, sin paquetes de servidor externos y fácil de explicar paso a paso.", "El servidor HTTP de la biblioteca estándar no es una plataforma de producción."),
    ("Framework web", "Rutas, plantillas y validación más estructuradas.", "Mayor número de conceptos y dependencias para el alcance actual."),
    ("SQLite", "Archivo único, consultas SQL y transacciones sin instalar un servidor de base de datos.", "No está planteada aquí una explotación con alta concurrencia o múltiples nodos."),
    ("Base de datos de servidor", "Más opciones de administración y escalado para un negocio real.", "Añade instalación y mantenimiento que la demostración local no necesita.")], [4, 6, 6])
para("Se eligieron Python y SQLite porque permiten observar directamente el ciclo de una petición y el cambio en la base de datos. La documentación oficial de Python explica el servidor HTTP y el módulo sqlite3; la documentación de SQLite describe la transacción y su reversión [1] [2] [3]. La elección favorece la comprensión académica de esta versión, sin afirmar que sea la arquitectura definitiva de una tienda comercial.")
h2("3.4 Información de los productos")
para("Los nombres y formatos del catálogo se relacionan con fichas oficiales de Pokémon y Pokémon Card Game [4]–[8]. La propia tienda enlaza a esas fichas desde cada producto. Las descripciones se han redactado para el prototipo y las cifras de precio y stock son demostrativas. Las fotografías del producto pertenecen a sus titulares y no se presentan como material propio. Las condiciones publicadas por Pokémon limitan el uso de su contenido y no conceden una licencia comercial general [12]. Por ello, las composiciones de esta demostración local no se deben reutilizar en una tienda pública sin autorización o material alternativo con licencia adecuada.")

h1("4. Caso de estudio")
h2("4.1 Necesidad que resuelve")
para("El caso de estudio consiste en una tienda local que permite mostrar productos de TCG y comprobar una compra sin conectarse a un servicio de pagos. La persona que visita la web quiere reconocer el producto, saber cuántas unidades quedan, seleccionar una cantidad y recibir un resumen fiable. El responsable de la tienda necesita que las existencias no bajen de cero y que cada confirmación pueda consultarse después como pedido.")
h2("4.2 Actores y recorrido")
table(["Actor", "Acciones en el prototipo", "Información que recibe"], [
    ("Visitante", "Explorar catálogo, abrir ficha, elegir unidades, añadir al carrito, modificarlo y confirmar.", "Precios, stock, subtotales, total y confirmación."),
    ("Administrador técnico", "Preparar el entorno, iniciar el servidor y revisar o respaldar la base de datos.", "Archivo SQLite, estructura SQL y pruebas de funcionamiento.")], [4, 7, 5])
para("El recorrido principal empieza en la portada, continúa con la ficha del producto y termina en la página de confirmación. El carrito permite que una compra tenga varias líneas. También se ofrece una compra directa de un solo producto desde su ficha. En ambos caminos la confirmación representa un pedido, no una unidad: una línea recoge el producto, su cantidad y su precio unitario.")
h2("4.3 Requisitos funcionales")
for t in [
    "RF1. Mostrar únicamente productos visibles y sus existencias actualizadas.",
    "RF2. Abrir la ficha de un producto mediante su identificador y rechazar un identificador inexistente.",
    "RF3. Admitir cantidades positivas que no superen el stock disponible.",
    "RF4. Conservar los artículos del carrito entre páginas del mismo navegador mediante una sesión anónima.",
    "RF5. Calcular subtotal por línea y total del carrito en céntimos para evitar errores de redondeo.",
    "RF6. Confirmar un pedido con todas sus líneas o no guardar ninguno de sus cambios.",
    "RF7. Mostrar el identificador de pedido y el resumen de cantidades e importes." ]:
    bullet(t)
h2("4.4 Requisitos no funcionales y límites")
para("La interfaz debe ser legible en móvil y escritorio, permitir navegación con enlaces y formularios convencionales y distinguir claramente los elementos interactivos. Los datos se validan también en el servidor, porque los límites visibles del formulario pueden modificarse desde el navegador. Las consultas SQL usan parámetros y los textos dinámicos se escapan al generar HTML. La cookie anónima del carrito se marca HttpOnly y SameSite=Lax [9].")
para("El sistema se enlaza a localhost y se destina a evaluación local. No incluye cuentas, panel de administración web, HTTPS, pasarela de pago, facturación, logística ni seguridad operativa suficiente para su publicación. El alcance queda definido así para evitar que una compra simulada se confunda con una venta efectiva.")
h2("4.5 Aportación respecto a las soluciones analizadas")
para("Frente a los catálogos extensos de los referentes estudiados, Umbral TCG propone una selección corta y una ficha que combina idioma, formato, precio y stock en una sola vista. El comprador puede pasar del producto al carrito y entender qué unidades forman el pedido sin navegar por un mercado de múltiples vendedores. Su aportación principal en esta fase no es competir en variedad, sino ofrecer un recorrido claro con identidad propia y datos coherentes. Las funciones de búsqueda y comparación tendrían más sentido cuando creciese el catálogo.")

h1("5. Desarrollo del proyecto")
h2("5.1 Arquitectura y archivos")
para("El navegador solicita una ruta HTTP. La clase Tienda de tienda.py interpreta la petición y, según la ruta, genera HTML, devuelve CSS o una imagen, consulta la base de datos o procesa un formulario. El HTML del catálogo incluye JavaScript que realiza la búsqueda y el filtrado por categoría en las tarjetas ya cargadas, sin modificar la base de datos. La base SQLite queda en datos/tienda.sqlite3. El diseño visual está en estilos.css y las imágenes están en imagenes/. La inicialización consulta datos/esquema.sql y añade los productos de muestra cuando aún no existen.")
table(["Elemento", "Responsabilidad"], [
    ("tienda.py", "Servidor HTTP, catálogo, fichas, carrito, validaciones y confirmación."),
    ("estilos.css", "Aspecto visual y adaptación de las vistas."),
    ("datos/esquema.sql", "Definición inicial de categorías, productos, pedidos y líneas."),
    ("datos/tienda.sqlite3", "Datos locales persistentes; se crea al iniciar por primera vez."),
    ("imagenes/", "Logotipo y composiciones de producto usadas por la interfaz."),
    ("pruebas/test_compra.py", "Pruebas de integración con una base de datos temporal.")], [4.5, 11.5])
h2("5.2 Modelo de datos")
para("La tabla categorias evita repetir el nombre de la categoría en cada producto. La tabla productos reúne datos visibles y la cifra de stock. pedidos representa el acto de compra; lineas_pedido guarda cada producto comprado, su cantidad y el precio aplicado en ese momento. carritos registra la selección aún no confirmada bajo un identificador de sesión. Esta quinta tabla se crea al preparar la base porque se incorporó al proyecto después del esquema inicial.")
table(["Tabla", "Clave y relación", "Datos principales"], [
    ("categorias", "id; nombre único", "Clasificación del catálogo."),
    ("productos", "id; categoria_id → categorias.id", "Nombre, precio_centimos, stock, idioma, formato, descripción y visibilidad."),
    ("carritos", "sesion_id + producto_id → productos.id", "Cantidad pendiente de cada producto."),
    ("pedidos", "id", "Fecha de creación."),
    ("lineas_pedido", "pedido_id + producto_id", "Cantidad y precio_unitario_centimos.")], [3.3, 5.2, 7.5])
para("El precio se almacena como entero en céntimos. Por ejemplo, 3.490 céntimos son 34,90 €. El total de una línea es cantidad × precio_unitario_centimos; el total del pedido es la suma de sus líneas. Guardar el precio en la línea permite que un pedido antiguo conserve su importe aunque después cambie el precio del producto. La restricción CHECK impide cantidades o stock negativos y las claves externas se activan al abrir cada conexión.")
h2("5.3 Flujo de compra y transacción")
numbered("El servidor lee el identificador y la cantidad enviados por el formulario y rechaza valores inválidos.")
numbered("Al añadir al carrito, suma la cantidad a la ya seleccionada y compara el resultado con el stock.")
numbered("Al confirmar, inicia una transacción de escritura con BEGIN IMMEDIATE.")
numbered("Actualiza cada producto solo cuando stock ≥ cantidad solicitada. Si una actualización no cambia ninguna fila, ejecuta ROLLBACK y devuelve al carrito con un aviso.")
numbered("Si todas las líneas son posibles, inserta un pedido, inserta sus líneas, vacía el carrito y ejecuta COMMIT.")
para("El orden de las operaciones importa. Si se guardase primero el pedido y fallase después el stock, la base podría contener una compra imposible. La transacción hace que los cambios se confirmen juntos. SQLite documenta esta propiedad de atomicidad [3]. La compra directa sigue el mismo principio para una sola línea.")
h2("5.4 Sesión y protección básica")
para("El carrito se asocia a un identificador aleatorio generado por el servidor y enviado en una cookie. No identifica a una persona ni solicita registro. El servidor comprueba el formato del identificador recibido antes de usarlo. La cookie tiene los atributos HttpOnly y SameSite=Lax; este último limita algunos envíos entre sitios [9]. Los valores SQL se pasan como parámetros y los campos mostrados en HTML se escapan. Estas medidas son adecuadas para una demostración local, pero no constituyen una revisión completa de seguridad para internet.")
h2("5.5 Diseño de interfaz")
para("La portada presenta el nombre y la idea de la tienda, seguidos del catálogo. El campo de búsqueda encuentra texto en la información visible de las tarjetas y los botones limitan los resultados a una categoría. El contador indica cuántos productos coinciden; «Todas» restablece el filtro. Las fichas muestran categoría, nombre, idioma, formato, descripción, precio por unidad y disponibilidad. La combinación de fondo oscuro, verde, marfil y acentos dorados crea una identidad constante entre portada, carrito y confirmación. El logotipo propio aparece en la cabecera y en las fichas de producto.")
para("La navegación incluye catálogo, carrito y contacto. La dirección que aparece en esta última vista termina en .example, dominio reservado para ejemplos [19], y el texto aclara que no recibe mensajes. Esta decisión permite mostrar el diseño previsto sin publicar un dato personal ni ofrecer un canal que parezca operativo.")
figure("01-catalogo.png", "Figura 1. Portada de Umbral TCG. Captura propia; fotografías de productos: [4]–[8].", 13)
para("Las imágenes muestran productos oficiales dentro de una composición gráfica propia. En las cajas japonesas se señala que se usa una imagen de la expansión: la fotografía no debe interpretarse como una representación exacta de todo el contenido o del embalaje final. Las fichas enlazan a la fuente oficial correspondiente.")
h2("5.6 Pruebas y resultados").paragraph_format.page_break_before = True
para("El archivo pruebas/test_compra.py arranca un servidor con una base de datos temporal. Una prueba añade varios artículos, verifica el total y confirma un pedido con varias líneas. Otra fuerza una cantidad mayor que el stock y comprueba que ni el pedido ni la reducción parcial de existencias se conserven. La batería contiene cuatro pruebas que comprueban también compra directa, aislamiento entre sesiones, cambio y eliminación de unidades y rechazo de cantidades inválidas. El uso de una base temporal evita modificar los pedidos y existencias de la demostración habitual.")
table(["Escenario", "Resultado esperado", "Resultado obtenido"], [
    ("Compra con dos productos", "Un pedido, dos líneas, total correcto y stock reducido.", "Correcto."),
    ("Stock insuficiente en el carrito", "Sin pedido nuevo y sin cambios parciales de stock.", "Correcto."),
    ("Vista manual de ficha y carrito", "Cantidad editable, subtotales y total visibles.", "Correcto en navegador local.")], [5, 7.5, 3.5])

h1("6. Manual del administrador")
h2("6.1 Requisitos previos")
para("Se necesita un equipo con Windows, macOS o Linux, un navegador web moderno y Python 3.12 o posterior con soporte para los módulos de biblioteca estándar usados por el proyecto. No se requiere instalar un servidor de base de datos ni paquetes externos de Python. El proyecto debe copiarse conservando la estructura de carpetas. En Windows debe existir un puerto local libre entre 8000 y 8010; con el inicio manual se utiliza el puerto 8000.")
h2("6.2 Puesta en marcha")
numbered("Copiar la carpeta del proyecto a un directorio con permisos de lectura y escritura.")
numbered("En Windows, hacer doble clic en iniciar_tienda.bat. El lanzador inicia el servidor si hace falta y abre Chrome; si no está instalado, utiliza el navegador predeterminado.")
numbered("El servidor funciona normalmente en segundo plano mediante pythonw.exe. Si se utiliza la alternativa con terminal, esa ventana debe permanecer abierta. El lanzador elige un puerto entre 8000 y 8010; se utiliza la dirección que abre automáticamente. Para la defensa se comparte la pantalla del navegador.")
numbered("En otros sistemas, abrir una terminal en la carpeta del proyecto, ejecutar python tienda.py y visitar http://localhost:8000.")
para("Al iniciarse por primera vez, el programa crea datos/tienda.sqlite3, aplica el esquema y carga los productos de muestra. En arranques posteriores conserva pedidos y stock existentes; los productos ya presentes no se insertan de nuevo. El lanzador comprueba que el servidor responde antes de abrir el navegador. Reutiliza una instancia que tenga el mismo código; si el puerto está ocupado por otra aplicación o versión, busca otro puerto libre.")
h2("6.3 Organización y mantenimiento de los datos")
para("La base se encuentra en datos/tienda.sqlite3 y puede abrirse con un visor SQLite. Antes de editar precios, existencias o productos debe hacerse una copia de ese archivo con el servidor detenido. categorias y productos contienen el catálogo; pedidos y lineas_pedido reflejan las compras confirmadas; carritos conserva selecciones temporales. Las claves de producto y pedido deben mantenerse coherentes con sus referencias.")
para("Para reiniciar una instalación de demostración desde cero se puede retirar o renombrar el archivo de base de datos con el servidor detenido. El siguiente inicio crea una base nueva y vuelve a cargar los productos de muestra. Esta operación borra el historial de pedidos de esa copia, por lo que primero debe guardarse una copia si se desea conservarlo. No debe hacerse en una futura tienda real sin un procedimiento de migración y respaldo.")
h2("6.4 Comprobación técnica")
para("Las pruebas están en pruebas/test_compra.py. Desde la carpeta raíz, el comando python -m unittest discover -s pruebas -v ejecuta los casos de compra. Cada prueba utiliza su propia base temporal. Si aparece un error, debe revisarse primero la versión de Python, la ruta de trabajo, el permiso de escritura en datos/ y que el puerto de la tienda no esté ocupado por otra ejecución. El archivo README.md del repositorio resume la instalación y las rutas principales.")
h2("6.5 Límites para una instalación pública")
para("El servidor de la biblioteca estándar se usa para la demostración local. La propia documentación de Python advierte de que http.server no está recomendado para producción [1]. Una publicación comercial requeriría, como mínimo, una infraestructura web preparada para internet, HTTPS, gestión de clientes y pedidos, autenticación de administración, copias de seguridad, registros, pasarela de pago y una revisión de seguridad. Esas tareas no se atribuyen al prototipo actual.")

h1("7. Manual del usuario")
h2("7.1 Consultar el catálogo")
para("Abra Umbral TCG en http://localhost:8000 desde un navegador del mismo equipo que ejecuta el servidor. En Windows, el archivo iniciar_tienda.bat abre la tienda automáticamente. En el catálogo puede escribir en «Buscar en la colección» o elegir una categoría; el contador muestra el número de resultados. Cada tarjeta indica categoría, nombre, idioma, formato, descripción, precio y unidades disponibles. Pulse sobre la imagen, el nombre o «Detalles» para abrir la ficha. Las fotografías sirven de orientación visual; la ficha oficial enlazada permite consultar la información del producto en la fuente de Pokémon.")
figure("06-tarjetas.png", "Figura 2. Catálogo y filtros de productos. Captura propia; fotografías de productos: [4]–[8].", 14)
h2("7.2 Elegir unidades")
para("La ficha muestra un campo «Unidades» con mínimo 1 y máximo igual al stock mostrado. Escriba el número de unidades que desea. «Añadir al carrito» conserva esa selección y permite seguir explorando. «Comprar ahora» confirma directamente ese producto con la cantidad elegida. Si otra compra ha reducido las existencias, el servidor vuelve a comprobarlas y muestra un aviso cuando ya no hay suficientes unidades.")
figure("02-producto.png", "Figura 3. Ficha con cantidad editable y dos acciones de compra. Captura propia; fotografía de producto: [5].", 14)
h2("7.3 Revisar y modificar el carrito")
para("Pulse el icono del carrito en la cabecera. La página muestra los artículos añadidos, su precio por unidad, la cantidad, el subtotal de cada línea y el total general. Para cambiar una cantidad, pulse «+» o «−». Para retirar un producto, pulse «Eliminar». «Seguir explorando» devuelve al catálogo sin confirmar el pedido.")
figure("03-carrito.png", "Figura 4. Carrito con dos productos y total calculado. Captura propia de una base temporal; fotografías de producto: [4] y [6].", 14)
h2("7.4 Confirmar el pedido")
para("Pulse «Confirmar pedido» cuando el carrito sea correcto. Si hay stock suficiente para todas las líneas, la página siguiente muestra el número de pedido, las unidades de cada producto, sus importes y el total. El catálogo reflejará las existencias reducidas. Si algún artículo ya no está disponible en la cantidad elegida, el pedido no se crea y aparece un aviso para corregir el carrito.")
figure("04-pedido.png", "Figura 5. Confirmación de un pedido simulado con varias líneas. Captura propia de una base temporal.", 14)
para("La confirmación es una simulación académica. No se solicita tarjeta, dirección ni identidad; no se cobra ni se envía mercancía. La página de pedido puede consultarse de nuevo por su dirección local mientras permanezca la misma base de datos.")
h2("7.5 Página de contacto").paragraph_format.page_break_before = True
para("La pestaña «Contacto» presenta la identidad de la tienda y una dirección ficticia, hola@umbraltcg.example. Se indica expresamente que la dirección no recibe mensajes. Esta vista permite enseñar la estructura prevista de atención al cliente sin publicar un correo personal ni hacer creer que existe un servicio comercial activo.")
figure("05-contacto.png", "Figura 6. Página de contacto de demostración. Captura propia.", 14)

h1("8. Viabilidad tecno-económica")
h2("8.1 Viabilidad técnica")
para("La versión actual es viable como demostración local porque funciona con un ordenador, Python y un navegador. SQLite evita mantener un servicio de base de datos adicional y permite trasladar la instalación conservando un archivo. Las pruebas verifican la parte crítica de consistencia del stock. La arquitectura es deliberadamente simple para facilitar la defensa y la revisión del código.")
para("La publicación comercial exigiría sustituir el servidor local de desarrollo por una aplicación preparada para internet, configurar HTTPS, copias de seguridad, monitorización y un mecanismo de pago fiable. También habría que revisar los derechos de las fotografías y cumplir las obligaciones de información, facturación, privacidad y devolución. Un alojamiento compartido que no admita este backend Python no serviría sin modificar la arquitectura; por eso el presupuesto orientativo usa un servidor virtual administrable.")
h2("8.2 Supuestos y fuentes del presupuesto")
para("Se separan dos realidades. El prototipo académico usa un equipo existente, Python y SQLite, por lo que su desembolso adicional en software y alojamiento local es 0 €. La valoración de 40 horas a 12 €/hora (480 €) es solo un coste de oportunidad supuesto y no un pago realizado. Para estudiar una posible tienda real se utilizan los precios orientativos que el autor conoce por su actividad de compraventa: lotes del 30.º aniversario adquiridos por unos 12–15 € y una caja MEGA Dream ex por unos 40–50 € con transporte y aduanas estimados. Son referencias personales aproximadas, no presupuestos cerrados de un proveedor.")
para("Como precios públicos de infraestructura se consultaron un dominio .es a 5,99 € el primer año y 6,99 € en renovación, y un VPS desde 7,21 €/mes, todos antes de IVA [13] [14]. La comisión publicada para una tarjeta estándar del Espacio Económico Europeo es del 1,5 % más 0,25 € por operación [15]. La Agencia Tributaria indica un IVA general del 21 % [16]. Los precios pueden cambiar y el régimen fiscal aplicable debe confirmarse antes de abrir la actividad.")
h2("8.3 Capital inicial de una tienda pequeña")
para("Se propone un primer lote ilustrativo, concentrado en productos que el autor conoce. La compra de sobres sueltos japoneses no se considera independiente: llegan en cajas, por lo que su coste unitario debe calcularse repartiendo el coste de cada caja entre los sobres vendibles y teniendo en cuenta mermas y embalaje. El cuadro siguiente muestra una inversión base antes de impuestos y obligaciones no calculadas. Las cantidades de stock, embalajes y promoción son supuestos de planificación, no compras efectuadas.")
table(["Concepto", "Supuesto de cálculo", "Importe"], [
    ("Lotes españoles", "20 × 13,50 € de adquisición", "270,00 €"),
    ("Lotes ingleses", "20 × 15,00 € de adquisición", "300,00 €"),
    ("Cajas MEGA Dream ex", "10 × 45,00 € puestas en almacén", "450,00 €"),
    ("Embalajes iniciales", "50 × 0,40 €", "20,00 €"),
    ("Dominio .es, primer año [13]", "Precio publicado, sin IVA", "5,99 €"),
    ("VPS, primer año [14]", "12 × 7,21 €, precio desde", "86,52 €"),
    ("Promoción inicial", "Reserva supuesta", "100,00 €"),
    ("Total base previsto", "Suma de partidas anteriores", "1.232,51 €")], [5.4, 6.5, 4.1])
para("De los 1.232,51 €, 1.020 € quedan inmovilizados en mercancía hasta venderse. Si se imputa también el trabajo de desarrollo, el coste económico total ilustrativo asciende a 1.712,51 €. No se suma una cuota tributaria fija inventada: el IVA de compras y ventas, la posible importación, la cotización y la tributación del beneficio dependen de la forma jurídica, del proveedor y del régimen aplicable. La Seguridad Social vincula la cotización de autónomos a tramos de rendimiento [17]; la Agencia Tributaria describe también un régimen de recargo de equivalencia para determinados comerciantes minoristas [18]. Ambas cuestiones deben comprobarse antes de fijar el capital real necesario.")
h2("8.4 Margen por venta y punto de equilibrio").paragraph_format.page_break_before = True
para("Para no confundir facturación con beneficio, la comparación se realiza sobre el precio de venta sin el IVA general supuesto. Se toman los precios visibles en la demostración: 34,90 € el lote español, 39,90 € el inglés y 89,90 € la caja MEGA Dream ex. Los costes de adquisición proceden de las aproximaciones indicadas antes y se tratan como importes comparables sin IVA recuperable. La comisión se calcula sobre el precio cobrado y se presupone 0,40 € de embalaje. El transporte se cobraría aparte al comprador por el mismo importe que costase contratarlo; una subvención del envío o una devolución reducirían el margen mostrado.")
table(["Producto", "Venta neta", "Compra", "Pago + embalaje", "Margen"], [
    ("Lote español", "28,84 €", "13,50 €", "0,77 € + 0,40 €", "14,17 €"),
    ("Lote inglés", "32,98 €", "15,00 €", "0,85 € + 0,40 €", "16,73 €"),
    ("Caja MEGA Dream ex", "74,30 €", "45,00 €", "1,60 € + 0,40 €", "27,30 €")], [4, 2.8, 2.3, 4.2, 2.7])
para("Estos márgenes son escenarios, no ganancias netas. De ellos todavía saldrían la promoción periódica, gestión, incidencias, comisiones de otros medios de pago, obligaciones fiscales y retribución del tiempo propio. Con una base mensual supuesta de 7,79 € de infraestructura (VPS y renovación de dominio prorrateada), 50 € de promoción y 50 € de gestión, los costes fijos considerados sumarían 107,79 €. Si todos los pedidos fueran de un lote inglés, harían falta 7 ventas para cubrir solo esa base (107,79 ÷ 16,73, redondeado al entero superior). Una cuota o coste mensual adicional de 150 € elevaría el umbral a 16 ventas; con 300 € adicionales serían 25. Ninguno de esos umbrales incluye una retribución completa del trabajo ni pérdidas por devoluciones.")
para("El crecimiento dependería de la rotación del inventario y de reinvertir una parte del margen disponible después de atender impuestos y costes. Comprar más cajas no garantiza ventas y retiene capital; conviene ampliar catálogo solo cuando los productos iniciales demuestren salida. Antes de lanzar la tienda se solicitarían presupuestos reales de proveedores, transporte, alojamiento compatible y asesoramiento fiscal. Así se podría convertir esta simulación en una previsión verificable.")

h1("9. Líneas de investigación y mejoras futuras")
para("La siguiente etapa natural es construir un panel de administración con acceso protegido para gestionar productos, categorías, fotografías, precios y existencias sin editar la base manualmente. También conviene crear una ficha de cliente y un historial de pedidos, siempre acompañados por una política de privacidad, seguridad y copias de respaldo adecuadas.")
para("En la experiencia de compra se podrían ampliar los filtros con criterios por idioma o formato, incorporar ordenación, un correo de contacto operativo y estados de pedido. La búsqueda y el filtro por categoría ya disponibles podrían evolucionar cuando creciese el catálogo. Para dar el salto a ventas reales harían falta una pasarela de pago, cálculo de envíos, notificaciones, facturación y tratamiento de devoluciones. Cada función tendría que diseñarse y probarse antes de presentarla como operativa.")
para("Desde el punto de vista de sistemas, la evolución incluiría despliegue en un servidor preparado para producción, HTTPS, supervisión, registros, copias automáticas, restauración probada y una base de datos adecuada a la carga. Podrían añadirse pruebas de accesibilidad y rendimiento, además de casos de concurrencia sobre las últimas unidades de un producto. La identidad visual y las imágenes requerirían una revisión de licencias para uso comercial.")

h1("10. Conclusiones")
para("He conseguido una versión funcional de la idea inicial: el catálogo presenta productos reales de TCG e incorpora búsqueda y filtros por categoría; las fichas permiten elegir unidades, el carrito reúne varias líneas, la página de contacto muestra la identidad de la tienda y la confirmación registra el pedido y descuenta el stock. La base de datos conserva los resultados entre ejecuciones. Las pruebas de integración respaldan el caso de compra completa y el caso de stock insuficiente, que son los puntos donde un error produciría datos incoherentes.")
para("La parte más importante que he aprendido es que una interfaz convincente necesita reglas sólidas detrás. El número de unidades visible en un formulario no basta: el servidor debe validarlo y la base de datos debe aplicar el cambio dentro de una transacción. También he comprendido la diferencia entre un pedido, que representa una compra, y sus líneas, que indican productos y cantidades. Esta separación hace posible explicar y ampliar el sistema con más claridad.")
para("El resultado es un prototipo local y académico, todavía lejos de una tienda pública. No hay pago, envío, cuentas ni administración comercial. La aplicación comunica expresamente estos límites. El proyecto sirve como fundamento técnico y visual para continuar trabajando en mi objetivo de crear una tienda propia, y me permite defender con ejemplos concretos cómo se relacionan frontend, backend y base de datos.")

h1("11. Biblioteca de recursos web y referencias")
para("Las consultas siguientes respaldan las decisiones técnicas y la identificación de los productos. Fecha de consulta: 13 de diciembre de 2026. Las capturas de las figuras 1 a 6 proceden de una ejecución local del proyecto; las composiciones de marca son propias y las fotografías de producto remiten a las fichas oficiales enlazadas desde la web. Los derechos de esas fotografías se reservan a sus titulares [12].")
for ref in [
    "[1] Python Software Foundation, «http.server — HTTP servers», documentación de Python 3.12. https://docs.python.org/3.12/library/http.server.html",
    "[2] Python Software Foundation, «sqlite3 — DB-API 2.0 interface for SQLite databases», documentación de Python. https://docs.python.org/3/library/sqlite3.html",
    "[3] SQLite Consortium, «Transaction» y «SQLite Is Transactional». https://www.sqlite.org/lang_transaction.html ; https://www.sqlite.org/transactional.html",
    "[4] The Pokémon Company International, «Celebración 30.º Aniversario: lote de sobres de mejora». https://www.pokemon.com/es/jcc-pokemon/galeria-de-productos/lote-de-sobres-de-mejora-de-celebracion-30-o-aniversario",
    "[5] The Pokémon Company International, «30th Celebration Booster Bundle». https://www.pokemon.com/us/pokemon-tcg/product-gallery/30th-celebration-booster-bundle",
    "[6] Pokémon Card Game, «MEGA Dream ex». https://www.pokemon-card.com/ex/m2a/",
    "[7] Pokémon Card Game, «Ninja Spinner». https://www.pokemon-card.com/ex/m4/",
    "[8] Pokémon Card Game, «The Glory of Team Rocket». https://www.pokemon-card.com/ex/sv10/",
    "[9] MDN Web Docs, «Using HTTP cookies». https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies",
    "[10] Cardmarket, «Pokémon Marketplace». https://www.cardmarket.com/en/Pokemon",
    "[11] TCGplayer, «Pokémon sealed products». https://www.tcgplayer.com/search/pokemon/product?Language=English&ProductTypeName=Sealed+Products&page=1&productLineName=pokemon&view=grid",
    "[12] The Pokémon Company International, «Terms of Use», apartado de propiedad intelectual. https://www.pokemon.com/us/terms-of-use/",
    "[13] OVHcloud, «Dominios: precios .es y renovación». https://www.ovhcloud.com/es-es/domains/",
    "[14] OVHcloud, «Servidores privados virtuales: precios VPS». https://www.ovhcloud.com/es-es/vps/",
    "[15] Stripe, «Precios de Payments en España». https://stripe.com/es/payments/pricing",
    "[16] Agencia Tributaria, «Tipos impositivos de IVA». https://sede.agenciatributaria.gob.es/Sede/iva/calculo-iva-repercutido-clientes/tipos-impositivos-iva.html",
    "[17] Seguridad Social, «Cotización de trabajadores autónomos en 2026». https://www.seg-social.es/wps/portal/wss/internet/Trabajadores/CotizacionRecaudacionTrabajadores/10721/10724/1320/1322/boni1?changeLanguage=es",
    "[18] Agencia Tributaria, «Recargo de equivalencia: en qué consiste». https://sede.agenciatributaria.gob.es/Sede/ayuda/manuales-videos-folletos/manuales-practicos/folleto-actividades-economicas/5-impuesto-sobre-valor-anadido/5_5-regimen-especial-recargo-equivalencia/5_5_2-que-consiste.html",
    "[19] IANA, «.example Top-Level Domain». https://www.iana.org/domains/root/db/example.html",
]:
    referencia(ref)

h1("12. Anexos")
h2("Anexo A. Datos de demostración")
para("El catálogo inicial se compone de ocho artículos visibles: dos lotes del 30.º aniversario en español e inglés, tres cajas japonesas y tres sobres japoneses de esas expansiones. Los precios y unidades son ejemplos introducidos para mostrar el funcionamiento. En una explotación real deberían revisarse periódicamente y proceder de datos comerciales verificables.")
table(["Grupo", "Artículos", "Finalidad en la demostración"], [
    ("30.º aniversario", "Dos lotes de seis sobres", "Comparar idiomas y elegir cantidades."),
    ("Cajas japonesas", "MEGA Dream ex, Ninja Spinner, Team Rocket", "Mostrar un formato y un precio distintos."),
    ("Sobres japoneses", "Un sobre de cada expansión japonesa", "Probar productos de menor precio y stock mayor.")], [4, 6, 6])
h2("Anexo B. Ejemplo de pedido y de cálculo")
para("En la captura de la figura 4 hay dos unidades del lote español a 34,90 € y una caja MEGA Dream ex a 89,90 €. El primer subtotal es 2 × 34,90 € = 69,80 €; el segundo, 1 × 89,90 € = 89,90 €. El total es 159,70 €. Tras confirmar, existe un pedido con dos líneas. «Dos unidades» no significa dos pedidos: representa la cantidad de la primera línea dentro del único pedido.")
h2("Anexo C. Relación entre requisitos y evidencia")
table(["Requisito", "Dónde se comprueba"], [
    ("Catálogo y ficha", "Figuras 1 a 3; rutas / y /producto."),
    ("Carrito y cantidades", "Figura 4; ruta /carrito y formularios de actualización."),
    ("Pedido y stock", "Figura 5; tablas pedidos y lineas_pedido; pruebas automáticas."),
    ("Instalación reproducible", "Manual del administrador y README.md."),
    ("Coste y continuidad", "Apartados 8 y 9 de esta memoria.")], [6.5, 9.5])

# Campo de número de página real en el pie de la plantilla.
footer = d.sections[0].footer.paragraphs[0]
footer.clear()
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = footer.add_run()
fldChar1 = OxmlElement("w:fldChar")
fldChar1.set(qn("w:fldCharType"), "begin")
instr = OxmlElement("w:instrText")
instr.set(qn("xml:space"), "preserve")
instr.text = " PAGE "
fldChar2 = OxmlElement("w:fldChar")
fldChar2.set(qn("w:fldCharType"), "end")
r._r.extend([fldChar1, instr, fldChar2])

d.core_properties.author = "Pablo Vázquez Uría"
d.core_properties.title = "Umbral TCG: tienda online de demostración"
d.save(DESTINO)
print(DESTINO)
print("Párrafos:", len(d.paragraphs), "Tablas:", len(d.tables), "Imágenes:", len(d.inline_shapes))
