from .database import conn
from fastapi import APIRouter, HTTPException
from .modelos import CompanyInput, CategoryInput, VideogameInput
import logging
import json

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
        logger.info(f"La compañia '{name}' fue creada con exito")
        return {"mensaje": f"La compañia '{name}' fue creada con exito", "id": createdid}
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        db.rollback()
        logger.error(f"Error inesperado al crear una compañia: {e}")
        raise HTTPException(status_code=500, detail="Error al crear una compañia")
    finally:
        db.close()
        
    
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
        return rows
    except Exception as e:
        # Guardamos el error
        logger.error(f"Error inesperado al listar compañias: {e}")
        raise HTTPException(status_code=500, detail="Error al listar compañias")
    finally:
        db.close()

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
            logger.error(f"[404] La compañia ID {id} no fue encontrada")
            # Lanzamos el error 404 por que no existe
            raise HTTPException(
                status_code = 404,
                detail = f"La compañia ID {id} no fue encontrada"
            )
            
        logger.info(f"Se consulto el detalle de la compañia {company["name"]}")
        return {"entry": company}
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        logger.error(f"Error inesperado al listar compañias: {e}")
        raise HTTPException(status_code=500, detail="Error al listar compañias")
    finally:
        db.close()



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
        
        # Validamos primero si existe por ID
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
            logger.error(f"[404] La compañia ID {id} no fue encontrada")
            # Lanzamos el error 404 por que no existe
            raise HTTPException(
                status_code = 404,
                detail = f"La compañia ID {id} no fue encontrada"
            )
        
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
        logger.info(f"La compañia '{name}' fue actualizada con exito")
        
        return {"mensaje": f"La compañia '{name}' fue actualizada con exito", "id": id}
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        db.rollback()
        logger.error(f"Error inesperado al editar una compañia: {e}")
        raise HTTPException(status_code=500, detail="Error al editar una compañia")
    finally:
        db.close()


@routerCompanies.delete(
    "/{id}",
    summary = "Eliminar compañia por ID",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "entry": {
                            "mensaje": "La compañia '3' fue eliminada con exito",
                            "id": 3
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
            WHERE id = ?
            AND isdeleted = 0
            LIMIT 1
            """,
            (id, )
        ).fetchall()
            
        # Si es mayor a 0, ya existe
        if len(res)  == 0:
            logger.error(f"[404] La compañia '{id}' no fue encontrada")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 404,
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
        logger.info(f"La compañia '{id}' fue eliminada con exito")
        return {"mensaje": f"La compañia '{id}' fue eliminada con exito", "id": id}
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        db.rollback()
        logger.error(f"Error inesperado al eliminar una compañia: {e}")
        raise HTTPException(status_code=500, detail="Error al eliminar una compañia")
    finally:
        db.close()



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
        
        # Validamos si ya existe la categoria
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
            logger.error(f"[409] La categoria '{name}' ya se encuentra registrada")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"La categoria '{name}' ya se encuentra registrada"
            )
        
        # Guardamos la categoria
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
        logger.info(f"La categoria '{name}' fue creada con exito")
        return {"mensaje": f"La categoria '{name}' fue creada con exito", "id": createdid}
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        db.rollback()
        logger.error(f"Error inesperado al crear una categoria: {e}")
        raise HTTPException(status_code=500, detail="Error al crear una categoria")
    finally:
        db.close()
        
    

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
        # Consultamos las categorias
        res = cursor.execute("""
            SELECT id, name, createdat, updatedat
            FROM categories
            WHERE isdeleted = 0
        """)
        rows = res.fetchall()
        logger.info(f"Se consulto el listado de categorias")
        return rows
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        logger.error(f"Error inesperado al listar las categorias: {e}")
        raise HTTPException(status_code=500, detail="Error al las categorias")
    finally:
        db.close()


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
        
        # Obtenemos la categoria por su id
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
            logger.error(f"[404] La categoria ID {id} no fue encontrada")
            # Lanzamos el error 404 por que no existe
            raise HTTPException(
                status_code = 404,
                detail = f"La categoria ID {id} no fue encontrada"
            )
            
        logger.info(f"Se consulto el detalle de la categoria {category["name"]}")
        return {"entry": category}
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        logger.error(f"Error inesperado al obtener una categoria: {e}")
        raise HTTPException(status_code=500, detail="Error al obtener una categoria")
    finally:
        db.close()
        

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
async def editCategory(id: int, body: CategoryInput):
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
        
        # Buscamos la categoria a ver si de verdad existe
        cursor.execute(
            """SELECT id
            FROM categories
            WHERE id = ?
            AND isdeleted = 0
            LIMIT 1
            """,
            (id,)
        )
        category = cursor.fetchone()
        
        # Validamos si existe
        if category is None:
            logger.error(f"[404] La categoria ID {id} no fue encontrada")
            # Lanzamos el error 404 por que no existe
            raise HTTPException(
                status_code = 404,
                detail = f"La categoria ID {id} no fue encontrada"
            )
        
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
            logger.error(f"[409] La categoria '{name}' ya se encuentra registrada")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"La categoria '{name}' ya se encuentra registrada"
            )
        
        # Editamos la categoria
        cursor.execute(
            """UPDATE categories SET
            name = ?,
            updatedat = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (name, id, )
        )
        
        db.commit()
        logger.info(f"La categoria '{name}' fue actualizada con exito")
        return {"mensaje": f"La categoria '{name}' fue actualizada con exito", "id": id}
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        db.rollback()
        logger.error(f"Error inesperado al obtener una categoria: {e}")
        raise HTTPException(status_code=500, detail="Error al obtener una categoria")
    finally:
        db.close()


@routerCategories.delete(
    "/{id}",
    summary = "Eliminar categoria por ID",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "mensaje": f"La categoria '6' fue eliminada con exito",
                        "id": 6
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
            
        # Validamos si ya existe la categoria
        res = cursor.execute("""
            SELECT id FROM categories
            WHERE id = ?
            AND isdeleted = 0
            LIMIT 1
            """,
            (id, )
        ).fetchall()
            
        # Si es mayor a 0, ya existe
        if len(res) == 0:
            logger.error(f"[404] La categoria '{id}' no fue encontrada")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 404,
                detail = f"La categoria '{id}' no fue encontrada"
            )
            
        # Guardamos el borrado logico de la categoria
        cursor.execute(
            """UPDATE categories SET
            isdeleted = ?,
            updatedat = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (1, id, )
        )
        
        db.commit()
        logger.info(f"La categoria '{id}' fue eliminada con exito")
        return {"mensaje": f"La categoria '{id}' fue eliminada con exito", "id": id}
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        db.rollback()
        logger.error(f"Error inesperado al obtener una categoria: {e}")
        raise HTTPException(status_code=500, detail="Error al obtener una categoria")
    finally:
        db.close()



######################### VIDEOJUEGOS ##############################  
routerVideogames = APIRouter(
    prefix="/videogames",
    tags=["Videogames"]
)

@routerVideogames.post(
    "/",
    summary = "Crear un videojuego",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "mensaje": "El videojuego 2 fue creada con exito",
                        "id": 2
                    }    
                }
            }
        },
        409: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "El videojuego 'string' ya se encuentra registrado"
                    }
                }
            }
        },
    }
)
async def createVideogame(body: VideogameInput):
    """
    Crear una videojuego con todos sus datos
    
    - **title**: Nombre del videojuego *(Requerido)*
    - **companyid**: ID de una compania
    - **publishyear**: Año de publicacion
    - **categories**: Arreglo de IDs de categorias
    - **dsc**: Descripcion del videojuego
    - **price**: Precio con decimales
    """
    
    try:
        # Parametros
        title = body.title
        companyid = body.companyid
        publishyear = body.publishyear
        categories = body.categories
        dsc = body.dsc
        price = body.price
        db = conn()
        cursor = db.cursor()
        
        # Validamos si ya existe el titulo del videojuego
        res = cursor.execute("""
            SELECT id FROM videogames
            WHERE title = ?
            AND isdeleted = 0
            LIMIT 1
            """,
            (title,)
        ).fetchall()
        
        # Si es mayor a 0, ya existe
        if len(res) > 0:
            logger.error(f"[409] El videojuego '{title}' ya se encuentra registrada")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"El videojuego '{title}' ya se encuentra registrada"
            )
        
        # Validamos que existe la empresa
        res = cursor.execute("""
            SELECT id FROM companies
            WHERE id = ?
            AND isdeleted = 0
            LIMIT 1
            """,
            (companyid,)
        ).fetchall()
                
        # Si es menor no existe
        if len(res) <= 0:
            logger.error(f"[404] La empresa enviada no existe")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 404,
                detail = f"La empresa enviada no existe"
            )
        
        # Recorremos las categorias para ver si existen todas
        for category in categories:
            
            res = cursor.execute("""
                SELECT id FROM categories
                WHERE id = ?
                AND isdeleted = 0
                LIMIT 1
                """,
                (category,)
            ).fetchall()
                        
            # Si es mayor a 0, ya existe
            if len(res) <= 0:
                logger.error(f"[404] La categoria ({category}) enviada no existe")
                # Lanzamos el error 409 por que ya existe
                raise HTTPException(
                    status_code = 404,
                    detail = f"La categoria ({category}) enviada no existe"
                )
        
        # Guardamos el videojuego
        cursor.execute(
            """INSERT INTO videogames (
                title,
                companyid,
                publishyear,
                dsc,
                price,
                createdat,
                updatedat
            ) VALUES (
                ?,
                ?,
                ?,
                ?,
                ?,
                CURRENT_TIMESTAMP,
                CURRENT_TIMESTAMP
            ) RETURNING id
            """,
            (title, companyid, publishyear, dsc, price)
        )
        createdid = cursor.fetchone()[0]
        
        
        categoriesArr = []
        # Insertamos las categorias
        for category in categories:
            categoriesArr.append((createdid, category))
            
        cursor.executemany(
            """
            INSERT INTO videogamescategories (
                videogameid,
                categoryid
            ) VALUES (?, ?)
            """,
            categoriesArr
        )
            
        db.commit()
        logger.info(f"El videojuego '{title}' fue creada con exito")
        
        return {"mensaje": f"El videojuego '{title}' fue creada con exito", "id": createdid}
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        db.rollback()
        logger.error(f"Error inesperado al crear un videojuego: {e}")
        raise HTTPException(status_code=500, detail="Error al crear un videojuego")
    finally:
        db.close()
        
    
    
@routerVideogames.get(
    "/",
    summary = "Listar videojuegos",
)
def listVideogames():
    """
    Listar los videojuegos registrados
        
    """
        
    try:
        db = conn()
        cursor = db.cursor()
        # Consultamos los videojuegos
        res = cursor.execute("""
            SELECT videogames.id,
            videogames.title,
            videogames.publishyear,
            videogames.dsc,
            videogames.price,
            videogames.companyid,
            companies.name AS companyname,
            json_group_array(
                json_object(
                    'id', categories.id,
                    'name', categories.name
                )
            ) AS categories,
            
            videogames.createdat,
            videogames.updatedat
            FROM videogames
            RIGHT JOIN companies ON companies.id = videogames.companyid
            LEFT JOIN videogamescategories vc ON vc.videogameid = videogames.id
            LEFT JOIN categories on categories.id = vc.categoryid
            WHERE videogames.isdeleted = 0
            GROUP BY videogames.id
        """)
        rows = res.fetchall()
        logger.info(f"Se consulto el listado de videojuegos")
        
        result = []
        # Le damos un mejor formato al resultado
        for row in rows:
            item = dict(row)
            
            # Vamos a ver si el juego tiene categorias
            categoriesTmp = json.loads(item["categories"])
            categories = []
            for category in categoriesTmp:
                if category['id'] is not None:
                    categories.append(category)
               
            #  Armamos la respuesta 
            result.append({
                "id": item["id"],
                "title": item["title"],
                "publishyear": item["publishyear"],
                "dsc": item["dsc"],
                "price": float(item["price"]),
                "createdat": item["createdat"],
                "updatedat": item["updatedat"],
                "company": {
                    "id": item["companyid"],
                    "name": item["companyname"]
                },
                "categories": categories
            })
            
        return result
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        logger.error(f"Error al consultar los videojuegos: {e}")
        raise HTTPException(status_code=500, detail="Error al consultar los videojuegos")
    finally:
        db.close()

@routerVideogames.get(
    "/{id}",
    summary = "Obtener videojuego por ID",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "entry": {
                            "id": 1,
                            "title": "string",
                            "publishyear": 2014,
                            "dsc": "string",
                            "price": 20.97,
                            "createdat": "2026-11-30 22:24:07",
                            "updatedat": "2026-11-30 22:24:07",
                            "company": {
                            "id": 1,
                            "name": "Mojang"
                            },
                            "categories": [
                            {
                                "id": 1,
                                "name": "Educativo"
                            },
                            {
                                "id": 2,
                                "name": "3D"
                            }
                            ]
                        }
                    }
                }
            }
        },
        404: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "El videojuego 'string' no fue encontrado"
                    }
                }
            }
        },
    }
)
async def getVideogameByID(id: int):
    """
    Obtener videojuego por ID
    
    - **ID**: ID de un videojuego registrado
    """
    try:
        # Parametros
        db = conn()
        cursor = db.cursor()
        
        # Obtenemos el videojuego
        cursor.execute("""
            SELECT videogames.id,
            videogames.title,
            videogames.publishyear,
            videogames.dsc,
            videogames.price,
            videogames.companyid,
            companies.name AS companyname,
            json_group_array(
                json_object(
                    'id', categories.id,
                    'name', categories.name
                )
            ) AS categories,
            
            videogames.createdat,
            videogames.updatedat
            FROM videogames
            RIGHT JOIN companies ON companies.id = videogames.companyid
            LEFT JOIN videogamescategories vc ON vc.videogameid = videogames.id
            LEFT JOIN categories on categories.id = vc.categoryid
            WHERE videogames.isdeleted = 0
            AND videogames.id = ?
            GROUP BY videogames.id
        """,
            (id,)
        )
        videogame = cursor.fetchone()
        
        # Validamos si existe
        if videogame is None:
            logger.error(f"[404] El videojuego ID {id} no fue encontrado")
            # Lanzamos el error 404 por que no existe
            raise HTTPException(
                status_code = 404,
                detail = f"El videojuego ID {id} no fue encontrado"
            )
        
        item = dict(videogame)
        print(item)
        
        # Vamos a ver si el juego tiene categorias
        categoriesTmp = json.loads(item["categories"])
        categories = []
        for category in categoriesTmp:
            if category['id'] is not None:
                categories.append(category)
        
        result = {
            "id": item["id"],
            "title": item["title"],
            "publishyear": item["publishyear"],
            "dsc": item["dsc"],
            "price": float(item["price"]),
            "createdat": item["createdat"],
            "updatedat": item["updatedat"],
            "company": {
                "id": item["companyid"],
                "name": item["companyname"]
            },
            "categories": categories
        }
            
        logger.info(f"Se consulto el detalle de un videojuego {id}")
        

        
        return {"entry": result}
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        logger.error(f"Error al obtener un videojuego: {e}")
        raise HTTPException(status_code=500, detail="Error al obtener un videojuego")
    finally:
        db.close()


@routerVideogames.put(
    "/{id}",
    summary = "Editar un videojuego por ID",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "mensaje": "La videojuego 2 fue actualizado con exito",
                        "id": 2
                    }    
                }
            }
        },
        409: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "El videojuego 'string' ya se encuentra registrado"
                    }
                }
            }
        },
        404: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "El videojuego/categoria/compania 'string' no fue encontrado"
                    }
                }
            }
        },
    }
)
async def editVideogame(id: int, body: VideogameInput):
    """
    Editar un videojuego por ID
    
    Body:
    - **title**: Nombre del videojuego *(Requerido)*
    - **companyid**: ID de una compania
    - **publishyear**: Año de publicacion
    - **categories**: Arreglo de IDs de categorias
    - **dsc**: Descripcion del videojuego
    - **price**: Precio con decimales
    
    Path:
    - **id**: ID del videojuego *(Requerido)*
    """
    
    try:
        # Parametros
        title = body.title
        companyid = body.companyid
        publishyear = body.publishyear
        categories = body.categories
        dsc = body.dsc
        price = body.price
        db = conn()
        cursor = db.cursor()
        
        # Primero que todo validamos que el videojuego por su ID exista de verdad
        cursor.execute("""
            SELECT videogames.id,

            videogames.createdat,
            videogames.updatedat
            FROM videogames
            WHERE videogames.isdeleted = 0
            AND videogames.id = ?
            GROUP BY videogames.id
        """,
            (id,)
        )
        videogame = cursor.fetchone()
                
        # Validamos si existe
        if videogame is None:
            logger.error(f"[404] El videojuego ID {id} no fue encontrado")
            # Lanzamos el error 404 por que no existe
            raise HTTPException(
                status_code = 404,
                detail = f"El videojuego ID {id} no fue encontrado"
            )
        
        # Validamos si ya existe el videojuego de una por titulo
        res = cursor.execute("""
            SELECT id FROM videogames
            WHERE title = ?
            AND id != ?
            AND isdeleted = 0
            LIMIT 1
            """,
            (title, id, )
        ).fetchall()
        
        # Si es mayor a 0, ya existe
        if len(res) > 0:
            logger.error(f"[409] El videojuego '{title}' ya se encuentra registrado")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 409,
                detail = f"El videojuego '{title}' ya se encuentra registrado"
            )
        
        # Validamos que existe la empresa
        res = cursor.execute("""
            SELECT id FROM companies
            WHERE id = ?
            AND isdeleted = 0
            LIMIT 1
            """,
            (companyid,)
        ).fetchall()
                
        # Si es menor no existe
        if len(res) <= 0:
            logger.error(f"[404] La empresa enviada no existe")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 404,
                detail = f"La empresa enviada no existe"
            )
                
        # Recorremos las categorias para ver si existen todas
        for category in categories:
            
            res = cursor.execute("""
                SELECT id FROM categories
                WHERE id = ?
                AND isdeleted = 0
                LIMIT 1
                """,
                (category,)
            ).fetchall()
                        
            # Si es mayor a 0, ya existe
            if len(res) <= 0:
                logger.error(f"[404] La categoria ({category}) enviada no existe")
                # Lanzamos el error 409 por que ya existe
                raise HTTPException(
                    status_code = 404,
                    detail = f"La categoria ({category}) enviada no existe"
                )
        
        # Guardamos el videojuego
        cursor.execute(
            """
            UPDATE videogames SET
            title = ?,
            companyid = ?,
            publishyear = ?,
            dsc = ?,
            price = ?,
            updatedat = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (title, companyid, publishyear, dsc, price, id)
        )
        
        categoriesArr = []
        
        # Borramos las categorias previas para colocar las nuevas sin mucha logica
        cursor.execute(
            """
            DELETE FROM videogamescategories
            WHERE videogameid = ?
            """,
            (id,)
        )
    
        # Insertamos las categorias denuevoooooooooooooooo despues de limpiar
        for category in categories:
            categoriesArr.append((id, category))
            
        cursor.executemany(
            """
            INSERT INTO videogamescategories (
                videogameid,
                categoryid
            ) VALUES (?, ?)
            """,
            categoriesArr
        )
    
        db.commit()
        
        # Todo fino
        logger.info(f"El videojuego '{title}' fue actualizadao con exito")
        return {"mensaje": f"El videojuego '{title}' fue actualizadao con exito", "id": id}
    except HTTPException as e:
        raise e
    except Exception as e:
        # Guardamos el error
        db.rollback()
        logger.error(f"Error al actualizar un videojuego: {e}")
        raise HTTPException(status_code=500, detail="Error al actualizar un videojuego")
    finally:
        db.close()


@routerVideogames.delete(
    "/{id}",
    summary = "Eliminar videojuego por ID",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {
                        "mensaje": f"El videojuego '1' fue eliminado con exito",
                        "id": 1
                    }
                }
            }
        },
        404: {
            "content": {
                "application/json": {
                    "example":  {
                        "detail": "El videojuego 'string' no fue encontrado"
                    }
                }
            }
        },
    }
)
async def deleteVideogameByID(id: int):
    """
    Eliminar un videojuego por ID
    
    - **ID**: ID de un videojuego registrado
    """
    try:
        # Parametros
        db = conn()
        cursor = db.cursor()
            
        # Validamos si ya existe el videojuego
        res = cursor.execute("""
            SELECT id FROM videogames
            WHERE id = ?
            AND isdeleted = 0
            LIMIT 1
            """,
            (id, )
        ).fetchall()
            
        # Si es mayor a 0, ya existe
        if len(res) == 0:
            logger.error(f"[404] El videojuego '{id}' no fue encontrado")
            # Lanzamos el error 409 por que ya existe
            raise HTTPException(
                status_code = 404,
                detail = f"El videojuego '{id}' no fue encontrado"
            )
            
        # Guardamos la compania
        cursor.execute(
            """UPDATE videogames SET
            isdeleted = ?,
            updatedat = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (1, id, )
        )
        
        db.commit()
        logger.info(f"El videojuego '{id}' fue eliminado con exito")
        
        return {"mensaje": f"El videojuego '{id}' fue eliminado con exito", "id": id}
    except HTTPException as e:
       raise e
    except Exception as e:
        # Guardamos el error
        db.rollback()
        logger.error(f"Error al eliminar un videojuego: {e}")
        raise HTTPException(status_code=500, detail="Error al eliminar un videojuego")
    finally:
        db.close()
    
    

