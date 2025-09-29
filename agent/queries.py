import requests

BASE_URL = "http://api:8000"

def buscar_productos(query):
    # Normalizar la consulta para manejar plurales y singular
    query_normalized = query.lower().strip()
    
    # Mapeo de plurales a singular
    plural_to_singular = {
        'pantalones': 'pantalon',
        'camisetas': 'camiseta', 
        'chaquetas': 'chaqueta',
        'faldas': 'falda',
        'sudaderas': 'sudadera',
        'camisas': 'camisa',
        'remeras': 'remera',
        'shorts': 'short',
        'vestidos': 'vestido',
        'abrigos': 'abrigo',
        'buzos': 'buzo',
        'botas': 'bota',
        'zapatos': 'zapato',
        'sandalias': 'sandalia'
    }
    
    # Si la consulta está en plural, convertir a singular
    if query_normalized in plural_to_singular:
        query_normalized = plural_to_singular[query_normalized]
    
    # Intentar búsqueda con la consulta normalizada
    r = requests.get(f"{BASE_URL}/products", params={"q": query_normalized})
    data = r.json()
    resultados = data.get("data", [])
    
    # Si no hay resultados con la consulta normalizada, intentar con la original
    if not resultados and query_normalized != query.lower():
        r = requests.get(f"{BASE_URL}/products", params={"q": query})
        data = r.json()
        resultados = data.get("data", [])
    
    return resultados

def detalle_producto(product_id):
    r = requests.get(f"{BASE_URL}/products/{product_id}")
    if r.status_code == 200:
        return r.json()
    return None

def crear_carrito(items):
    r = requests.post(f"{BASE_URL}/carts", json={"items": items})
    if r.status_code == 201:
        data = r.json()
        return data.get("data") 
    elif r.status_code == 400:
        # Manejar errores de validación (como stock insuficiente)
        error_data = r.json()
        error_message = error_data.get("detail", "Error al crear el carrito")
        raise ValueError(error_message)
    return None

def actualizar_carrito(cart_id: int, items: list):
    response = requests.patch(f"{BASE_URL}/carts/{cart_id}", json={"items": items})
    if response.status_code == 200:
        response_data = response.json()
        # Si el carrito fue eliminado porque quedó vacío
        if response_data.get("data") is None and "eliminado" in response_data.get("message", "").lower():
            return {"deleted": True, "cart_id": cart_id, "message": response_data.get("message")}
        return response_data["data"] 
    elif response.status_code == 400:
        error_data = response.json()
        error_message = error_data.get("detail", "Error al actualizar el carrito")
        raise ValueError(error_message)
    return None

def obtener_carrito(cart_id: int):
    # Como la API no tiene endpoint para obtener carrito, vamos a simular
    # En una implementación real, necesitarías agregar este endpoint a la API
    response = requests.get(f"{BASE_URL}/carts/{cart_id}")
    if response.status_code == 200:
        return response.json()
    return None