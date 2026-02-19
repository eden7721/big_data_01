import os
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import pandas as pd
import io

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Directorios
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

df = None  # Variable global para el dataset

# -------------------------------
# Ruta principal: carga HTML
# -------------------------------
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# -------------------------------
# Subir archivo CSV
# -------------------------------
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    global df
    contents = await file.read()
    df = pd.read_csv(io.StringIO(contents.decode("utf-8")))

    # Convertir fecha_compra a datetime si existe
    if "fecha_compra" in df.columns:
        df["fecha_compra"] = pd.to_datetime(df["fecha_compra"], errors="coerce")
    
    return {"message": f"Archivo cargado correctamente. Registros: {len(df)}"}

# -------------------------------
# Análisis simple (Alta/Baja Demanda)
# -------------------------------
@app.get("/analizar/{tipo}")
async def analizar(tipo: str, temporada: str = None):
    global df
    if df is None:
        return {"error": "No hay datos cargados"}

    df_temp = df[df["temporada"] == temporada] if temporada else df
    ventas = df_temp.groupby("producto")["cantidad"].sum()

    if tipo == "alta":
        resultado = ventas.sort_values(ascending=False).head(10)
    elif tipo == "baja":
        resultado = ventas.sort_values(ascending=True).head(10)
    else:
        return {"error": "Tipo de análisis no válido"}

    return [{"producto": p, "valor": int(c)} for p, c in resultado.items()]

# -------------------------------
# Endpoint de reportes móviles
# -------------------------------
@app.get("/movil", response_class=HTMLResponse)
async def movil(request: Request):
    return templates.TemplateResponse("movil.html", {"request": request})

@app.get("/reportes")
async def reportes(temporada: str = None):
    global df
    if df is None:
        return {"error": "No hay datos cargados"}

    df_temp = df[df["temporada"] == temporada] if temporada else df

    # 1️⃣ Top 5 productos más comprados
    top_alta = df_temp.groupby("producto")["cantidad"].sum().sort_values(ascending=False).head(5)

    # 2️⃣ Top 5 productos menos comprados
    top_baja = df_temp.groupby("producto")["cantidad"].sum().sort_values(ascending=True).head(5)

    # 3️⃣ Ventas por categoría
    ventas_categoria = df_temp.groupby("categoria")["cantidad"].sum()

    # 4️⃣ Ingresos por producto
    ingresos_producto = df_temp.groupby("producto")["total_venta"].sum()

    # 5️⃣ Producto estrella de la temporada
    producto_estrella = top_alta.index[0] if not top_alta.empty else None
    cantidad_estrella = int(top_alta.iloc[0]) if not top_alta.empty else 0

    return {
        "top_alta": [{"producto": p, "cantidad": int(c)} for p, c in top_alta.items()],
        "top_baja": [{"producto": p, "cantidad": int(c)} for p, c in top_baja.items()],
        "ventas_categoria": [{"categoria": c, "cantidad": int(q)} for c, q in ventas_categoria.items()],
        "ingresos_producto": [{"producto": p, "total_venta": float(v)} for p, v in ingresos_producto.items()],
        "producto_estrella": {
            "producto": producto_estrella,
            "cantidad": cantidad_estrella
        }
    }

# -------------------------------
# Nuevo: análisis por período de ventas
# -------------------------------
@app.get("/analizar_periodo")
async def analizar_periodo(periodo: str = "mensual", temporada: str = None):
    """
    Analiza ventas por período: mensual, semanal o diario.
    Se puede filtrar por temporada.
    """
    global df
    if df is None:
        return {"error": "No hay datos cargados"}
    
    if "fecha_compra" not in df.columns:
        return {"error": "El CSV no tiene columna fecha_compra"}

    df_temp = df[df["temporada"] == temporada] if temporada else df.copy()

    # Crear columna de período
    if periodo == "mensual":
        df_temp["periodo"] = df_temp["fecha_compra"].dt.to_period("M")
    elif periodo == "semanal":
        df_temp["periodo"] = df_temp["fecha_compra"].dt.to_period("W")
    else:  # diario
        df_temp["periodo"] = df_temp["fecha_compra"].dt.to_period("D")

    ventas_periodo = df_temp.groupby("periodo")["total_venta"].sum().sort_index()
    
    return [{"periodo": str(p), "total_venta": float(v)} for p, v in ventas_periodo.items()]