# Umbral TCG

Tienda local de demostración para productos del juego de cartas coleccionables Pokémon. Permite consultar el catálogo, elegir unidades, preparar un carrito, confirmar pedidos simulados y visitar una página de contacto. **No realiza pagos ni envíos.** Los precios y las existencias son ejemplos. El correo mostrado en «Contacto» es ficticio y no recibe mensajes.

**Repositorio público del proyecto:** [github.com/Mikaa47/umbral-tcg](https://github.com/Mikaa47/umbral-tcg)

## Requisitos

- Python 3.12 o posterior.
- Navegador web moderno.
- Un puerto local libre entre 8000 y 8010.

No necesita instalar paquetes de Python ni un servidor de base de datos. Utiliza la biblioteca estándar y SQLite.

## Inicio

En Windows, abrir esta carpeta y hacer doble clic en `iniciar_tienda.bat`. Ese archivo sirve como acceso de inicio: inicia la tienda y abre Chrome automáticamente cuando detecta que el servidor responde. Reutiliza la tienda si ya está abierta con el mismo código; en caso contrario elige un puerto libre entre 8000 y 8010. El servidor se ejecuta en segundo plano. Para que funcione en otro ordenador, debe tener Python 3.12 o posterior instalado y permitir ejecutar el archivo `.bat`.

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
| `Documentación/Memoria Umbral TCG.pdf` | Memoria final del proyecto. |
| `Documentación/Presentacion Umbral TCG.pdf` | Diapositivas de apoyo para la defensa. |
| `Documentación/Demo Umbral TCG.mp4` | Demo visual guiada de la aplicación. |
| `Evidencias/Capturas/` | Capturas actuales de catálogo, ficha, carrito, pedido y contacto. |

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

## Revisión de funcionamiento

La batería automatizada utiliza una base temporal: comprueba compra directa, compra de varios artículos con descuento de stock, cancelación completa cuando falta stock, separación de carritos entre navegadores, cambio y eliminación de unidades y rechazo de cantidades inválidas. Los filtros y búsquedas se conservan al recargar.

Algunas cajas usan imágenes de la expansión como referencia y se señalan expresamente. No todas las imágenes representan el embalaje exacto.
