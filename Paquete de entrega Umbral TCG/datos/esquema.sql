CREATE TABLE categorias (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE productos (
    id INTEGER PRIMARY KEY,
    categoria_id INTEGER NOT NULL REFERENCES categorias(id),
    nombre TEXT NOT NULL,
    precio_centimos INTEGER NOT NULL CHECK (precio_centimos >= 0),
    stock INTEGER NOT NULL CHECK (stock >= 0),
    descripcion TEXT NOT NULL DEFAULT '',
    idioma TEXT NOT NULL DEFAULT '',
    formato TEXT NOT NULL DEFAULT '',
    fuente_url TEXT NOT NULL DEFAULT '',
    visible INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE pedidos (
    id INTEGER PRIMARY KEY,
    creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE lineas_pedido (
    pedido_id INTEGER NOT NULL REFERENCES pedidos(id),
    producto_id INTEGER NOT NULL REFERENCES productos(id),
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario_centimos INTEGER NOT NULL CHECK (precio_unitario_centimos >= 0),
    PRIMARY KEY (pedido_id, producto_id)
);
