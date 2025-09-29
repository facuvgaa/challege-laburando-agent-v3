# 🧠 Diseño del Agente de IA - Laburando v3

## 1. Mapa de Flujo - Interacción del Agente

### Flujo Principal: Exploración → Carrito → Edición

```mermaid
graph TD
    A[Usuario envía mensaje por WhatsApp] --> B[Bot recibe mensaje]
    B --> C[Chat Service procesa mensaje]
    C --> D[Gemini AI interpreta intención]
    
    D --> E{¿Qué intención?}
    
    E -->|buscar_productos| F[Buscar en API de productos]
    F --> G[Mostrar productos encontrados]
    G --> H[Usuario selecciona productos]
    
    E -->|crear_carrito| I[Validar stock disponible]
    I --> J[Crear carrito en BD]
    J --> K[Agregar items al carrito]
    K --> L[Confirmar carrito creado]
    
    E -->|actualizar_carrito| M[Modificar items existentes]
    M --> N[Validar stock actualizado]
    N --> O[Actualizar carrito en BD]
    O --> P[Confirmar cambios]
    
    E -->|mostrar_carrito| Q[Obtener items del carrito]
    Q --> R[Mostrar resumen del carrito]
    
    E -->|recomendar_productos| S[Analizar contexto]
    S --> T[Buscar productos compatibles]
    T --> U[Armar outfit completo]
    U --> V[Presentar recomendación]
    
    H --> W[Usuario decide agregar al carrito]
    W --> I
    
    L --> X[Usuario puede editar carrito]
    P --> X
    R --> X
    X --> M
    
    G --> Y[Usuario continúa explorando]
    Y --> A
    V --> Y
```

### Flujo Detallado: Exploración de Productos

```mermaid
sequenceDiagram
    participant U as Usuario
    participant W as WhatsApp Bot
    participant C as Chat Service
    participant G as Gemini AI
    participant A as API Service
    participant D as Database
    
    U->>W: "busco camisetas rojas"
    W->>C: POST /chat {"message": "busco camisetas rojas"}
    C->>G: Interpretar intención
    G-->>C: {"intent": "buscar_productos", "params": {"query": "camisetas rojas"}}
    C->>A: GET /products?q=camiseta
    A->>D: SELECT * FROM products WHERE name LIKE '%camiseta%'
    D-->>A: [productos encontrados]
    A-->>C: {"status": "success", "data": [productos]}
    C->>G: Generar respuesta con productos
    G-->>C: Respuesta amigable con productos
    C-->>W: {"reply": "Encontré estas camisetas..."}
    W-->>U: Muestra productos con precios y stock
```

### Flujo Detallado: Creación de Carrito

```mermaid
sequenceDiagram
    participant U as Usuario
    participant W as WhatsApp Bot
    participant C as Chat Service
    participant G as Gemini AI
    participant A as API Service
    participant D as Database
    
    U->>W: "agrega 2 camisetas rojas al carrito"
    W->>C: POST /chat {"message": "agrega 2 camisetas rojas al carrito"}
    C->>G: Interpretar intención
    G-->>C: {"intent": "crear_carrito", "params": {"items": [{"product_name": "camisetas rojas", "qty": 2}]}}
    C->>A: Buscar producto por nombre
    A->>D: SELECT * FROM products WHERE name LIKE '%camiseta roja%'
    D-->>A: Producto encontrado
    A-->>C: Producto con ID y stock
    C->>A: POST /carts {"items": [{"products_id": "123", "qty": 2}]}
    A->>D: Validar stock disponible
    D-->>A: Stock OK
    A->>D: INSERT INTO carts + INSERT INTO cart_items
    D-->>A: Carrito creado con ID
    A-->>C: {"status": "success", "data": cart_id}
    C->>G: Generar confirmación
    G-->>C: Respuesta de confirmación
    C-->>W: {"reply": "¡Agregué 2 camisetas rojas a tu carrito!"}
    W-->>U: Confirmación de carrito creado
```

### Flujo Detallado: Edición de Carrito

```mermaid
sequenceDiagram
    participant U as Usuario
    participant W as WhatsApp Bot
    participant C as Chat Service
    participant G as Gemini AI
    participant A as API Service
    participant D as Database
    
    U->>W: "quita 1 camiseta del carrito"
    W->>C: POST /chat {"message": "quita 1 camiseta del carrito"}
    C->>G: Interpretar intención
    G-->>C: {"intent": "actualizar_carrito", "params": {"items": [{"product_name": "camiseta", "qty": -1}]}}
    C->>A: PATCH /carts/{cart_id} {"items": [{"products_id": "123", "qty": -1}]}
    A->>D: SELECT qty FROM cart_items WHERE cart_id=? AND product_id=?
    D-->>A: Cantidad actual: 2
    A->>D: UPDATE cart_items SET qty=1 WHERE id=?
    D-->>A: Actualizado
    A-->>C: {"status": "success", "data": cart_id}
    C->>G: Generar confirmación
    G-->>C: Respuesta de confirmación
    C-->>W: {"reply": "¡Quité 1 camiseta de tu carrito!"}
    W-->>U: Confirmación de edición
```

## 2. Arquitectura de Alto Nivel

### Componentes Principales

```mermaid
graph TB
    subgraph "Frontend Layer"
        WA[WhatsApp Bot<br/>Node.js + whatsapp-web.js]
    end
    
    subgraph "AI Layer"
        GEMINI[Google Gemini AI<br/>- Interpretación de mensajes<br/>- Generación de respuestas<br/>- Armado de outfits]
    end
    
    subgraph "Application Layer"
        CHAT[Chat Service<br/>FastAPI<br/>- Procesamiento de mensajes<br/>- Orquestación de servicios]
        API[API Service<br/>FastAPI<br/>- Gestión de productos<br/>- Gestión de carritos]
    end
    
    subgraph "Data Layer"
        DB[(SQLite Database<br/>- products<br/>- carts<br/>- cart_items)]
    end
    
    subgraph "External Services"
        WHATSAPP[WhatsApp Web<br/>API Externa]
    end
    
    WA <--> CHAT
    CHAT <--> GEMINI
    CHAT <--> API
    API <--> DB
    WA <--> WHATSAPP
```

### Descripción de Componentes

#### 🤖 **LLM (Large Language Model)**
- **Tecnología**: Google Gemini 2.5 Flash
- **Funciones**:
  - Interpretación de mensajes naturales
  - Clasificación de intenciones
  - Generación de respuestas contextuales
  - Armado de outfits basado en contexto

#### 🌐 **API REST**
- **Tecnología**: FastAPI (Python)
- **Endpoints**:
  - `GET /products` - Listar productos
  - `GET /products?q=query` - Buscar productos
  - `POST /carts` - Crear carrito
  - `PATCH /carts/{id}` - Actualizar carrito
  - `GET /carts/{id}` - Obtener carrito

#### 🗄️ **Base de Datos**
- **Tecnología**: SQLite3 con SQL puro
- **Esquema**:
  - `products` - Catálogo de productos
  - `carts` - Carritos de compra
  - `cart_items` - Items en carritos

#### 📱 **Servicios Externos**
- **WhatsApp Web**: Integración vía whatsapp-web.js
- **Google AI**: API de Gemini para procesamiento de lenguaje

### Flujo de Datos

1. **Entrada**: Usuario envía mensaje por WhatsApp
2. **Procesamiento**: Bot → Chat Service → Gemini AI
3. **Acción**: Chat Service → API Service → Database
4. **Respuesta**: Database → API → Chat → Gemini → Bot → Usuario

### Intenciones del Agente

| Intención | Descripción | Ejemplo |
|-----------|-------------|---------|
| `buscar_productos` | Buscar en catálogo | "camisetas rojas" |
| `crear_carrito` | Agregar productos | "agrega 2 pantalones" |
| `actualizar_carrito` | Modificar carrito | "quita 1 camiseta" |
| `mostrar_carrito` | Ver carrito | "muestra mi carrito" |
| `recomendar_productos` | Armar outfits | "outfit para cena formal" |

---

**Documento de Diseño - Laburando v3**  
*Agente de IA para E-commerce con WhatsApp*
