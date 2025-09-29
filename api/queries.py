from db.coneccion import get_connection
from datetime import datetime
import unicodedata


def normalize_text(text):
    """
    Normaliza texto para búsqueda: minúsculas + remover tildes
    """
    text = text.lower()
    return ''.join(
        c for c in unicodedata.normalize('NFD', text)
        if unicodedata.category(c) != 'Mn'
    )

def add_accents(text):
    """
    Agrega acentos comunes a palabras para búsqueda
    """
    # Mapeo de palabras comunes sin acento a con acento
    accent_map = {
        'pantalon': 'pantalón',
        'camiseta': 'camiseta',
        'chaqueta': 'chaqueta',
        'sudadera': 'sudadera',
        'falda': 'falda',
        'camisa': 'camisa',
        'verde': 'verde',
        'azul': 'azul',
        'rojo': 'rojo',
        'negro': 'negro',
        'blanco': 'blanco',
        'gris': 'gris',
        'amarillo': 'amarillo'
    }
    return accent_map.get(text.lower(), text)

#productos

def get_product(q: str = None):
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM products WHERE stock > 0"
    params = []

    if q:
        palabras = q.split()
        filters = []
        for palabra in palabras:
            # Buscamos la palabra original, normalizada y con acentos
            palabra_normalizada = normalize_text(palabra)
            palabra_con_acentos = add_accents(palabra)
            
            # Crear filtros para cada variante (evitando duplicados)
            variants = set([palabra, palabra_normalizada, palabra_con_acentos])
            word_filters = []
            for variant in variants:
                word_filters.append("(LOWER(name) LIKE ? OR LOWER(description) LIKE ?)")
                params.extend([f"%{variant}%", f"%{variant}%"])
            
            if word_filters:
                filters.append("(" + " OR ".join(word_filters) + ")")
        query += " AND (" + " OR ".join(filters) + ")"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    # Convertir a diccionarios y agregar campos normalizados
    results = []
    for row in rows:
        data = dict(row)
        data['name_normalized'] = normalize_text(data['name'])
        data['description_normalized'] = normalize_text(data['description'])
        results.append(data)

    return results
    

def get_product_by_id(product_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE id=?", (product_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


#carritos

def create_cart(items):
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    cursor.execute("INSERT INTO carts (created_at, updated_at) VALUES (?, ?)", (now, now))
    cart_id = cursor.lastrowid

    for item in items:
        product_id = str(item['products_id'])
        qty = int(item['qty'])
        
        # Validar stock disponible antes de agregar al carrito
        cursor.execute("SELECT stock FROM products WHERE id=?", (product_id,))
        product = cursor.fetchone()
        if not product:
            conn.rollback()
            conn.close()
            raise ValueError(f"❌ El producto con ID {product_id} no existe en la base de datos.")
        
        available_stock = product[0]
        
        if qty > available_stock:
            conn.rollback()
            conn.close()
            raise ValueError(f"❌ Stock insuficiente: disponible {available_stock}, solicitado {qty}.")
        
        cursor.execute("INSERT INTO cart_items (cart_id, product_id, qty) VALUES (?, ?, ?)",
        (cart_id, product_id, qty))

    conn.commit()
    conn.close()
    return cart_id

def update_cart(cart_id: int, items):
  
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    
    cursor.execute("UPDATE carts SET updated_at=? WHERE id=?", (now, cart_id))

    for item in items:
        product_id = str(item['products_id'])  
        qty_change = int(item['qty'])

        cursor.execute("SELECT stock FROM products WHERE id=?", (product_id,))
        product = cursor.fetchone()
        if not product:
            raise ValueError(f"❌ El producto con ID {product_id} no existe en la base de datos.")
        
        available_stock = product[0]

        cursor.execute(
            "SELECT id, qty FROM cart_items WHERE cart_id=? AND product_id=?",
            (cart_id, product_id)
        )
        row = cursor.fetchone()

        if row:
            new_qty = row[1] + qty_change

            if new_qty > available_stock:
                raise ValueError(
                    f"Stock insuficiente: disponible {available_stock}, solicitado {new_qty}."
                )

            if new_qty > 0:
                cursor.execute(
                    "UPDATE cart_items SET qty=? WHERE id=?",
                    (new_qty, row[0])
                )
            else:
                cursor.execute("DELETE FROM cart_items WHERE id=?", (row[0],))
        else:
            if qty_change > 0:
                if qty_change > available_stock:
                    raise ValueError(
                        f"Stock insuficiente: disponible {available_stock}, solicitado {qty_change}."
                    )

                cursor.execute(
                    "INSERT INTO cart_items (cart_id, product_id, qty) VALUES (?, ?, ?)",
                    (cart_id, product_id, qty_change)
                )
    # Verificar si el carrito quedó vacío después de las actualizaciones
    cursor.execute("SELECT COUNT(*) FROM cart_items WHERE cart_id=?", (cart_id,))
    total_items = cursor.fetchone()[0]
    
    if total_items == 0:
        cursor.execute("DELETE FROM carts WHERE id=?", (cart_id,))
        conn.commit()
        conn.close()
        return None  # Carrito eliminado

    conn.commit()
    conn.close()
    return cart_id


def get_cart_items(cart_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM carts WHERE id = ?", (cart_id,))
    if not cursor.fetchone():
        conn.close()
        return None  
    
    cursor.execute("""
        SELECT ci.id, ci.cart_id, ci.product_id, ci.qty, p.name, p.price
        FROM cart_items ci
        JOIN products p ON ci.product_id = p.id
        WHERE ci.cart_id = ?
    """, (cart_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def delete_cart(cart_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    # Borramos primero los ítems
    cursor.execute("DELETE FROM cart_items WHERE cart_id=?", (cart_id,))
    # Luego el carrito
    cursor.execute("DELETE FROM carts WHERE id=?", (cart_id,))

    conn.commit()
    conn.close()
