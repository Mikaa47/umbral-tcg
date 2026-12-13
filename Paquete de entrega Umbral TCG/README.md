# Umbral TCG

Tienda local de demostración para productos del juego de cartas coleccionables Pokémon. Permite consultar el catálogo, elegir unidades, preparar un carrito, confirmar pedidos simulados y visitar una página de contacto. **No realiza pagos ni envíos.** Los precios y las existencias son ejemplos. El correo mostrado en «Contacto» es ficticio y no recibe mensajes.

**Repositorio público del proyecto:** [github.com/Mikaa47/umbral-tcg](https://github.com/Mikaa47/umbral-tcg)

## Requisitos

- Python 3.12 o posterior.
- Navegador web moderno.
- Puerto 8000 de `localhost` libre.

No necesita instalar paquetes de Python ni un servidor de base de datos. Utiliza la biblioteca estándar y SQLite.

## Inicio

En Windows, iniciar la tienda con doble clic en `iniciar_tienda.bat`. Si ya está abierta una versión de Umbral iniciada desde esta carpeta, el acceso directo la reinicia para cargar los últimos cambios; después abre la tienda en el navegador predeterminado. Deja abierta la ventana «Servidor Umbral TCG» mientras uses la web. Si el puerto 8000 lo ocupa otra aplicación, el acceso directo conserva ese proceso y muestra el aviso.

También se puede iniciar desde una terminal abierta en esta carpeta con `python tienda.py` (o `py -3 tienda.py`, si ese es el comando disponible). No necesita instalar paquetes adicionales.

El primer arranque crea `datos/tienda.sqlite3` con los productos de muestra. Los siguientes arranques conservan los pedidos y existencias de esa base.

## Recorrido de demostración

1. Abrir el catálogo y una ficha de producto.
2. Elegir unidades y pulsar **Añadir al carrito**.
3. Añadir otro producto, consultar **Carrito** y modificar una cantidad.
4. Confirmar el pedido simulado y observar su número, líneas y total.
5. Volver al catálogo para comprobar que el stock ha disminuido.

También se puede usar **Comprar ahora** desde una ficha para confirmar directamente un solo producto.

## Archivos principales

| Ruta | Función |
| --- | --- |
| `tienda.py` | Servidor HTTP, vistas, carrito, validaciones y pedidos. |
| `estilos.css` | Diseño adaptable, colores, animaciones y estados de interacción. |
| `interacciones.js` | Búsqueda y filtros en vivo, favoritos, selectores de cantidad y animaciones de entrada. |
| `iniciar_tienda.bat` | Acceso directo para iniciar el servidor en Windows. |
| `datos/esquema.sql` | Definición inicial de la base de datos. |
| `datos/tienda.sqlite3` | Base local persistente, creada al iniciar. |
| `imagenes/` | Logotipo y composiciones visuales. |
| `pruebas/test_compra.py` | Pruebas de compra y control de stock. |
| `Documentación/Memoria Umbral TCG.docx` y `.pdf` | Memoria basada en la plantilla del centro. |
| `Documentación/Presentacion Umbral TCG.pptx` | Apoyo visual para la exposición. |
| `Documentación/Guía de defensa TCG.docx` y `.pdf` | Guion sencillo para preparar la demo y la defensa. |

## Base de datos

`categorias` clasifica los productos. `productos` guarda descripción, idioma, formato, precio en céntimos y stock. `carritos` conserva la selección anónima del navegador. `pedidos` identifica cada compra simulada y `lineas_pedido` almacena productos, cantidades y precios aplicados.

Una compra con dos productos crea **un pedido y dos líneas**. La cantidad de una línea expresa unidades, no el número de pedidos. La confirmación utiliza una transacción: si falta stock en una línea, no se guarda ningún cambio parcial.

## Pruebas

```text
python -m unittest discover -s pruebas -v
```

Las pruebas usan bases temporales y no modifican `datos/tienda.sqlite3`.

## Alcance

La aplicación está enlazada a `localhost` y se ha diseñado para una demostración académica. No incluye cuentas de cliente, panel de administración web, pasarela de pago, envíos ni la infraestructura de seguridad necesaria para publicarse como comercio real.
