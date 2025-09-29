import pytest
import httpx
from fastapi.testclient import TestClient
from api.main import app
import sqlite3
import os
from datetime import datetime

# Configurar cliente de prueba
client = TestClient(app)

# Usar la base de datos real
REAL_DB_PATH = "data/productos.db"

@pytest.fixture(scope="function")
def setup_real_db():
    """Configurar conexión a la base de datos real"""
    # Verificar que la base de datos existe
    if not os.path.exists(REAL_DB_PATH):
        pytest.skip("Base de datos real no encontrada. Ejecuta db/carga_db.py primero.")
    
    # Obtener algunos productos reales para las pruebas
    conn = sqlite3.connect(REAL_DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Obtener productos con stock
    cursor.execute("SELECT id, name, stock FROM products WHERE stock > 0 LIMIT 10")
    products_with_stock = cursor.fetchall()
    
    # Obtener productos sin stock
    cursor.execute("SELECT id, name, stock FROM products WHERE stock = 0 LIMIT 5")
    products_no_stock = cursor.fetchall()
    
    # Obtener un producto inexistente (ID muy alto)
    cursor.execute("SELECT MAX(CAST(id AS INTEGER)) as max_id FROM products")
    max_id_result = cursor.fetchone()
    max_id = int(max_id_result[0]) if max_id_result[0] else 0
    nonexistent_id = str(max_id + 1000)
    
    conn.close()
    
    return {
        'products_with_stock': [dict(p) for p in products_with_stock],
        'products_no_stock': [dict(p) for p in products_no_stock],
        'nonexistent_id': nonexistent_id,
        'sample_product': dict(products_with_stock[0]) if products_with_stock else None
    }


class TestProductsEndpointReal:
    """Pruebas para el endpoint GET /products con datos reales"""
    
    def test_get_products_success(self, setup_real_db):
        """Prueba obtener todos los productos con stock"""
        response = client.get("/products")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert "data" in data
        assert len(data["data"]) > 0  # Debe haber productos con stock
        
        # Verificar estructura de los productos
        product = data["data"][0]
        assert "id" in product
        assert "name" in product
        assert "stock" in product
        assert product["stock"] > 0  # Solo productos con stock
    
    def test_get_products_with_query(self, setup_real_db):
        """Prueba buscar productos con query parameter"""
        test_data = setup_real_db
        if not test_data['sample_product']:
            pytest.skip("No hay productos disponibles para probar")
        
        # Buscar por parte del nombre del primer producto
        sample_name = test_data['sample_product']['name']
        search_term = sample_name.split()[0]  # Primera palabra del nombre
        
        response = client.get(f"/products?q={search_term}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert len(data["data"]) > 0
        
        # Verificar que al menos un resultado contiene el término de búsqueda
        found = any(search_term.lower() in product["name"].lower() or 
                   search_term.lower() in product.get("description", "").lower() 
                   for product in data["data"])
        assert found
    
    def test_get_products_with_query_no_results(self, setup_real_db):
        """Prueba buscar productos que no existen"""
        response = client.get("/products?q=xyz123nonexistent")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert len(data["data"]) == 0
    
    def test_get_products_empty_query(self, setup_real_db):
        """Prueba con query vacío"""
        response = client.get("/products?q=")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert len(data["data"]) > 0


class TestProductDetailEndpointReal:
    """Pruebas para el endpoint GET /products/{product_id} con datos reales"""
    
    def test_get_product_detail_success(self, setup_real_db):
        """Prueba obtener detalle de producto existente"""
        test_data = setup_real_db
        if not test_data['sample_product']:
            pytest.skip("No hay productos disponibles para probar")
        
        product_id = test_data['sample_product']['id']
        response = client.get(f"/products/{product_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == product_id
        assert "name" in data
        assert "stock" in data
    
    def test_get_product_detail_not_found(self, setup_real_db):
        """Prueba obtener detalle de producto inexistente"""
        test_data = setup_real_db
        nonexistent_id = test_data['nonexistent_id']
        
        response = client.get(f"/products/{nonexistent_id}")
        
        assert response.status_code == 404
        data = response.json()
        assert data["detail"] == "Producto no encontrado"
    
    def test_get_product_detail_empty_id(self, setup_real_db):
        """Prueba con ID vacío - FastAPI redirige a /products"""
        response = client.get("/products/")
        
        # FastAPI redirige /products/ a /products, por lo que devuelve 200
        assert response.status_code == 200


class TestCreateCartEndpointReal:
    """Pruebas para el endpoint POST /carts con datos reales"""
    
    def test_create_cart_success(self, setup_real_db):
        """Prueba crear carrito exitosamente"""
        test_data = setup_real_db
        if not test_data['products_with_stock']:
            pytest.skip("No hay productos disponibles para probar")
        
        # Usar productos reales
        products = test_data['products_with_stock'][:2]  # Tomar los primeros 2
        cart_data = {
            "items": [
                {"products_id": products[0]["id"], "qty": 2},
                {"products_id": products[1]["id"], "qty": 1}
            ]
        }
        
        response = client.post("/carts", json=cart_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "success"
        assert "data" in data
        assert isinstance(data["data"], int)  # cart_id
    
    def test_create_cart_empty_items(self, setup_real_db):
        """Prueba crear carrito con items vacíos"""
        cart_data = {"items": []}
        
        response = client.post("/carts", json=cart_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "success"
    
    def test_create_cart_invalid_product_id(self, setup_real_db):
        """Prueba crear carrito con producto inexistente"""
        test_data = setup_real_db
        nonexistent_id = test_data['nonexistent_id']
        
        cart_data = {
            "items": [
                {"products_id": nonexistent_id, "qty": 1}
            ]
        }
        
        response = client.post("/carts", json=cart_data)
        
        # Debería crear el carrito pero con el producto inexistente
        assert response.status_code == 201
    
    def test_create_cart_invalid_data(self, setup_real_db):
        """Prueba crear carrito con datos inválidos"""
        cart_data = {
            "items": [
                {"products_id": "1"}  # Falta qty
            ]
        }
        
        response = client.post("/carts", json=cart_data)
        
        assert response.status_code == 422  # Validation error
    
    def test_create_cart_negative_qty(self, setup_real_db):
        """Prueba crear carrito con cantidad negativa"""
        test_data = setup_real_db
        if not test_data['products_with_stock']:
            pytest.skip("No hay productos disponibles para probar")
        
        product_id = test_data['products_with_stock'][0]["id"]
        cart_data = {
            "items": [
                {"products_id": product_id, "qty": -1}
            ]
        }
        
        response = client.post("/carts", json=cart_data)
        
        assert response.status_code == 201  # Se crea pero con qty negativa


class TestUpdateCartEndpointReal:
    """Pruebas para el endpoint PATCH /carts/{cart_id} con datos reales"""
    
    def test_update_cart_success(self, setup_real_db):
        """Prueba actualizar carrito exitosamente"""
        test_data = setup_real_db
        if not test_data['products_with_stock']:
            pytest.skip("No hay productos disponibles para probar")
        
        # Primero crear un carrito
        products = test_data['products_with_stock'][:2]
        cart_data = {
            "items": [
                {"products_id": products[0]["id"], "qty": 2}
            ]
        }
        create_response = client.post("/carts", json=cart_data)
        cart_id = create_response.json()["data"]
        
        # Actualizar el carrito
        update_data = {
            "items": [
                {"products_id": products[0]["id"], "qty": 3},
                {"products_id": products[1]["id"], "qty": 1}
            ]
        }
        
        response = client.patch(f"/carts/{cart_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["data"] == cart_id
    
    def test_update_cart_remove_item(self, setup_real_db):
        """Prueba actualizar carrito removiendo un item (qty=0)"""
        test_data = setup_real_db
        if not test_data['products_with_stock']:
            pytest.skip("No hay productos disponibles para probar")
        
        # Crear carrito
        products = test_data['products_with_stock'][:2]
        cart_data = {
            "items": [
                {"products_id": products[0]["id"], "qty": 2},
                {"products_id": products[1]["id"], "qty": 1}
            ]
        }
        create_response = client.post("/carts", json=cart_data)
        cart_id = create_response.json()["data"]
        
        # Remover un item
        update_data = {
            "items": [
                {"products_id": products[0]["id"], "qty": 0}  # Remover
            ]
        }
        
        response = client.patch(f"/carts/{cart_id}", json=update_data)
        
        assert response.status_code == 200
    
    def test_update_cart_nonexistent_cart(self, setup_real_db):
        """Prueba actualizar carrito inexistente"""
        test_data = setup_real_db
        if not test_data['products_with_stock']:
            pytest.skip("No hay productos disponibles para probar")
        
        product_id = test_data['products_with_stock'][0]["id"]
        update_data = {
            "items": [
                {"products_id": product_id, "qty": 1}
            ]
        }
        
        response = client.patch("/carts/999", json=update_data)
        
        assert response.status_code == 200  # No debería fallar, solo no actualizar nada
    
    def test_update_cart_invalid_data(self, setup_real_db):
        """Prueba actualizar carrito con datos inválidos"""
        update_data = {
            "items": [
                {"products_id": "1"}  # Falta qty
            ]
        }
        
        response = client.patch("/carts/1", json=update_data)
        
        assert response.status_code == 422  # Validation error


class TestIntegrationReal:
    """Pruebas de integración con datos reales"""
    
    def test_full_cart_workflow(self, setup_real_db):
        """Prueba flujo completo: crear carrito, agregar items, actualizar"""
        test_data = setup_real_db
        if len(test_data['products_with_stock']) < 3:
            pytest.skip("No hay suficientes productos disponibles para probar")
        
        products = test_data['products_with_stock'][:3]
        
        # 1. Crear carrito
        cart_data = {
            "items": [
                {"products_id": products[0]["id"], "qty": 1},
                {"products_id": products[1]["id"], "qty": 2}
            ]
        }
        create_response = client.post("/carts", json=cart_data)
        assert create_response.status_code == 201
        cart_id = create_response.json()["data"]
        
        # 2. Actualizar carrito
        update_data = {
            "items": [
                {"products_id": products[0]["id"], "qty": 3},  # Aumentar cantidad
                {"products_id": products[1]["id"], "qty": 0},  # Remover
                {"products_id": products[2]["id"], "qty": 1}   # Agregar nuevo
            ]
        }
        update_response = client.patch(f"/carts/{cart_id}", json=update_data)
        assert update_response.status_code == 200
        
        # 3. Verificar que el carrito se actualizó correctamente
        assert update_response.json()["data"] == cart_id


class TestAPIEndpointsReal:
    """Pruebas adicionales de endpoints con datos reales"""
    
    def test_products_endpoint_structure(self, setup_real_db):
        """Verificar estructura de respuesta del endpoint de productos"""
        response = client.get("/products")
        
        assert response.status_code == 200
        data = response.json()
        
        # Verificar estructura de respuesta
        assert "status" in data
        assert "data" in data
        assert data["status"] == "success"
        assert isinstance(data["data"], list)
        
        if data["data"]:
            product = data["data"][0]
            # Verificar campos esperados según la estructura real
            expected_fields = ["id", "name", "description", "category", "price", "stock"]
            for field in expected_fields:
                assert field in product
    
    def test_product_search_variations(self, setup_real_db):
        """Probar diferentes variaciones de búsqueda"""
        test_data = setup_real_db
        if not test_data['products_with_stock']:
            pytest.skip("No hay productos disponibles para probar")
        
        # Probar búsqueda por color
        response = client.get("/products?q=verde")
        assert response.status_code == 200
        
        # Probar búsqueda por tipo de prenda
        response = client.get("/products?q=camiseta")
        assert response.status_code == 200
        
        # Probar búsqueda por talla
        response = client.get("/products?q=XL")
        assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
