# Umbral TCG

Tienda local de demostración para productos del juego de cartas coleccionables Pokémon. El proyecto conecta un catálogo web, un servidor Python y una base de datos SQLite para mostrar un recorrido de compra completo.

La aplicación es académica y local: no cobra pagos, no gestiona envíos y no está publicada en Internet. Los precios, el stock y el correo de contacto son datos de demostración.

**Repositorio público del proyecto:** [github.com/Mikaa47/umbral-tcg](https://github.com/Mikaa47/umbral-tcg). Este enlace identifica el repositorio; el proyecto se debe subir allí para que el profesorado pueda consultar sus archivos y commits.

## Inicio rápido en Windows

**Requisito:** Python 3.12 o posterior instalado en Windows y un navegador moderno.

1. Haz doble clic en `iniciar_tienda.bat`.
2. Se abrirá Umbral TCG en el navegador predeterminado.
3. Mantén abierta la ventana «Servidor Umbral TCG» mientras uses la web.

La URL local es `http://localhost:8000`. Para exponer, comparte la ventana del navegador en el mismo ordenador que ejecuta el servidor. No hace falta instalar paquetes Python ni un servidor de base de datos.

La primera ejecución crea `datos/tienda.sqlite3` con el esquema y el catálogo de muestra. Los siguientes inicios conservan los pedidos y existencias. Si quieres repetir una demostración desde cero, cierra la ventana del servidor, elimina `datos/tienda.sqlite3` y vuelve a abrir el acceso directo.

## Funciones de la tienda

- Catálogo de ocho productos de muestra, con fotografías y composición visual propias para Umbral TCG.
- Búsqueda por texto y filtros por categoría.
- Fichas con idioma, formato, precio, stock y selector de unidades.
- Carrito con distintos productos, cantidades y total.
- Confirmación de pedido simulada y descuento de stock.
- Página de contacto con una dirección ficticia que no recibe mensajes.

## Recorrido para la demostración

1. Busca «Ninja Spinner» y selecciona la categoría «Cajas japonesas».
2. Abre la ficha, elige unidades y añade el producto al carrito.
3. Añade otro producto y revisa las líneas y el total.
4. Confirma la compra simulada y enseña el número, los productos y las cantidades.
5. Vuelve al catálogo y observa el stock actualizado.

Una compra con dos productos crea **un pedido y dos líneas**. La cantidad de una línea expresa unidades, no el número de pedidos. El pedido se guarda en una transacción: si no hay stock suficiente en alguna línea, no queda una compra parcial.

## Organización de los archivos

| Ruta | Contenido |
| --- | --- |
| `tienda.py` | Servidor HTTP, páginas, carrito, validaciones y lógica de pedidos. |
| `estilos.css` | Identidad visual y adaptación de la interfaz. |
| `iniciar_tienda.bat` | Acceso directo de Windows para iniciar servidor y navegador. |
| `datos/esquema.sql` | Tablas y restricciones iniciales de SQLite. |
| `datos/tienda.sqlite3` | Base persistente, creada al primer inicio. |
| `imagenes/` | Logotipo y composiciones visuales de los productos. |
| `pruebas/test_compra.py` | Pruebas de compra y control de stock con datos temporales. |
| `Documentación/` | Memoria, presentación y guías para la defensa. |
| `Evidencias/Capturas/` | Capturas de catálogo, ficha, carrito, pedido y contacto. |

## Base de datos

`categorias` clasifica los productos. `productos` guarda descripción, idioma, formato, precio en céntimos y stock. `carritos` conserva la selección temporal del navegador. `pedidos` identifica cada compra confirmada y `lineas_pedido` almacena productos, cantidades y precios aplicados.

## Comprobaciones automáticas

Desde esta carpeta, un docente o revisor puede ejecutar:

```text
python -m unittest discover -s pruebas -v
```

Las pruebas utilizan una base temporal y no modifican el catálogo ni los pedidos de demostración.

## Material de defensa

- `Documentación/Memoria Umbral TCG.pdf`: memoria lista para lectura e impresión.
- `Documentación/Memoria Umbral TCG.docx`: versión editable.
- `Documentación/Presentacion Umbral TCG.pptx`: diapositivas de apoyo.
- `Documentación/Guía de defensa TCG.pdf` y `.docx`: mapa de diez minutos, demo en directo, preguntas probables y guion hablado para el vídeo.

## Lista de cierre según los requisitos del centro

- [x] Memoria con los apartados exigidos, aplicación local, README completo, presentación y guía de defensa.
- [x] Esquema SQL, datos de prueba iniciales y pasos de puesta en marcha documentados.
- [ ] Vídeo de la demostración: **pendiente de grabar e incorporar**; es obligatorio.
- [ ] Repositorio remoto con commits: el repositorio público ya está creado en GitHub. Falta publicar los archivos del proyecto y comprobar que el historial incluye los commits requeridos.
- [ ] Entrega formal: subir memoria, proyecto, diapositivas y vídeo a la plataforma indicada por el tutor antes del **14 de diciembre a las 20:00**.

## Límites

La aplicación está enlazada a `localhost`. No incluye cuentas de cliente, panel de administración web, pasarela de pago, envíos ni la infraestructura de seguridad necesaria para funcionar como comercio real.
