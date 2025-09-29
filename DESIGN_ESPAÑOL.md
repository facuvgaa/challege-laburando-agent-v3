# DISEÑO DEL AGENTE DE IA - LABURANDO V3

## 1. MAPA DE FLUJO - INTERACCIÓN DEL AGENTE

### Flujo Principal: Exploración → Carrito → Edición

El agente de IA procesa las interacciones del usuario siguiendo este flujo principal:

1. El usuario envía un mensaje por WhatsApp
2. El bot recibe el mensaje y lo envía al Chat Service
3. El Chat Service procesa el mensaje y lo envía a Gemini AI
4. Gemini AI interpreta la intención del usuario
5. Según la intención detectada, se ejecuta la acción correspondiente:

**Para búsqueda de productos:**
- Buscar en la API de productos
- Mostrar productos encontrados
- Permitir al usuario seleccionar productos

**Para creación de carrito:**
- Validar stock disponible
- Crear carrito en la base de datos
- Agregar items al carrito
- Confirmar carrito creado

**Para edición de carrito:**
- Modificar items existentes
- Validar stock actualizado
- Actualizar carrito en la base de datos
- Confirmar cambios

**Para mostrar carrito:**
- Obtener items del carrito
- Mostrar resumen del carrito

**Para recomendaciones:**
- Analizar contexto del usuario
- Buscar productos compatibles
- Armar outfit completo
- Presentar recomendación

### Flujo Detallado: Exploración de Productos

1. Usuario envía: "busco camisetas rojas"
2. WhatsApp Bot recibe el mensaje
3. Bot envía POST /chat con el mensaje al Chat Service
4. Chat Service envía el mensaje a Gemini AI para interpretar intención
5. Gemini AI responde: {"intent": "buscar_productos", "params": {"query": "camisetas rojas"}}
6. Chat Service hace GET /products?q=camiseta a la API Service
7. API Service consulta la base de datos: SELECT * FROM products WHERE name LIKE '%camiseta%'
8. Base de datos devuelve productos encontrados
9. API Service responde con los productos al Chat Service
10. Chat Service envía los productos a Gemini AI para generar respuesta
11. Gemini AI genera respuesta amigable con los productos
12. Chat Service responde al Bot con la respuesta generada
13. Bot muestra los productos al usuario con precios y stock

### Flujo Detallado: Creación de Carrito

1. Usuario envía: "agrega 2 camisetas rojas al carrito"
2. WhatsApp Bot recibe el mensaje
3. Bot envía POST /chat con el mensaje al Chat Service
4. Chat Service envía el mensaje a Gemini AI para interpretar intención
5. Gemini AI responde: {"intent": "crear_carrito", "params": {"items": [{"product_name": "camisetas rojas", "qty": 2}]}}
6. Chat Service busca el producto por nombre en la API
7. API Service consulta: SELECT * FROM products WHERE name LIKE '%camiseta roja%'
8. Base de datos devuelve el producto con ID y stock
9. API Service responde con el producto al Chat Service
10. Chat Service hace POST /carts con los items al API Service
11. API Service valida stock disponible en la base de datos
12. Si stock es suficiente, API Service crea el carrito: INSERT INTO carts + INSERT INTO cart_items
13. Base de datos confirma carrito creado con ID
14. API Service responde con éxito al Chat Service
15. Chat Service envía confirmación a Gemini AI para generar respuesta
16. Gemini AI genera respuesta de confirmación
17. Chat Service responde al Bot con la confirmación
18. Bot confirma al usuario que el carrito fue creado

### Flujo Detallado: Edición de Carrito

1. Usuario envía: "quita 1 camiseta del carrito"
2. WhatsApp Bot recibe el mensaje
3. Bot envía POST /chat con el mensaje al Chat Service
4. Chat Service envía el mensaje a Gemini AI para interpretar intención
5. Gemini AI responde: {"intent": "actualizar_carrito", "params": {"items": [{"product_name": "camiseta", "qty": -1}]}}
6. Chat Service hace PATCH /carts/{cart_id} con los items al API Service
7. API Service consulta cantidad actual: SELECT qty FROM cart_items WHERE cart_id=? AND product_id=?
8. Base de datos devuelve cantidad actual (ej: 2)
9. API Service actualiza: UPDATE cart_items SET qty=1 WHERE id=?
10. Base de datos confirma actualización
11. API Service responde con éxito al Chat Service
12. Chat Service envía confirmación a Gemini AI para generar respuesta
13. Gemini AI genera respuesta de confirmación
14. Chat Service responde al Bot con la confirmación
15. Bot confirma al usuario que el carrito fue editado

## 2. ARQUITECTURA DE ALTO NIVEL

### Componentes Principales

**Capa de Frontend:**
- WhatsApp Bot (Node.js + whatsapp-web.js)

**Capa de IA:**
- Google Gemini AI
  - Interpretación de mensajes
  - Generación de respuestas
  - Armado de outfits

**Capa de Aplicación:**
- Chat Service (FastAPI)
  - Procesamiento de mensajes
  - Orquestación de servicios
- API Service (FastAPI)
  - Gestión de productos
  - Gestión de carritos

**Capa de Datos:**
- Base de Datos SQLite
  - Tabla products
  - Tabla carts
  - Tabla cart_items

**Servicios Externos:**
- WhatsApp Web (API Externa)

### Descripción de Componentes

**LLM (Large Language Model):**
- Tecnología: Google Gemini 2.5 Flash
- Funciones:
  - Interpretación de mensajes naturales
  - Clasificación de intenciones
  - Generación de respuestas contextuales
  - Armado de outfits basado en contexto

**API REST:**
- Tecnología: FastAPI (Python)
- Endpoints:
  - GET /products - Listar productos
  - GET /products?q=query - Buscar productos
  - POST /carts - Crear carrito
  - PATCH /carts/{id} - Actualizar carrito
  - GET /carts/{id} - Obtener carrito

**Base de Datos:**
- Tecnología: SQLite3 con SQL puro
- Esquema:
  - products - Catálogo de productos
  - carts - Carritos de compra
  - cart_items - Items en carritos

**Servicios Externos:**
- WhatsApp Web: Integración vía whatsapp-web.js
- Google AI: API de Gemini para procesamiento de lenguaje

### Flujo de Datos

1. Entrada: Usuario envía mensaje por WhatsApp
2. Procesamiento: Bot → Chat Service → Gemini AI
3. Acción: Chat Service → API Service → Database
4. Respuesta: Database → API → Chat → Gemini → Bot → Usuario

### Intenciones del Agente

| Intención | Descripción | Ejemplo |
|-----------|-------------|---------|
| buscar_productos | Buscar en catálogo | "camisetas rojas" |
| crear_carrito | Agregar productos | "agrega 2 pantalones" |
| actualizar_carrito | Modificar carrito | "quita 1 camiseta" |
| mostrar_carrito | Ver carrito | "muestra mi carrito" |
| recomendar_productos | Armar outfits | "outfit para cena formal" |

### Endpoints de la API

**GET /products**
- Descripción: Lista todos los productos disponibles
- Parámetros: Ninguno
- Respuesta: Lista de productos con id, nombre, descripción, categoría, precio y stock

**GET /products?q=query**
- Descripción: Busca productos por término de búsqueda
- Parámetros: q (string) - término de búsqueda
- Respuesta: Lista de productos que coinciden con la búsqueda

**POST /carts**
- Descripción: Crea un nuevo carrito de compras
- Parámetros: items (array) - lista de productos con cantidad
- Respuesta: ID del carrito creado

**PATCH /carts/{id}**
- Descripción: Actualiza un carrito existente
- Parámetros: id (int) - ID del carrito, items (array) - cambios a realizar
- Respuesta: Carrito actualizado o mensaje de eliminación si quedó vacío

**GET /carts/{id}**
- Descripción: Obtiene el contenido de un carrito
- Parámetros: id (int) - ID del carrito
- Respuesta: Lista de items en el carrito con detalles de productos

---

DOCUMENTO DE DISEÑO - LABURANDO V3
Agente de IA para E-commerce con WhatsApp
