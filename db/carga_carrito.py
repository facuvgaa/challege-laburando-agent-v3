from coneccion import get_connection
import sqlite3
from datetime import datetime
import os


conn = get_connection()       
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS carts (
    id integer PRIMARY KEY AUTOINCREMENT,
    created_at TEXT,
    updated_at TEXT
)
""")


cursor.execute("""
CREATE TABLE IF NOT EXISTS cart_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cart_id integer,
    product_id text,
    qty integer,
    FOREIGN KEY (cart_id) REFERENCES carts(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
)
""")

conn.commit()
conn.close()

print("✅ Tablas de carritos creadas")