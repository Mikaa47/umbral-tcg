from pathlib import Path
from docx import Document
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

R = Path(__file__).resolve().parents[1]
p = R / 'herramientas/crear_memoria.py'
s = p.read_text(encoding='utf-8')
replacements = {
 'Las dos pruebas terminan correctamente en la versión documentada.': 'La batería contiene cuatro pruebas que comprueban también compra directa, aislamiento entre sesiones, cambio y eliminación de unidades y rechazo de cantidades inválidas.',
 'El puerto 8000 de localhost debe estar libre.': 'En Windows debe existir un puerto local libre entre 8000 y 8010; con el inicio manual se utiliza el puerto 8000.',
 'y Python 3 con soporte': 'y Python 3.12 o posterior con soporte',
 'El mensaje «Tienda disponible en http://localhost:8000» indica que el servidor está listo. El acceso directo detecta si el puerto 8000 ya está en uso y evita lanzar un segundo servidor.': 'El lanzador comprueba que el servidor responde antes de abrir el navegador. Reutiliza una instancia que tenga el mismo código; si el puerto está ocupado por otra aplicación o versión, busca otro puerto libre.',
 'el nombre o «Elegir unidades»': 'el nombre o «Detalles»',
 'Figura 1. Portada y comienzo del catálogo.': 'Figura 1. Portada de Umbral TCG.',
 'El logotipo propio aparece en la cabecera y sobre la composición de cada producto.': 'El logotipo propio aparece en la cabecera y en las fichas de producto.',
 'Captura propia; fotografía de producto: [4].': 'Captura propia; fotografía de producto: [5].',
}
for a,b in replacements.items():
    s=s.replace(a,b)
p.write_text(s,encoding='utf-8')

# Actualizar también las indicaciones de la guía sin sugerir borrar una base activa.
p = R / 'herramientas/crear_defensa.py'
s = p.read_text(encoding='utf-8')
s=s.replace('El siguiente paso de esta entrega es grabar y practicar el vídeo de demostración. ', '')
s=s.replace('Hazlo solo en la carpeta del paquete de entrega: cierra la ventana «Servidor Umbral TCG», abre su subcarpeta datos y elimina tienda.sqlite3. Al volver a iniciar la tienda, se crea una base nueva con el catálogo de muestra. No borres la base de la carpeta de trabajo si quieres conservar sus pedidos.', 'Antes de grabar, comprueba el stock de los productos del recorrido. El servidor puede seguir activo en segundo plano aunque cierres Chrome. Conserva una copia de la base de datos y evita modificarla mientras el servidor esté en ejecución. La grabación puede realizarse con cualquier producto que tenga suficientes unidades.')
p.write_text(s,encoding='utf-8')
