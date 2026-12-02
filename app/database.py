# Inicializar base de datos y tablas
import sqlite3

def conn():
    """
    Conexion con la base de datos para ser usada en los endpoints
    """
    conexion = sqlite3.connect("catalogo.db")
    conexion.row_factory = sqlite3.Row 
    return conexion

def init():
    """
    Funcion para inicializar la base de datos y sus tablas
    """
    db = conn()
    db.execute("""
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(254) NOT NULL,
            isdeleted INTEGER DEFAULT 0,
            createdat TEXT NOT NULL,
            updatedat TEXT NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(254) NOT NULL,
            isdeleted INTEGER DEFAULT 0,
            createdat TEXT NOT NULL,
            updatedat TEXT NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS videogames (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title VARCHAR(254) NOT NULL,
            companyid INTEGER NOT NULL,
            publishyear INTEGER,
            dsc VARCHAR(3000),
            thumbnail TEXT,
            price DECIMAL NOT NULL,
            isdeleted INTEGER DEFAULT 0,
            createdat TEXT NOT NULL,
            updatedat TEXT NOT NULL,
            
            FOREIGN KEY (companyid) REFERENCES companies(id)
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS videogamescategories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            videogameid INTEGER NOT NULL,
            categoryid INTEGER NOT NULL,
            
            FOREIGN KEY (videogameid) REFERENCES videogames(id) ON DELETE CASCADE,
            FOREIGN KEY (categoryid) REFERENCES categories(id) ON DELETE CASCADE
        )
    """)
    db.commit()
    db.close()
