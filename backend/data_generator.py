import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Configuración
n_productos = 200
n_clientes = 10000
n_registros = 200000

# Categorías electrónicas con rangos de precio y venta
categorias = {
    "Laptop": {"precio": (800, 2500), "cantidad": (1, 3)},
    "Smartphone": {"precio": (300, 1500), "cantidad": (1, 5)},
    "Tablet": {"precio": (200, 900), "cantidad": (1, 4)},
    "Audifonos": {"precio": (20, 300), "cantidad": (1, 8)},
    "Monitor": {"precio": (150, 1200), "cantidad": (1, 3)},
    "Teclado": {"precio": (20, 200), "cantidad": (1, 6)},
    "Mouse": {"precio": (10, 150), "cantidad": (1, 6)},
    "Consola": {"precio": (300, 800), "cantidad": (1, 2)},
    "TV": {"precio": (400, 3000), "cantidad": (1, 2)},
    "Camara": {"precio": (250, 2000), "cantidad": (1, 2)},
}

# Crear productos con categoría asignada
productos = []
producto_categoria = {}
for i in range(1, n_productos + 1):
    categoria = random.choice(list(categorias.keys()))
    nombre = f"{categoria}_{i}"
    productos.append(nombre)
    producto_categoria[nombre] = categoria

clientes = [f"Cliente_{i}" for i in range(1, n_clientes + 1)]

registros = []

# Fechas simuladas desde agosto 2025 a febrero 2026
start_date = datetime(2025, 8, 1)
end_date = datetime(2026, 2, 28)
delta_days = (end_date - start_date).days

for _ in range(n_registros):
    producto = random.choice(productos)
    categoria = producto_categoria[producto]
    config = categorias[categoria]

    precio = round(np.random.uniform(*config["precio"]), 2)
    cantidad = np.random.randint(*config["cantidad"])
    cliente = random.choice(clientes)

    # Fecha aleatoria dentro del rango
    fecha_compra = start_date + timedelta(days=random.randint(0, delta_days))

    # Determinar temporada según mes
    if fecha_compra.month in [8, 9, 10, 11, 12]:
        temporada = "Verano"
    else:  # Enero, Febrero
        temporada = "Invierno"

    registros.append({
        "producto": producto,
        "categoria": categoria,
        "cliente": cliente,
        "precio_unitario": precio,
        "cantidad": cantidad,
        "total_venta": round(precio * cantidad, 2),
        "temporada": temporada,
        "fecha_compra": fecha_compra.date()  # solo fecha
    })

df = pd.DataFrame(registros)

# Guardar CSV final con solo los campos requeridos
df.to_csv("dataset_big_data.csv", index=False)
print("CSV generado correctamente: dataset_big_data.csv")