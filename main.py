from fastapi import FastAPI
from app.database import init
from app.logic import routerCompanies, routerCategories, routerVideogames

import logging

# Inicializacion del logger
logging.basicConfig(
    filename='api.log',
    encoding='utf-8',
    format='%(asctime)s %(levelname)-8s %(message)s',
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Inicialozamos la BD
init()

# Instanciamos la app
app = FastAPI(
    title="GAME API",
    description="API para gestionar videojuegos",
    version="1.0.0"
)

origins = [
    "http://127.0.0.1:5500"
]

app.include_router(routerCompanies)
app.include_router(routerCategories)
app.include_router(routerVideogames)

@app.get("/")
async def root():
    """
    Ruta raiz
    """
    return {"message": "API funcionando"}