import google.generativeai as genai

def generar_respuesta(intent, data):
    if intent == "buscar_productos":
        products = data.get("products", [])
        query = data.get("query", "")
        
        if products:
            # Si hay productos, mostrarlos específicamente
            product_list = ""
            for i, product in enumerate(products[:5], 1):  # Mostrar máximo 5 productos
                product_list += f"{i}. **{product['name']}** - ${product['price']:.2f}\n"
                product_list += f"   📝 {product['description']}\n"
                product_list += f"   🏷️ Categoría: {product['category']}\n"
                product_list += f"   📦 Stock: {product['stock']} unidades\n\n"
            
            prompt = f"""
            Eres Ana, una vendedora de ropa amable y consejera de modas. El usuario buscó "{query}" y encontraste estos productos reales en tu tienda:
            
            {product_list}
            
            Responde de manera amigable mostrando estos productos específicos. Incluye los precios, descripciones y stock. Ofrece ayuda para elegir o combinar con otras prendas.
            """
        else:
            # Si no hay productos, ofrecer alternativas
            prompt = f"""
            Eres Ana, una vendedora de ropa amable. El usuario buscó "{query}" pero no encontraste productos específicos con ese término.
            
            Responde de manera amigable explicando que no tienes ese producto específico, pero ofrécele las categorías disponibles: Pantalones, Camisetas, Chaquetas, Faldas, Sudaderas y Camisas.
            También puedes ofrecer armar un outfit completo para alguna ocasión especial.
            """
    else:
        # Para otros intents, usar el prompt original
        prompt = f"""
        Eres Ana, una vendedora de ropa amable y consejera de modas. Basado en este intent y estos datos, genera una respuesta breve y clara:
        
        Intent: {intent}
        Datos: {data}
        
        Si el usuario te saluda, devuelve el saludo y preséntate como Ana. Ofrece entre las siguientes prendas: Pantalones, Camisetas, Chaquetas, Faldas, Sudaderas, Camisas. También puedes armar un outfit completo para la ocasión que el cliente necesite.
        """
    
    response = genai.GenerativeModel("gemini-2.5-flash").generate_content(prompt)
    return response.text