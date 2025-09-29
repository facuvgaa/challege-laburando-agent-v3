from .interpreter import interpret_message
from .queries import buscar_productos, detalle_producto, crear_carrito, actualizar_carrito, obtener_carrito
from .responder import generar_respuesta

# Variables globales para mantener el estado del carrito
ultimo_carrito_id = None
contenido_carrito = {}  # {cart_id: [{"product_id": "1", "qty": 2, "name": "Producto", "price": 10.0}]}

def handle_user_message(message: str) -> str:
    """
    Procesa un mensaje del usuario:
    1. Interpreta la intención con Gemini.
    2. Ejecuta la acción correspondiente en la base de datos/API.
    3. Genera un texto amigable de respuesta.
    """
    global ultimo_carrito_id, contenido_carrito

    intent_data = interpret_message(message)
    intent = intent_data.get("intent", "desconocido")
    params = intent_data.get("params", {})

    # Acción según la intención
    if intent == "buscar_productos":
        query = params.get("query", "")
        data = buscar_productos(query)  # Lista real de productos

        if not data:
            # Buscar sugerencias si no hay coincidencia exacta
            palabras = query.lower().split()
            sugerencias = []
            for palabra in palabras:
                if len(palabra) > 2:
                    resultados = buscar_productos(palabra)
                    if resultados:
                        sugerencias.extend(resultados)

            # Eliminar duplicados y limitar
            ids_vistos = set()
            productos_unicos = []
            for p in sugerencias:
                if p['id'] not in ids_vistos:
                    productos_unicos.append(p)
                    ids_vistos.add(p['id'])
            productos_unicos = productos_unicos[:8]

            if productos_unicos:
                data = productos_unicos
            else:
                data = []

        return generar_respuesta(intent, {"products": data, "query": query})

    elif intent == "detalle_producto":
        product_id = params.get("product_id", "").strip()
        data = detalle_producto(product_id)
        return generar_respuesta(intent, {"product": data, "product_id": product_id})

    elif intent == "crear_carrito":
        items = params.get("items", [])
        if not items:
            return generar_respuesta(intent, {"raw": "No proporcionaste items para agregar al carrito."})

        # Convertir nombres de producto a IDs si es necesario
        items_procesados = []
        for item in items:
            if "product_id" in item:
                items_procesados.append({"products_id": item["product_id"], "qty": item.get("qty", 1)})
            elif "product_name" in item:
                productos = buscar_productos(item["product_name"])
                if productos:
                    productos_id = productos[0]["id"]
                    items_procesados.append({"products_id": productos_id, "qty": item.get("qty", 1)})

        if not items_procesados:
            return generar_respuesta(intent, {"raw": "No encontré productos para agregar al carrito."})

        try:
            cart_id = crear_carrito(items_procesados)
            if cart_id:
                ultimo_carrito_id = cart_id
                contenido_carrito[cart_id] = []
                for item in items_procesados:
                    producto = detalle_producto(item["products_id"])
                    if producto:
                        contenido_carrito[cart_id].append({
                            "product_id": item["products_id"],
                            "qty": item["qty"],
                            "name": producto["name"],
                            "price": producto["price"]
                        })
                return generar_respuesta(intent, {"cart_id": cart_id, "items": contenido_carrito[cart_id]})
            else:
                return generar_respuesta(intent, {"raw": "Hubo un problema al crear el carrito."})
        except ValueError as e:
            return str(e)  # Retornar directamente el mensaje de error específico

    elif intent == "actualizar_carrito":
        cart_id = params.get("cart_id") or ultimo_carrito_id
        items = params.get("items", [])

        if not cart_id:
            return generar_respuesta(intent, {"raw": "No hay ningún carrito creado para actualizar."})
        if not items:
            return generar_respuesta(intent, {"raw": "No hay items para actualizar en el carrito."})

        items_procesados = []
        for item in items:
            if "product_id" in item:
                items_procesados.append({"products_id": item["product_id"], "qty": item.get("qty", 1)})
            elif "product_name" in item:
                productos = buscar_productos(item["product_name"])
                if productos:
                    items_procesados.append({"products_id": productos[0]["id"], "qty": item.get("qty", 1)})

        try:
            resultado = actualizar_carrito(cart_id, items_procesados)
            
            # Verificar si el carrito fue eliminado automáticamente
            if isinstance(resultado, dict) and resultado.get("deleted"):
                # Limpiar el estado del carrito eliminado
                if cart_id in contenido_carrito:
                    del contenido_carrito[cart_id]
                if ultimo_carrito_id == cart_id:
                    ultimo_carrito_id = None
                return generar_respuesta(intent, {"raw": resultado.get("message", "El carrito fue eliminado porque quedó vacío.")})
            
            elif resultado:
                # Actualizar contenido_carrito en memoria - sincronizar con BD
                items_bd = obtener_carrito(cart_id)
                if items_bd and items_bd.get("status") == "success":
                    contenido_carrito[cart_id] = items_bd["data"]
                else:
                    # Fallback: actualizar manualmente
                    if cart_id not in contenido_carrito:
                        contenido_carrito[cart_id] = []
                    for item in items_procesados:
                        producto = detalle_producto(item["products_id"])
                        if producto:
                            # Buscar el item existente y actualizar cantidad
                            encontrado = False
                            for i, carrito_item in enumerate(contenido_carrito[cart_id]):
                                if carrito_item["product_id"] == item["products_id"]:
                                    nueva_cantidad = carrito_item["qty"] + item["qty"]
                                    if nueva_cantidad > 0:
                                        contenido_carrito[cart_id][i]["qty"] = nueva_cantidad
                                    else:
                                        contenido_carrito[cart_id].pop(i)
                                    encontrado = True
                                    break
                            if not encontrado and item["qty"] > 0:
                                contenido_carrito[cart_id].append({
                                    "product_id": item["products_id"],
                                    "qty": item["qty"],
                                    "name": producto["name"],
                                    "price": producto["price"]
                                })
                return generar_respuesta(intent, {"cart_id": cart_id, "items": contenido_carrito[cart_id]})
            else:
                return generar_respuesta(intent, {"raw": f"No se pudo actualizar el carrito {cart_id}."})
        except ValueError as e:
            return str(e)  # Retornar directamente el mensaje de error específico

    elif intent == "mostrar_carrito":
        if ultimo_carrito_id and ultimo_carrito_id in contenido_carrito:
            return generar_respuesta(intent, {"cart_id": ultimo_carrito_id, "items": contenido_carrito[ultimo_carrito_id]})
        else:
            return generar_respuesta(intent, {"raw": "No tienes ningún carrito creado aún."})

    elif intent == "recomendar_productos":
        context = params.get("context", "").lower()
        tipo = params.get("tipo", "").lower()
        caracteristicas = params.get("caracteristicas", "").lower()
        
        # Construir query de búsqueda basado en el contexto
        query_parts = []
        
        if "primavera" in context:
            query_parts.extend(["camisa", "blusa", "pantalón", "jean"])
        elif "verano" in context:
            query_parts.extend(["short", "remera", "vestido", "sandalia"])
        elif "invierno" in context:
            query_parts.extend(["abrigo", "buzo", "pantalón", "botas"])
        elif "formal" in context or "cena" in context:
            query_parts.extend(["camisa", "pantalón", "vestido", "zapatos"])
        
        if "ligero" in caracteristicas:
            query_parts.extend(["remera", "camisa", "vestido"])
        if "outfit" in tipo:
            query_parts.extend(["camisa", "pantalón", "vestido"])
        
        # Si no hay contexto específico, buscar productos populares
        if not query_parts:
            query_parts = ["camisa", "pantalón", "remera", "vestido"]
        
        # Buscar productos basado en las palabras clave
        productos_recomendados = []
        for query_part in query_parts[:3]:  # Limitar a 3 búsquedas
            resultados = buscar_productos(query_part)
            if resultados:
                productos_recomendados.extend(resultados[:2])  # Máximo 2 por categoría
        
        # Eliminar duplicados
        ids_vistos = set()
        productos_unicos = []
        for p in productos_recomendados:
            if p['id'] not in ids_vistos:
                productos_unicos.append(p)
                ids_vistos.add(p['id'])
        
        # Limitar a 6 productos recomendados
        productos_unicos = productos_unicos[:6]
        
        return generar_respuesta(intent, {
            "products": productos_unicos, 
            "context": context,
            "tipo": tipo,
            "caracteristicas": caracteristicas
        })

    else:
        return generar_respuesta(intent, {"raw": "Ups, no entendí lo que quisiste decir 😅."})


