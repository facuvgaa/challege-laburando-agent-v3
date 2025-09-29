import pytest
import os
from unittest.mock import patch, MagicMock
from agent.handle_user_message import handle_user_message
from agent.interpreter import interpret_message
from agent.responder import generar_respuesta

class TestAgent:
    """Tests para el agente de chat"""
    
    def test_interpretar_mensaje_buscar(self):
        """Test de interpretación de mensajes de búsqueda"""
        with patch('agent.interpreter.genai') as mock_genai:
            # Mock de la respuesta de Gemini
            mock_response = MagicMock()
            mock_response.text = '{"intent": "buscar_productos", "query": "camisetas", "confidence": 0.9}'
            mock_genai.GenerativeModel.return_value.generate_content.return_value = mock_response
            
            result = interpret_message("busco camisetas")
            assert result["intent"] == "buscar_productos"
            assert "camisetas" in result["query"].lower()
    
    def test_interpretar_mensaje_carrito(self):
        """Test de interpretación de mensajes de carrito"""
        with patch('agent.interpreter.genai') as mock_genai:
            mock_response = MagicMock()
            mock_response.text = '{"intent": "crear_carrito", "items": [{"product_id": "1", "qty": 2}], "confidence": 0.8}'
            mock_genai.GenerativeModel.return_value.generate_content.return_value = mock_response
            
            result = interpret_message("agrega 2 camisetas al carrito")
            assert result["intent"] == "crear_carrito"
            assert len(result["items"]) > 0
    
    def test_interpretar_mensaje_recomendacion(self):
        """Test de interpretación de mensajes de recomendación"""
        with patch('agent.interpreter.genai') as mock_genai:
            mock_response = MagicMock()
            mock_response.text = '{"intent": "recomendar_productos", "context": "primavera", "confidence": 0.9}'
            mock_genai.GenerativeModel.return_value.generate_content.return_value = mock_response
            
            result = interpret_message("recomendame ropa para primavera")
            assert result["intent"] == "recomendar_productos"
            assert "primavera" in result["context"].lower()
    
    @patch('agent.responder.genai')
    def test_generar_respuesta(self, mock_genai):
        """Test de generación de respuestas"""
        mock_response = MagicMock()
        mock_response.text = "¡Hola! ¿En qué puedo ayudarte hoy?"
        mock_genai.GenerativeModel.return_value.generate_content.return_value = mock_response
        
        result = generar_respuesta("saludo", {"raw": "hola"})
        assert isinstance(result, str)
        assert len(result) > 0
    
    @patch('agent.handle_user_message.interpret_message')
    @patch('agent.handle_user_message.generar_respuesta')
    @patch('agent.handle_user_message.buscar_productos')
    def test_handle_user_message_sin_api(self, mock_buscar, mock_generar, mock_interpretar):
        """Test de manejo de mensajes sin depender de API externa"""
        # Mock de la interpretación
        mock_interpretar.return_value = {
            "intent": "buscar_productos",
            "params": {"query": "camisetas"}
        }
        
        # Mock de la búsqueda de productos
        mock_buscar.return_value = [
            {"id": "1", "name": "Camiseta Azul", "price": 25.0},
            {"id": "2", "name": "Camiseta Roja", "price": 30.0}
        ]
        
        # Mock de la respuesta
        mock_generar.return_value = "Aquí tienes algunas camisetas que podrían interesarte..."
        
        result = handle_user_message("busco camisetas")
        assert isinstance(result, str)
        assert len(result) > 0
        
        # Verificar que se llamaron las funciones mockeadas
        mock_interpretar.assert_called_once()
        mock_buscar.assert_called_once()
        mock_generar.assert_called_once()

# Tests de integración que requieren API key (solo para desarrollo local)
class TestAgentIntegration:
    """Tests de integración que requieren API key real"""
    
    @pytest.mark.skipif(not os.getenv('GEMINI_API_KEY'), reason="Requiere GEMINI_API_KEY")
    def test_handle_user_message_real(self):
        """Test real con API de Gemini (solo si hay API key)"""
        mensajes = [
            "hola",
            "recomendame ropa para la primavera",
            "busco camisetas",
        ]
        
        for msg in mensajes:
            respuesta = handle_user_message(msg)
            assert isinstance(respuesta, str)
            assert len(respuesta) > 0
            print(f"Usuario: {msg}")
            print(f"Agente: {respuesta}\n{'-'*50}")