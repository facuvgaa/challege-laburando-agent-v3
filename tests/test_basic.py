"""Tests básicos que no requieren API externa"""

import pytest
import sys
import os

# Agregar el directorio raíz al path para imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_imports():
    """Test que todos los módulos se pueden importar"""
    try:
        from api.main import app
        from api.models import ProductItem, CartCreate, CartUpdate
        from agent.main import app as agent_app
        from agent.interpreter import interpret_message
        from agent.responder import generar_respuesta
        from agent.handle_user_message import handle_user_message
        print("✅ Todos los imports funcionan correctamente")
    except ImportError as e:
        pytest.fail(f"Error de import: {e}")

def test_api_app_creation():
    """Test que la app de API se crea correctamente"""
    from api.main import app
    assert app is not None
    assert hasattr(app, 'routes')

def test_agent_app_creation():
    """Test que la app del agente se crea correctamente"""
    from agent.main import app
    assert app is not None
    assert hasattr(app, 'routes')

def test_database_connection():
    """Test que la conexión a la base de datos funciona"""
    from db.coneccion import get_connection
    conn = get_connection()
    assert conn is not None
    
    # Test básico de consulta
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    assert len(tables) > 0
    print(f"✅ Base de datos conectada, {len(tables)} tablas encontradas")

def test_products_table():
    """Test que la tabla de productos tiene datos"""
    from db.coneccion import get_connection
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM products")
    count = cursor.fetchone()[0]
    assert count > 0
    print(f"✅ Tabla products tiene {count} productos")

def test_api_endpoints_structure():
    """Test que los endpoints de la API están definidos"""
    from api.main import app
    
    # Obtener todas las rutas
    routes = [route.path for route in app.routes]
    
    # Verificar endpoints principales
    expected_endpoints = [
        "/products",
        "/carts",
        "/docs",
        "/openapi.json"
    ]
    
    for endpoint in expected_endpoints:
        assert any(endpoint in route for route in routes), f"Endpoint {endpoint} no encontrado"
    
    print("✅ Endpoints principales están definidos")

def test_agent_endpoints_structure():
    """Test que los endpoints del agente están definidos"""
    from agent.main import app
    
    # Obtener todas las rutas
    routes = [route.path for route in app.routes]
    
    # Verificar endpoints principales
    expected_endpoints = [
        "/chat",
        "/docs",
        "/openapi.json"
    ]
    
    for endpoint in expected_endpoints:
        assert any(endpoint in route for route in routes), f"Endpoint {endpoint} no encontrado"
    
    print("✅ Endpoints del agente están definidos")

def test_requirements_file():
    """Test que el archivo requirements.txt existe y tiene dependencias"""
    requirements_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'requirements.txt')
    assert os.path.exists(requirements_path), "requirements.txt no encontrado"
    
    with open(requirements_path, 'r') as f:
        content = f.read()
        assert 'fastapi' in content, "FastAPI no está en requirements.txt"
        assert 'uvicorn' in content, "Uvicorn no está en requirements.txt"
        assert 'google-generativeai' in content, "Google Generative AI no está en requirements.txt"
    
    print("✅ requirements.txt tiene las dependencias principales")

def test_docker_files():
    """Test que los archivos Docker existen"""
    base_path = os.path.dirname(os.path.dirname(__file__))
    
    docker_files = [
        'Dockerfile.api',
        'Dockerfile.chat', 
        'Dockerfile.whatsapp',
        'docker-compose.yml'
    ]
    
    for docker_file in docker_files:
        file_path = os.path.join(base_path, docker_file)
        assert os.path.exists(file_path), f"{docker_file} no encontrado"
    
    print("✅ Todos los archivos Docker están presentes")
