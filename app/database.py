# Inicializar base de datos y tablas
import sqlite3
from fastapi import FastAPI

app = FastAPI(title="Mi Biblioteca API")

def conn():
    conexion = sqlite3.connect("catalogo.db")
    conexion.row_factory = sqlite3.Row 
    return conexion

def init():
    db = conn()
    db.execute("""
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(254) NOT NULL UNIQUE,
            isdeleted INTEGER DEFAULT 0,
            createdat TEXT NOT NULL,
            updatedat TEXT NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(254) NOT NULL UNIQUE,
            isdeleted INTEGER DEFAULT 0,
            createdat TEXT NOT NULL,
            updatedat TEXT NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS videogames (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title VARCHAR(254) NOT NULL UNIQUE,
            companyid INTEGER NOT NULL,
            publishyear INTEGER,
            dsc VARCHAR(3000),
            thumbnail TEXT,
            price TEXT NOT NULL,
            isdeleted INTEGER DEFAULT 0,
            createdat TEXT NOT NULL,
            updatedat TEXT NOT NULL,
            
            FOREIGN KEY (companyid) REFERENCES companies(id)
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS videogamescategories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            companyid INTEGER NOT NULL,
            categoryid INTEGER NOT NULL,
            isdeleted INTEGER DEFAULT 0,
            createdat TEXT NOT NULL,
            updatedat TEXT NOT NULL,
            
            FOREIGN KEY (companyid) REFERENCES videogames(id) ON DELETE CASCADE,
            FOREIGN KEY (categoryid) REFERENCES categories(id) ON DELETE CASCADE
        )
    """)
    db.commit()
    db.close()
