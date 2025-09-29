from coneccion import get_connection
import sqlite3
import pandas as pd
import os
import math


script_dir = os.path.dirname(os.path.abspath(__file__))
excel_path = os.path.join(script_dir, 'products.xlsx')

df = pd.read_excel(excel_path)

df = df[df["DISPONIBLE"].astype(str).str.lower().isin(["sí", "si", "s", "true"])].copy()

df["TALLA"] = df["TALLA"].astype(str).str.upper()
df["name"] = (df["TIPO_PRENDA"].astype(str).str.strip() + " " +
              df["COLOR"].astype(str).str.strip() + " " +
              df["TALLA"].astype(str).str.strip()).str.title()

df["description"] = df["DESCRIPCIÓN"].astype(str)
df["category"] = df["CATEGORÍA"].astype(str)
df["stock"] = pd.to_numeric(df["CANTIDAD_DISPONIBLE"], errors="coerce").fillna(0).astype(int)

df['price'] = df['PRECIO_50_U'] / 50  + 7 

df["price_50"] = df.apply(lambda r: float(r["PRECIO_50_U"]) if r["stock"] >= 50 and not pd.isna(r["PRECIO_50_U"]) else None, axis=1)
df["price_100"] = df.apply(lambda r: float(r["PRECIO_100_U"]) if r["stock"] >= 100 and not pd.isna(r["PRECIO_100_U"]) else None, axis=1)
df["price_200"] = df.apply(lambda r: float(r["PRECIO_200_U"]) if r["stock"] >= 200 and not pd.isna(r["PRECIO_200_U"]) else None, axis=1)


df_final = df[[
    "ID", "name", "description", "category",
    "price", "price_50", "price_100", "price_200", "stock"
]].copy()
df_final.rename(columns={"ID": "id"}, inplace=True)

# 7. Crear/Conectar base SQLite y crear tabla
conn = get_connection()
cur = conn.cursor()

cur.execute("""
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
conn.commit()

# 8. Insertar registros (reemplaza si id ya existe)
insert_sql = """
INSERT OR REPLACE INTO products (id,name,description,category,price,price_50,price_100,price_200,stock)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

records = []
for r in df_final.to_dict(orient="records"):
    records.append((
        str(r.get("id")),
        r.get("name"),
        r.get("description"),
        r.get("category"),
        None if pd.isna(r.get("price")) else float(r.get("price")),
        None if pd.isna(r.get("price_50")) else float(r.get("price_50")),
        None if pd.isna(r.get("price_100")) else float(r.get("price_100")),
        None if pd.isna(r.get("price_200")) else float(r.get("price_200")),
        int(r.get("stock") or 0)
    ))

cur.executemany(insert_sql, records)
conn.commit()
conn.close()

print("✅ Carga completada. Registros insertados:", len(records))


