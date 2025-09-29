#!/usr/bin/env python3
"""
Script para crear una base de datos de prueba para CI/CD
No requiere el archivo Excel, crea datos de prueba directamente
"""

import sqlite3
import os

def create_test_database():
    """Crea una base de datos de prueba con datos de ejemplo"""
    
    # Crear directorio data si no existe
    os.makedirs("data", exist_ok=True)
    
    # Conectar a la base de datos
    conn = sqlite3.connect("data/productos.db")
    cursor = conn.cursor()
    
    # Crear tabla de productos
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id TEXT PRIMARY KEY,
        name TEXT,
        description TEXT,
        category TEXT,
        price REAL,
        price_50 REAL,
        price_100 REAL,
        price_200 REAL,
        stock INTEGER
    )
    """)
    
    # Crear tabla de carritos
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS carts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT,
        updated_at TEXT
    )
    """)
    
    # Crear tabla de items del carrito
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cart_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cart_id INTEGER,
        product_id TEXT,
        qty INTEGER,
        FOREIGN KEY (cart_id) REFERENCES carts(id)
    )
    """)
    
    # Insertar datos de prueba
    test_products = [
        ("1", "Camiseta Azul M", "Camiseta de algodón azul talla M", "Casual", 25.0, 20.0, 18.0, 15.0, 50),
        ("2", "Pantalón Negro L", "Pantalón negro talla L", "Casual", 45.0, 40.0, 35.0, 30.0, 30),
        ("3", "Chaqueta Verde S", "Chaqueta verde talla S", "Formal", 80.0, 75.0, 70.0, 65.0, 20),
        ("4", "Vestido Rojo M", "Vestido rojo talla M", "Formal", 60.0, 55.0, 50.0, 45.0, 15),
        ("5", "Zapatos Negros 42", "Zapatos negros talla 42", "Formal", 120.0, 110.0, 100.0, 90.0, 25),
    ]
    
    insert_sql = """
    INSERT OR REPLACE INTO products (id, name, description, category, price, price_50, price_100, price_200, stock)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    
    cursor.executemany(insert_sql, test_products)
    
    # Crear un carrito de prueba
    cursor.execute("""
    INSERT OR REPLACE INTO carts (id, created_at, updated_at)
    VALUES (1, '2024-01-01 10:00:00', '2024-01-01 10:00:00')
    """)
    
    # Agregar items al carrito de prueba
    test_cart_items = [
        (1, "1", 2),  # 2 camisetas azules
        (1, "2", 1),  # 1 pantalón negro
    ]
    
    cursor.executemany("""
    INSERT OR REPLACE INTO cart_items (cart_id, product_id, qty)
    VALUES (?, ?, ?)
    """, test_cart_items)
    
    conn.commit()
    conn.close()
    
    print("✅ Base de datos de prueba creada exitosamente")
    print(f"   - {len(test_products)} productos insertados")
    print(f"   - 1 carrito de prueba con {len(test_cart_items)} items")
    print("   - Ubicación: data/productos.db")

if __name__ == "__main__":
    create_test_database()
