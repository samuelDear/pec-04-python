from .database import conn
from fastapi import APIRouter, HTTPException
from .modelos import CompanyInput
import logging

logger = logging.getLogger(__name__)

######################### COMPANIAS ##############################  
routerCompanies = APIRouter(
    prefix="/companies",
    tags=["Companies"]
)

@routerCompanies.post(
    "/",
    summary = "Crear una compañia",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "mensaje": "La compañia 2 fue creada con exito",
                        "id": 2
                    }    
                }
            }
        },
        409: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "La compania 'string' ya se encuentra registrada"
                    }
                }
            }
        },
    }
)
async def createCompany(body: CompanyInput):
    """
    Crear una compañia con su nombre
    
    - **name**: Nombre de la compañia *(Requerido)*
    """
    
    try:
        # Parametros
        name = body.name
        db = conn()
        cursor = db.cursor()
        
        # Validamos si ya existe la compania
        res = cursor.execute("""
            SELECT id FROM companies
            WHERE name = ?
            LIMIT 1
            """,
            (name,)
        ).fetchall()
        
        # Si es mayor a 0, ya existe
        if len(res) > 0:
            db.close()
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"La compania '{name}' ya se encuentra registrada"
            )
        
        # Guardamos la compania
        cursor.execute(
            """INSERT INTO companies (
                name, createdat, updatedat
            ) VALUES (
                ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
            ) RETURNING id
            """,
            (name,)
        )
        createdid = cursor.fetchone()[0]
        db.commit()
    finally:
        db.close()
        
    
    return {"mensaje": f"La compañia '{name}' fue creada con exito", "id": createdid}

@routerCompanies.get("/")
def listCompanies():
    """
    Listar las compañias registradas
        
    """
        
    try:
        db = conn()
        cursor = db.cursor()
        # Consultamos las compnias
        res = cursor.execute("SELECT id, name, createdat, updatedat FROM companies")
        rows = res.fetchall()
    finally:
        db.close()

    return rows

@routerCompanies.get("/{id}")
async def getCompanyByID(id: int):
    try:
        # Parametros
        db = conn()
        cursor = db.cursor()
        
        # Obtenemos la compania
        cursor.execute(
            """SELECT id, name, createdat, updatedat FROM companies
            WHERE id = ?
            """,
            (id,)
        )
        company = cursor.fetchone()
        
        # Validamos si existe
        if company is None:
            db.close()
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"La compania ID {id} no fue encontrada"
            )
        
    finally:
        db.close()
        
    
    return {"entry": company}
