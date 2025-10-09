# 🛍️ Laburando v3 - Bot de WhatsApp para E-commerce

Un sistema completo de e-commerce con bot de WhatsApp que permite a los usuarios buscar productos, gestionar carritos de compras y recibir recomendaciones personalizadas.

## 🚀 Características

- **🤖 Bot de WhatsApp**: Interfaz conversacional para compras
- **🔍 Búsqueda Inteligente**: Encuentra productos por nombre, color, categoría
- **🛒 Gestión de Carrito**: Agregar, quitar y modificar productos
- **👗 Armado de Outfits**: Crea conjuntos completos basados en contexto y ocasión
- **💡 Recomendaciones**: Sugerencias personalizadas basadas en contexto
- **📊 API REST**: Endpoints para integración con otros sistemas
- **🧠 IA Integrada**: Usa Google Gemini para interpretación de mensajes

## 🏗️ Arquitectura

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   WhatsApp      │    │   Chat Service  │    │   API Service   │
│   Bot (Node.js) │◄──►│   (FastAPI)     │◄──►│   (FastAPI)     │
│                 │    │                 │    │                 │
│ - QR Scanner    │    │ - Gemini AI     │    │ - Products      │
│ - Message Handle│    │ - Intent Parse  │    │ - Cart Mgmt     │
│ - User Session  │    │ - Response Gen  │    │ - SQLite3 DB    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## ✅ Cumplimiento de Requisitos Técnicos

- **✅ ORM/SQL**: SQL puro con SQLite3 (requisito cumplido)
- **✅ API REST**: FastAPI con endpoints completos
- **✅ Base de Datos**: SQLite3 con esquema normalizado
- **✅ Contenedores**: Docker Compose para orquestación
- **✅ IA/ML**: Google Gemini para procesamiento de lenguaje natural
- **✅ Bot de WhatsApp**: Integración completa con whatsapp-web.js

## 📋 Requisitos

- Docker & Docker Compose
- Node.js 20+
- Python 3.12+
- API Key de Google Gemini

## 🛠️ Instalación

### 1. Clonar el repositorio
```bash
git clone https://github.com/facuvgaa/challege-laburando-agent-v3
cd laburando-v3
```

### 2. Configurar variables de entorno
Crear archivo `.env` en la raíz del proyecto:
```bash
GEMINI_API_KEY=tu_api_key_de_gemini_aqui
```

### 3. Levantar los servicios
```bash
docker compose up --build
```

## 🎯 Uso

### 1. Conectar WhatsApp
1. Ejecuta `docker compose up`
2. Escanea el QR que aparece en los logs del contenedor `whatsapp`
3. ¡Listo! El bot está conectado

### 2. Comandos disponibles

#### 🔍 Búsqueda de productos
```
"camisetas"
"pantalones verdes"
"chaquetas azules"
```

#### 🛒 Gestión de carrito
```
"agrega 2 camisetas rojas al carrito"
"quita 1 pantalón del carrito"
"muestra mi carrito"
```

#### 👗 Armado de Outfits
```
"armame un outfit para una cena formal"
"necesito un conjunto para primavera"
"quiero un look casual para el fin de semana"
"armame un outfit elegante para una entrevista"
"necesito ropa para una fiesta de verano"
```

#### 💡 Recomendaciones
```
"recomendame ropa para primavera"
"necesito algo ligero para el verano"
"que me recomendas para el invierno"
```

## 🔧 Servicios

### API Service (Puerto 8000)
- **GET** `/products` - Listar productos
- **GET** `/products?q=query` - Buscar productos
- **POST** `/carts` - Crear carrito
- **PATCH** `/carts/{id}` - Actualizar carrito
- **GET** `/carts/{id}` - Obtener carrito

### Chat Service (Puerto 8001)
- **POST** `/chat` - Procesar mensajes del bot

### WhatsApp Bot
- Escanea QR para conectar
- Procesa mensajes automáticamente
- Mantiene sesión activa

## 📊 Base de Datos

### Implementación: SQL Puro (Requisito Cumplido)
El sistema usa **SQL puro con SQLite3** sin ORM, cumpliendo con el requisito técnico:
- **✅ SQL directo**: Consultas SQL nativas sin abstracción
- **✅ SQLite3**: Base de datos ligera y portable
- **✅ Conexiones manuales**: Control total sobre las transacciones
- **✅ Validaciones explícitas**: Manejo manual de errores y validaciones

### Esquema de Base de Datos
```sql
-- Tabla de productos
CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    category TEXT,
    price REAL,
    stock INTEGER
);

-- Tabla de carritos
CREATE TABLE carts (
    id INTEGER PRIMARY KEY,
    created_at TEXT,
    updated_at TEXT
);

-- Tabla de items del carrito
CREATE TABLE cart_items (
    id INTEGER PRIMARY KEY,
    cart_id INTEGER,
    product_id TEXT,
    qty INTEGER,
    FOREIGN KEY (cart_id) REFERENCES carts(id)
);
```

### Ejemplos de Consultas SQL
```python
# Búsqueda de productos con SQL puro
def get_product(q: str = None):
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM products WHERE stock > 0"
    if q:
        query += " AND (LOWER(name) LIKE ? OR LOWER(description) LIKE ?)"
        params = [f"%{q}%", f"%{q}%"]
        cursor.execute(query, params)
    else:
        cursor.execute(query)
    
    return [dict(row) for row in cursor.fetchall()]

# Creación de carrito con validación de stock
def create_cart(items):
    conn = get_connection()
    cursor = conn.cursor()
    
    # Validar stock antes de crear carrito
    for item in items:
        cursor.execute("SELECT stock FROM products WHERE id=?", (item['product_id'],))
        stock = cursor.fetchone()[0]
        if item['qty'] > stock:
            raise ValueError(f"Stock insuficiente: {stock} disponible")
    
    # Crear carrito y items
    cursor.execute("INSERT INTO carts (created_at) VALUES (?)", (datetime.now(),))
    cart_id = cursor.lastrowid
    
    for item in items:
        cursor.execute(
            "INSERT INTO cart_items (cart_id, product_id, qty) VALUES (?, ?, ?)",
            (cart_id, item['product_id'], item['qty'])
        )
    
    conn.commit()
    return cart_id
```

### Datos Incluidos
- **100 productos** de ropa (camisetas, pantalones, chaquetas, etc.)
- **Categorías**: Deportivo, Casual, Formal
- **Stock y precios** reales
- **Gestión de carritos** de compra

## 🧠 Inteligencia Artificial

### Google Gemini Integration
- **Interpretación de mensajes**: Convierte texto natural en intenciones
- **Generación de respuestas**: Crea respuestas amigables y contextuales
- **Búsqueda inteligente**: Maneja plurales, sinónimos y variaciones
- **Armado de outfits**: Combina productos para crear conjuntos completos

### 👗 Sistema de Armado de Outfits
El bot puede crear outfits completos basándose en el contexto que le proporciones:

#### Contextos reconocidos:
- **Estacionales**: primavera, verano, otoño, invierno
- **Ocasiones**: formal, casual, deportivo, fiesta, entrevista, cena
- **Características**: ligero, elegante, cómodo, moderno

#### Ejemplo de funcionamiento:
```
Usuario: "armame un outfit para una cena formal"
Bot: Busca camisas, pantalones formales, chaquetas elegantes
     y los combina en un conjunto coherente
```

#### Lógica de combinación:
1. **Analiza el contexto** (formal, casual, estación)
2. **Busca productos compatibles** en el catálogo
3. **Combina prendas** que funcionen juntas
4. **Sugiere accesorios** complementarios
5. **Presenta el outfit completo** con precios y stock

### Intenciones soportadas
- `buscar_productos` - Buscar en el catálogo
- `crear_carrito` - Agregar productos al carrito
- `actualizar_carrito` - Modificar carrito existente
- `mostrar_carrito` - Ver contenido del carrito
- `recomendar_productos` - Obtener sugerencias y armar outfits completos

## 🚀 Despliegue en Servidor

### 1. Preparar el servidor
```bash
# Instalar Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Instalar Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. Clonar y configurar
```bash
git clone https://github.com/facuvgaa/challege-laburando-agent-v3
cd laburando-v3
echo "GEMINI_API_KEY=tu_api_key" > .env
```

### 3. Despliegue Automático con Base de Datos

#### 🗄️ **Inicialización Automática de Base de Datos**
El script de deploy incluye inicialización automática de la base de datos:

```bash
# Deploy completo (incluye inicialización automática de DB)
./scripts/deploy.sh deploy

# Solo inicializar base de datos
./scripts/deploy.sh init-db

# Health check (verifica DB + servicios)
./scripts/deploy.sh health

# Ver ayuda completa
./scripts/deploy.sh help
```

#### **¿Qué hace automáticamente?**
- ✅ **Verifica** si existe `data/productos.db`
- ✅ **Instala** dependencias Python si es necesario (`pandas`, `openpyxl`)
- ✅ **Crea** base de datos con datos de prueba desde `scripts/setup_test_db.py`
- ✅ **Carga datos reales** si existe `db/products.xlsx`:
  - Ejecuta `db/carga_carrito.py` (crea tablas de carritos)
  - Ejecuta `db/carga_db.py` (carga productos desde Excel)
- ✅ **Verifica** que la base de datos esté funcionando en health checks

### 4. Despliegue Manual (alternativo)
```bash
# Levantar servicios manualmente
docker compose up -d

# Verificar funcionamiento
curl http://localhost:8000/products
curl http://localhost:8001/chat -X POST -H "Content-Type: application/json" -d '{"message": "hola"}'
```

### 5. Verificar funcionamiento
```bash
# Ver logs
docker compose logs -f

# Verificar servicios
curl http://localhost:8000/products
curl http://localhost:8001/chat -X POST -H "Content-Type: application/json" -d '{"message": "hola"}'
```

## 🔍 Monitoreo

### Ver logs en tiempo real
```bash
# Todos los servicios
docker compose logs -f

# Servicio específico
docker compose logs -f whatsapp
docker compose logs -f chat
docker compose logs -f api
```

### Estado de contenedores
```bash
docker compose ps
```

### 🛠️ Comandos de Deployment Avanzados
```bash
# Health check completo (verifica DB + servicios)
./scripts/deploy.sh health

# Crear backup del proyecto actual
./scripts/deploy.sh backup

# Rollback al último backup
./scripts/deploy.sh rollback

# Ver ayuda completa del script
./scripts/deploy.sh help
```

## 🛡️ Seguridad

- ✅ Variables de entorno para API keys
- ✅ Archivo `.env` en `.gitignore`
- ✅ Contenedores aislados
- ✅ Comunicación interna entre servicios

## 🚀 CI/CD Pipeline

El proyecto incluye un pipeline de CI/CD básico pero efectivo usando GitHub Actions:

### ✅ Automatización incluida

- **🧪 Testing automático**: Ejecuta tests en cada push/PR
- **🐳 Build de Docker**: Verifica que todos los contenedores compilen correctamente
- **🔒 Security scan**: Escanea dependencias y código en busca de vulnerabilidades
- **🚀 Deploy automático**: (Opcional) Despliega automáticamente en el servidor

### 📋 Workflows configurados

#### 1. CI Pipeline (`.github/workflows/ci.yml`)
Se ejecuta en cada push y pull request:
- Instala dependencias Python
- Ejecuta tests unitarios
- Verifica endpoints de la API
- Construye todas las imágenes Docker
- Valida configuración de Docker Compose
- Ejecuta escaneo de seguridad

#### 2. Deploy Pipeline (`.github/workflows/deploy.yml`)
Se ejecuta solo en push a `main`:
- Despliega automáticamente al servidor
- Reinicia contenedores con nueva versión
- Ejecuta health checks
- Limpia imágenes Docker antiguas

### 🔧 Configuración del servidor

Para habilitar deploy automático, configura estos secrets en GitHub:

```
SERVER_HOST=tu-servidor.com
SERVER_USER=usuario
SSH_PRIVATE_KEY=tu-clave-privada-ssh
```

### 🧪 Ejecutar tests localmente

```bash
# Instalar dependencias de testing
pip install -r requirements.txt

# Ejecutar todos los tests
pytest

# Ejecutar tests específicos
pytest tests/test_api_real_data.py -v

# Ejecutar con coverage
pytest --cov=api --cov=agent
```

### 📊 Monitoreo del pipeline

- Ve a la pestaña "Actions" en tu repositorio de GitHub
- Cada push/PR mostrará el estado del pipeline
- Los tests fallidos bloquearán el merge automáticamente

## 📝 Estructura del Proyecto

```
laburando-v3/
├── agent/                 # Servicio de chat con IA
│   ├── main.py           # FastAPI app
│   ├── interpreter.py    # Interpretación con Gemini
│   ├── responder.py      # Generación de respuestas
│   ├── queries.py        # Consultas a la API
│   └── handle_user_message.py
├── api/                  # API de productos y carritos
│   ├── main.py          # FastAPI app
│   ├── models.py        # Modelos de datos
│   └── queries.py       # Consultas a BD
├── whatsapp/            # Bot de WhatsApp
│   ├── index.js         # Lógica del bot
│   └── package.json     # Dependencias Node.js
├── db/                  # Base de datos y scripts
│   ├── productos.db     # SQLite database
│   └── products.xlsx    # Datos iniciales
├── docker-compose.yml   # Orquestación de servicios
└── .env                 # Variables de entorno
```

## 🤝 Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

## 🆘 Soporte

Si tienes problemas:

1. Verifica que Docker esté corriendo
2. Revisa los logs: `docker compose logs`
3. Verifica la API key de Gemini
4. Asegúrate de que los puertos 8000 y 8001 estén libres
5. **Problema con base de datos**: Ejecuta `./scripts/deploy.sh init-db` para recrear la base de datos
6. **Health check completo**: Ejecuta `./scripts/deploy.sh health` para verificar todos los servicios

## 🎉 ¡Listo!

Tu bot de WhatsApp está listo para vender ropa. ¡Escanea el QR y comienza a chatear!

---

**Desarrollado con ❤️ usando FastAPI, Node.js, Docker y Google Gemini AI**
