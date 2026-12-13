from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from docx import Document
from docx.shared import Pt as DPt, RGBColor as DRGB

R=Path(__file__).resolve().parents[1]
OUT=R/'Presentacion Umbral TCG.pptx'
prs=Presentation(); prs.slide_width= Inches(13.333); prs.slide_height= Inches(7.5)
GREEN=RGBColor(17,58,50); GOLD=RGBColor(193,154,82); CREAM=RGBColor(246,243,235); INK=RGBColor(32,45,41); MINT=RGBColor(221,233,224)
slides=[
('Umbral TCG','Tienda online de cartas coleccionables','Proyecto fin de ciclo · Pablo Vázquez Uría', 'Presento Umbral TCG, un prototipo local de tienda online para productos Pokémon TCG. La idea parte de mi afición y de mi interés por crear en el futuro una tienda propia.'),
('Una idea personal, un reto técnico','De coleccionar cartas a modelar una tienda','Motivación · alcance académico','Desde pequeño colecciono cartas Pokémon y conozco parte del mercado por vender algunos productos online y mantener contacto con una tienda. El objetivo aquí es aprender construyendo un sistema que pueda explicar. Es una demostración local, no una tienda lista para operar.'),
('Qué puede hacer el prototipo','Catálogo → ficha → carrito → pedido','Recorrido completo de compra simulada','El usuario consulta el catálogo, abre una ficha, elige unidades, combina productos en el carrito y confirma. La confirmación guarda un pedido con sus líneas y descuenta stock. No hay cobro ni envío.'),
('Una arquitectura sencilla de explicar','Navegador · Python · SQLite','Frontend, backend y persistencia','El navegador presenta HTML y CSS. Python recibe peticiones HTTP, valida las cantidades y ejecuta la lógica de compra. SQLite almacena categorías, productos, carritos, pedidos y líneas. Esta arquitectura reduce dependencias y permite seguir el recorrido de los datos.'),
('Cinco tablas, cinco responsabilidades','categorias · productos · carritos · pedidos · lineas_pedido','Modelo relacional','Productos se relaciona con categorías. El carrito guarda selecciones temporales por sesión. Pedidos representa cada compra confirmada y lineas_pedido guarda los artículos, cantidades y precio unitario aplicado. Así un pedido puede tener varias líneas.'),
('Una unidad no es un pedido','1 pedido · 2 líneas · 3 unidades','Ejemplo para interpretar la base de datos','Si se compran dos unidades de un lote y una caja, se registra un pedido con dos líneas. La primera línea tiene cantidad dos y la segunda cantidad uno. El número de pedidos cuenta compras; la cantidad cuenta unidades dentro de cada línea.'),
('La compra se confirma como un bloque','Validar stock → guardar pedido y líneas → descontar stock','Transacción SQLite','Al confirmar, se comprueba que todas las líneas tengan stock. Los cambios se guardan en una transacción: si una línea falla, se revierte todo. Así evitamos que se descuente solo parte del carrito o quede un pedido incompleto.'),
('Interfaz y recorrido','Identidad Umbral TCG · precios y stock de muestra','Captura del catálogo', 'La interfaz usa verde oscuro, marfil y dorado para mantener una identidad coherente. Las imágenes de productos se presentan en fondos creados para la tienda. La captura actual ya muestra la búsqueda y los filtros por categoría junto al catálogo.'),
('Comprobaciones realizadas','Compra correcta · stock insuficiente','Pruebas automatizadas y revisión manual','Las pruebas automatizadas emplean una base SQLite temporal. Comprueban una compra con varias líneas y otra que supera el stock. En el segundo caso no se guarda un pedido ni se conserva una reducción parcial de existencias.'),
('Viabilidad con números explícitos','Stock inicial · gastos de puesta en marcha · margen','Escenario orientativo, no previsión garantizada','El escenario de la memoria suma 1.232,51 euros de inversión base con lotes, cajas, embalaje, dominio, VPS y promoción. Los costes de proveedor son aproximaciones personales del autor. El margen unitario aún debe cubrir gastos, impuestos, incidencias y trabajo.'),
('Límites y siguiente etapa','Seguridad · pagos · envíos · panel de administración','Qué falta para una tienda real','El prototipo no gestiona clientes, pagos, envíos ni administración web y no debe publicarse como comercio operativo. El siguiente paso de esta entrega es grabar y practicar el vídeo de demostración. Para una tienda real habría que estudiar despliegue seguro, pagos, fiscalidad y operación con proveedores.'),
('Conclusión','Un flujo completo que puedo explicar','Gracias · preguntas','He conectado interfaz, servidor y base de datos en un recorrido completo. El resultado demuestra la compra simulada y el control de stock, y me sirve como base técnica para aprender y seguir desarrollando la idea de Umbral TCG.')]
def textbox(slide,x,y,w,h,txt,size,color,bold=False):
    box=slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf=box.text_frame; tf.word_wrap=True
    p=tf.paragraphs[0]; p.text=txt; p.font.name='Aptos'; p.font.size=Pt(size); p.font.bold=bold; p.font.color.rgb=color
    return box
tiempos = [20, 35, 40, 40, 45, 40, 45, 30, 35, 50, 40, 30]
for i,(title,sub,label,note) in enumerate(slides):
    s=prs.slides.add_slide(prs.slide_layouts[6]); bg=s.background.fill; bg.solid(); bg.fore_color.rgb=GREEN if i in (0,11) else CREAM
    dark=i in (0,11); fg=CREAM if dark else INK; acc=GOLD
    # gold chapter marker and consistent header/footer
    bar=s.shapes.add_shape(1, Inches(.62), Inches(.72), Inches(.10), Inches(.75)); bar.fill.solid(); bar.fill.fore_color.rgb=acc; bar.line.fill.background()
    textbox(s,.95,.67,11.6,.38,label.upper(),12,acc,True)
    textbox(s,.95,1.35,11.5,1.05,title,30,fg,True)
    textbox(s,.98,2.38,11.3,.55,sub,18,fg,False)
    if i==7:
        s.shapes.add_picture(str(R/'capturas_memoria'/'01-catalogo.png'), Inches(3.966), Inches(3.0), width=Inches(5.4), height=Inches(3.75))
        textbox(s,1.05,6.83,11,.3,'Captura local de demostración · productos e imágenes sujetos a sus fuentes oficiales',10,fg)
    else:
        lines=note.split('. ')
        for j,line in enumerate(lines):
            if line and not line.endswith('.'): line+='.'
            y=3.35+j*.70
            shp=s.shapes.add_shape(1, Inches(1.05), Inches(y+.08), Inches(.18), Inches(.18)); shp.fill.solid(); shp.fill.fore_color.rgb=acc; shp.line.fill.background()
            textbox(s,1.48,y,10.7,.58,line,19,fg)
    textbox(s,.95,7.08,11,.22,'UMBRAL TCG  ·  PROYECTO FIN DE CICLO',9,acc,True)
    textbox(s,12.0,7.06,.5,.24,f'{i+1:02}',10,acc,True)
    s.notes_slide.notes_text_frame.text=f'Guion orientativo ({tiempos[i]} s): {note}'
prs.save(OUT)

# Guía práctica complementaria, en lenguaje oral.
doc=Document(); sec=doc.sections[0]; sec.page_width=Inches(8.27); sec.page_height=Inches(11.69); sec.top_margin=Inches(.7); sec.bottom_margin=Inches(.7)
doc.styles['Normal'].font.name='Arial'; doc.styles['Normal'].font.size=DPt(11)
doc.styles['Title'].font.name='Arial'; doc.styles['Title'].font.size=DPt(26); doc.styles['Title'].font.bold=True; doc.styles['Title'].font.color.rgb=DRGB(17,58,50)
doc.styles['Heading 1'].font.name='Arial'; doc.styles['Heading 1'].font.color.rgb=DRGB(17,74,63); doc.styles['Heading 1'].font.size=DPt(16)
doc.styles['Heading 2'].font.name='Arial'; doc.styles['Heading 2'].font.color.rgb=DRGB(83,106,98); doc.styles['Heading 2'].font.size=DPt(13)
doc.add_heading('Guía de defensa · Umbral TCG',0)
doc.add_paragraph('Pablo Vázquez Uría · Proyecto fin de ciclo ASIR')
doc.add_heading('Estructura de 10 minutos',1)
pasos_demo = [
    'Abrir el catálogo y localizar Ninja Spinner con la búsqueda; aplicar «Cajas japonesas» para dejar un resultado.',
    'Abrir la ficha de Ninja Spinner, seleccionar dos unidades y añadirlas al carrito.',
    'Volver al catálogo, abrir MEGA Dream ex y añadir una unidad.',
    'En el carrito, señalar las dos líneas, cantidades y total antes de confirmar.',
    'Confirmar el pedido simulado y mostrar su número, productos, cantidades y total.',
    'Volver al catálogo para comprobar que el stock refleja la compra.',
    'Abrir Contacto y cerrar recordando que no hay pagos ni envíos reales.'
]
for idx,(title,sub,label,note) in enumerate(slides,1):
    doc.add_heading(f'{idx}. {title} · {sub}',2)
    doc.add_paragraph(note)
    doc.add_paragraph(f'Tiempo orientativo: {tiempos[idx-1]} segundos.')
    if idx == 8:
        doc.add_heading('Demostración en directo · 2 min 30 s',2)
        doc.add_paragraph('La demostración ya está incluida en el límite de diez minutos. Mantén abierto Chrome con la tienda local; no improvises la cantidad y revisa que el stock de muestra sea suficiente.')
        for t in pasos_demo:
            doc.add_paragraph(t,style='List Number')
doc.add_heading('Guion del vídeo de demostración · aprox. 2 min 35 s',1)
doc.add_paragraph('Graba la pantalla y tu voz. Deja visible el navegador y mueve el cursor con calma. Este recorrido usa una compra de prueba; al terminar, la base de datos de esa carpeta conservará el pedido y el stock reducido.')
video = [
    ('00:00–00:15 · Portada', '«Esta es Umbral TCG, una tienda local de demostración para productos Pokémon. La idea nace de mi afición por coleccionar y del interés por crear una tienda propia en el futuro.»'),
    ('00:15–00:40 · Búsqueda y filtros', '«En el catálogo puedo buscar por nombre y filtrar por categoría. Si busco Ninja Spinner y elijo Cajas japonesas, queda la caja de esa expansión.»'),
    ('00:40–01:05 · Ficha y unidades', '«La ficha muestra idioma, formato, precio y stock. Selecciono dos unidades y las añado al carrito; el servidor comprueba que la cantidad sea válida.»'),
    ('01:05–01:25 · Segundo producto', '«Añado también una caja MEGA Dream ex. Así puedo enseñar una cesta con productos distintos antes de confirmarla.»'),
    ('01:25–01:55 · Carrito y pedido', '«El carrito resume dos líneas, sus cantidades y el total. Al confirmar, se crea un pedido con esas líneas y se descuenta el stock en una operación conjunta.»'),
    ('01:55–02:15 · Resultado', '«Aquí aparece el número del pedido, los productos, las unidades y el total. Un pedido es la compra completa; cada línea representa un producto y su cantidad.»'),
    ('02:15–02:35 · Contacto y límites', '«La página de contacto usa un correo ficticio. Todo funciona localmente para la demostración, pero no se realiza ningún pago ni envío.»')
]
for momento, texto in video:
    p=doc.add_paragraph()
    r=p.add_run(momento + '\n'); r.bold=True; r.font.color.rgb=DRGB(17,74,63)
    p.add_run(texto)
doc.add_heading('Preparar otra grabación con stock limpio',2)
doc.add_paragraph('Hazlo solo en la carpeta del paquete de entrega: cierra la ventana «Servidor Umbral TCG», abre su subcarpeta datos y elimina tienda.sqlite3. Al volver a iniciar la tienda, se crea una base nueva con el catálogo de muestra. No borres la base de la carpeta de trabajo si quieres conservar sus pedidos.')
doc.add_heading('Preguntas probables',1)
qa=[('¿Por qué Python y SQLite?','Porque permiten explicar el recorrido HTTP y la persistencia sin dependencias complejas; para crecer habría que valorar un framework y una base servidor.'),('¿Qué ocurre si falta stock?','La compra completa se revierte; no se guarda un pedido parcial.'),('¿Qué diferencia hay entre pedido y línea?','Pedido es la compra; cada línea identifica un producto, cantidad y precio unitario.'),('¿La tienda está lista para vender?','No. Es local y simulada; faltan pagos, seguridad de producción, logística, obligaciones legales y gestión real.'),('¿Cómo se probaron las compras?','Con pruebas automatizadas contra una base temporal, separada de los datos de demostración.'),('¿Qué harías después?','Grabar y practicar el vídeo de demostración; a continuación, construir administración protegida y estudiar despliegue seguro, pagos y envíos tras revisar la viabilidad y los requisitos.')]
for q,a in qa:
    p=doc.add_paragraph(); r=p.add_run(q); r.bold=True; r.font.color.rgb=DRGB(17,74,63)
    doc.add_paragraph(a)
doc.add_heading('Consejos para exponer',1)
for t in ['No leas las diapositivas: úsalas como mapa y explica el recorrido con tus palabras.','Enseña primero el funcionamiento y después el detalle técnico.','Si algo no está implementado, dilo con claridad y explica cómo lo abordarías.','Practica la demo una vez antes de la defensa y mantén abierta la tienda local.']:
    doc.add_paragraph(t,style='List Bullet')
doc.save(R/'Guía de defensa TCG.docx')
print(OUT)
