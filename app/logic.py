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
            AND isdeleted = 0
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

@routerCompanies.get(
    "/",
    summary = "Listar compañias",
)
def listCompanies():
    """
    Listar las compañias registradas
        
    """
        
    try:
        db = conn()
        cursor = db.cursor()
        # Consultamos las compnias
        res = cursor.execute("""
            SELECT id, name, createdat, updatedat
            FROM companies
            WHERE isdeleted = 0
        """)
        rows = res.fetchall()
    finally:
        db.close()

    return rows

@routerCompanies.get(
    "/{id}",
    summary = "Obtener compañia por ID",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "entry": {
                            "id": 1,
                            "name": "string",
                            "createdat": "2026-11-30 12:37:23",
                            "updatedat": "2026-11-30 12:37:23"
                        } 
                    }
                }
            }
        },
        404: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "La compania 'string' no fue encontrada"
                    }
                }
            }
        },
    }
)
async def getCompanyByID(id: int):
    """
    Obtener compañia por ID
    
    - **ID**: ID de una empresa registrada
    """
    try:
        # Parametros
        db = conn()
        cursor = db.cursor()
        
        # Obtenemos la compania
        cursor.execute(
            """SELECT id, name, createdat, updatedat FROM companies
            WHERE id = ?
            AND isdeleted = 0
            """,
            (id,)
        )
        company = cursor.fetchone()
        
        # Validamos si existe
        if company is None:
            db.close()
            # Lanzamos el error 404 por que no existe
            raise HTTPException(
                status_code = 404,
                detail = f"La compania ID {id} no fue encontrada"
            )
        
    finally:
        db.close()
        
    
    return {"entry": company}


@routerCompanies.put(
    "/{id}",
    summary = "Editar una compañia por ID",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "mensaje": "La compañia 2 fue actualizada con exito",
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
        404: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "La compania 'string' no fue encontrada"
                    }
                }
            }
        },
    }
)
async def editCompany(id: int, body: CompanyInput):
    """
    Editar una compañia por ID
    
    Body:
    - **name**: Nombre de la compañia *(Requerido)*
    
    Path:
    - **id**: ID de la compañia *(Requerido)*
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
            AND id != ?
            AND isdeleted = 0
            LIMIT 1
            """,
            (name, id, )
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
            """UPDATE companies SET
            name = ?
            WHERE id = ?
            """,
            (name, id, )
        )
        
        db.commit()
    finally:
        db.close()
        
    
    return {"mensaje": f"La compañia '{name}' fue actualizada con exito", "id": id}


@routerCompanies.delete(
    "/{id}",
    summary = "Eliminar compañia por ID",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "entry": {
                            "id": 1,
                            "name": "string",
                            "createdat": "2026-11-30 12:37:23",
                            "updatedat": "2026-11-30 12:37:23"
                        } 
                    }
                }
            }
        },
        404: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "La compania 'string' no fue encontrada"
                    }
                }
            }
        },
    }
)
async def deleteCompanyById(id: int):
    """
    Eliminar una compañia por ID
    
    - **ID**: ID de una empresa registrada
    """
    try:
        # Parametros
        db = conn()
        cursor = db.cursor()
            
        # Validamos si ya existe la compania
        res = cursor.execute("""
            SELECT id FROM companies
            WHERE id != ?
            LIMIT 1
            """,
            (id, )
        ).fetchall()
            
        # Si es mayor a 0, ya existe
        if len(res) > 0:
            db.close()
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"La compania '{id}' no fue encontrada"
            )
            
        # Guardamos la compania
        cursor.execute(
            """UPDATE companies SET
            isdeleted = ?
            WHERE id = ?
            """,
            (1, id, )
        )
        
        db.commit()
    finally:
        db.close()
    
    return {"mensaje": f"La compañia '{id}' fue eliminada con exito", "id": id}