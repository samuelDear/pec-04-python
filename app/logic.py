from .database import conn
from fastapi import APIRouter, HTTPException
from .modelos import CompanyInput, CategoryInput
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
            logger.error(f"[409] La compañia '{name}' ya se encuentra registrada")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"La compañia '{name}' ya se encuentra registrada"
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
        logger.info(f"Se creo una compañia ({name})")
    except Exception as e:
        # Guardamos el error
        logger.error(e)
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
        logger.info(f"Se consulto el listado de compañias")
    except Exception as e:
        # Guardamos el error
        logger.error(e)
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
            logger.error(f"[404] La compañia ID {id} no fue encontrada")
            # Lanzamos el error 404 por que no existe
            raise HTTPException(
                status_code = 404,
                detail = f"La compañia ID {id} no fue encontrada"
            )
            
        logger.info(f"Se consulto el detalle de la compañia {company["name"]}")
    except Exception as e:
        # Guardamos el error
        logger.error(e)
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
                        "detail": "La compañia 'string' ya se encuentra registrada"
                    }
                }
            }
        },
        404: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "La compañia 'string' no fue encontrada"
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
            logger.error(f"[409] La compañia '{name}' ya se encuentra registrada")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"La compañia '{name}' ya se encuentra registrada"
            )
        
        # Guardamos la compania
        cursor.execute(
            """UPDATE companies SET
            name = ?,
            updatedat = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (name, id, )
        )
        
        db.commit()
        logger.info(f"Se actualizo la compañia {name}")
    except Exception as e:
        # Guardamos el error
        logger.error(e)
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
            logger.error(f"[409] La compañia '{id}' no fue encontrada")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"La compañia '{id}' no fue encontrada"
            )
            
        # Guardamos la compania
        cursor.execute(
            """UPDATE companies SET
            isdeleted = ?,
            updatedat = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (1, id, )
        )
        
        db.commit()
        logger.info("Se elimino la compañia {id}")
    except Exception as e:
        # Guardamos el error
        logger.error(e)
    finally:
        db.close()
    
    return {"mensaje": f"La compañia '{id}' fue eliminada con exito", "id": id}



######################### CATEGORIAS ##############################  
routerCategories = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)

@routerCategories.post(
    "/",
    summary = "Crear una categoria",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "mensaje": "La categoria 2 fue creada con exito",
                        "id": 2
                    }    
                }
            }
        },
        409: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "La categoria 'string' ya se encuentra registrada"
                    }
                }
            }
        },
    }
)
async def createCategory(body: CategoryInput):
    """
    Crear una categoria con su nombre
    
    - **name**: Nombre de la categoria *(Requerido)*
    """
    
    try:
        # Parametros
        name = body.name
        db = conn()
        cursor = db.cursor()
        
        # Validamos si ya existe la compania
        res = cursor.execute("""
            SELECT id FROM categories
            WHERE name = ?
            AND isdeleted = 0
            LIMIT 1
            """,
            (name,)
        ).fetchall()
        
        # Si es mayor a 0, ya existe
        if len(res) > 0:
            db.close()
            logger.error(f"[409] La categoria '{name}' ya se encuentra registrada")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"La categoria '{name}' ya se encuentra registrada"
            )
        
        # Guardamos la compania
        cursor.execute(
            """INSERT INTO categories (
                name, createdat, updatedat
            ) VALUES (
                ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
            ) RETURNING id
            """,
            (name,)
        )
        createdid = cursor.fetchone()[0]
        db.commit()
        logger.info(f"Se creo una categoria ({name})")
    except Exception as e:
        # Guardamos el error
        logger.error(e)
    finally:
        db.close()
        
    
    return {"mensaje": f"La categoria '{name}' fue creada con exito", "id": createdid}

@routerCategories.get(
    "/",
    summary = "Listar categorias",
)
def listCategories():
    """
    Listar las categorias registradas
    """
    
    try:
        db = conn()
        cursor = db.cursor()
        # Consultamos las compnias
        res = cursor.execute("""
            SELECT id, name, createdat, updatedat
            FROM categories
            WHERE isdeleted = 0
        """)
        rows = res.fetchall()
        logger.info(f"Se consulto el listado de categorias")
    except Exception as e:
        # Guardamos el error
        logger.error(e)
    finally:
        db.close()

    return rows

@routerCategories.get(
    "/{id}",
    summary = "Obtener categoria por ID",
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
                        "detail": "La categoria 'string' no fue encontrada"
                    }
                }
            }
        },
    }
)
async def getCategoryByID(id: int):
    """
    Obtener categoria por ID
    
    - **ID**: ID de una categoria registrada
    """
    try:
        # Parametros
        db = conn()
        cursor = db.cursor()
        
        # Obtenemos la compania
        cursor.execute(
            """SELECT id, name, createdat, updatedat 
            FROM categories
            WHERE id = ?
            AND isdeleted = 0
            """,
            (id,)
        )
        category = cursor.fetchone()
        
        # Validamos si existe
        if category is None:
            db.close()
            logger.error(f"[404] La categoria ID {id} no fue encontrada")
            # Lanzamos el error 404 por que no existe
            raise HTTPException(
                status_code = 404,
                detail = f"La categoria ID {id} no fue encontrada"
            )
            
        logger.info(f"Se consulto el detalle de la categoria {category["name"]}")
    except Exception as e:
        # Guardamos el error
        logger.error(e)
    finally:
        db.close()
        
    
    return {"entry": category}


@routerCategories.put(
    "/{id}",
    summary = "Editar una categoria por ID",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "mensaje": "La categoria 2 fue actualizada con exito",
                        "id": 2
                    }    
                }
            }
        },
        409: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "La categoria 'string' ya se encuentra registrada"
                    }
                }
            }
        },
        404: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "La categoria 'string' no fue encontrada"
                    }
                }
            }
        },
    }
)
async def editCategory(id: int, body: CompanyInput):
    """
    Editar una categoria por ID
    
    Body:
    - **name**: Nombre de la categoria *(Requerido)*
    
    Path:
    - **id**: ID de la categoria *(Requerido)*
    """
    
    try:
        # Parametros
        name = body.name
        db = conn()
        cursor = db.cursor()
        
        # Validamos si ya existe la categoria
        res = cursor.execute("""
            SELECT id FROM categories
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
            logger.error(f"[409] La categoria '{name}' ya se encuentra registrada")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"La categoria '{name}' ya se encuentra registrada"
            )
        
        # Guardamos la categoria
        cursor.execute(
            """UPDATE categories SET
            name = ?
            WHERE id = ?
            """,
            (name, id, )
        )
        
        db.commit()
        logger.info(f"Se actualizo la categoria {name}")
    except Exception as e:
        # Guardamos el error
        logger.error(e)
    finally:
        db.close()
    
    return {"mensaje": f"La categoria '{name}' fue actualizada con exito", "id": id}


@routerCategories.delete(
    "/{id}",
    summary = "Eliminar categoria por ID",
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
                        "detail": "La categoria 'string' no fue encontrada"
                    }
                }
            }
        },
    }
)
async def deleteCategoryByID(id: int):
    """
    Eliminar una categoria por ID
    
    - **ID**: ID de una categoria registrada
    """
    try:
        # Parametros
        db = conn()
        cursor = db.cursor()
            
        # Validamos si ya existe la compania
        res = cursor.execute("""
            SELECT id FROM categories
            WHERE id != ?
            LIMIT 1
            """,
            (id, )
        ).fetchall()
            
        # Si es mayor a 0, ya existe
        if len(res) > 0:
            db.close()
            logger.error(f"[409] La categoria '{id}' no fue encontrada")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"La categoria '{id}' no fue encontrada"
            )
            
        # Guardamos la compania
        cursor.execute(
            """UPDATE categories SET
            isdeleted = ?
            WHERE id = ?
            """,
            (1, id, )
        )
        
        db.commit()
        logger.info("Se elimino la categoria {id}")
    except Exception as e:
        # Guardamos el error
        logger.error(e)
    finally:
        db.close()
    
    return {"mensaje": f"La categoria '{id}' fue eliminada con exito", "id": id}
