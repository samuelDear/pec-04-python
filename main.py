from fastapi import FastAPI

# Instanciamos la app
app = FastAPI()

origins = [
    "http://127.0.0.1:5500"
]