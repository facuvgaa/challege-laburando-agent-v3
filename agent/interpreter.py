import google.generativeai as genai
import google.generativeai as genai
import json 
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def interpret_message(message: str) -> dict:
    prompt = f"""
Tu única tarea es analizar el mensaje del usuario y devolver un JSON con dos campos:

- "intent": uno de ["buscar_productos", "detalle_producto", "crear_carrito", "actualizar_carrito", "mostrar_carrito", "recomendar_productos", "desconocido"]
- "params": un objeto con los parámetros necesarios.

⚠️ IMPORTANTE:
- NO respondas con texto explicativo.
- NO intentes realizar la acción.
- NO incluyas frases, saludos ni explicaciones.
- Devuelve **solo JSON válido**.

Ejemplos:

Usuario: "Quiero ver pantalones verdes XXL"
Respuesta:
{{
  "intent": "buscar_productos",
  "params": {{"query": "pantalones verdes XXL"}}
}}

Usuario: "Mostrame detalle del producto 001"
Respuesta:
{{
  "intent": "detalle_producto",
  "params": {{"product_id": "001"}}
}}

Usuario: "Agregá 2 pantalones verdes XXL a mi carrito"
Respuesta:
{{
  "intent": "crear_carrito",
  "params": {{
    "items": [{{"product_name": "pantalones verdes XXL", "qty": 2}}]
  }}
}}

Usuario: "Quitá 1 pantalón verde del carrito"
Respuesta:
{{
  "intent": "actualizar_carrito",
  "params": {{
    "items": [{{"product_name": "pantalón verde", "qty": -1}}]
  }}
}}

Usuario: "Eliminá todos los pantalones del carrito"
Respuesta:
{{
  "intent": "actualizar_carrito",
  "params": {{
    "items": [{{"product_name": "pantalones", "qty": 0}}]
  }}
}}

Usuario: "Mostrame el carrito"
Respuesta:
{{
  "intent": "mostrar_carrito",
  "params": {{}}
}}

Usuario: "¿Qué hay en mi carrito?"
Respuesta:
{{
  "intent": "mostrar_carrito",
  "params": {{}}
}}

Usuario: "recomendame ropa para la primavera"
Respuesta:
{{
  "intent": "recomendar_productos",
  "params": {{"context": "primavera", "tipo": "ropa"}}
}}

Usuario: "recomendame algo ligero para el verano"
Respuesta:
{{
  "intent": "recomendar_productos",
  "params": {{"context": "verano", "caracteristicas": "ligero"}}
}}

Usuario: "recomendame un outfit para una cena formal"
Respuesta:
{{
  "intent": "recomendar_productos",
  "params": {{"context": "cena formal", "tipo": "outfit"}}
}}

Si el mensaje no coincide con ninguna intención, devuelve:
{{
  "intent": "desconocido",
  "params": {{}}
}}

Mensaje del usuario: "{message}"
"""

    try:
        response = genai.GenerativeModel("gemini-2.5-flash").generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )

        print("🔍 RAW:", response.text)  # 👈 debug, para ver lo que devuelve el modelo
        return json.loads(response.text)
        
    except Exception as e:
        print(f"Error de API o JSON: {e}")
        return {"intent": "desconocido", "params": {}}
