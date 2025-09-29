#!/bin/bash

# Script de desarrollo para Laburando v3
# Uso: ./scripts/dev.sh [comando]

set -e

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Función para mostrar ayuda
show_help() {
    echo -e "${BLUE}🛍️ Laburando v3 - Script de Desarrollo${NC}"
    echo ""
    echo "Uso: ./scripts/dev.sh [comando]"
    echo ""
    echo "Comandos disponibles:"
    echo "  ${GREEN}start${NC}     - Levantar todos los servicios"
    echo "  ${GREEN}stop${NC}      - Parar todos los servicios"
    echo "  ${GREEN}restart${NC}   - Reiniciar todos los servicios"
    echo "  ${GREEN}logs${NC}      - Ver logs de todos los servicios"
    echo "  ${GREEN}test${NC}      - Ejecutar tests"
    echo "  ${GREEN}build${NC}     - Construir imágenes Docker"
    echo "  ${GREEN}clean${NC}     - Limpiar contenedores e imágenes"
    echo "  ${GREEN}status${NC}    - Ver estado de los servicios"
    echo "  ${GREEN}help${NC}      - Mostrar esta ayuda"
}

# Función para verificar si Docker está corriendo
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        echo -e "${RED}❌ Docker no está corriendo. Por favor inicia Docker primero.${NC}"
        exit 1
    fi
}

# Función para verificar si existe .env
check_env() {
    if [ ! -f .env ]; then
        echo -e "${YELLOW}⚠️  Archivo .env no encontrado.${NC}"
        echo "Creando archivo .env de ejemplo..."
        echo "GEMINI_API_KEY=tu_api_key_de_gemini_aqui" > .env
        echo -e "${GREEN}✅ Archivo .env creado. Por favor edita con tu API key real.${NC}"
    fi
}

# Comandos principales
case "${1:-help}" in
    "start")
        echo -e "${BLUE}🚀 Iniciando servicios...${NC}"
        check_docker
        check_env
        docker-compose up -d
        echo -e "${GREEN}✅ Servicios iniciados.${NC}"
        echo "API: http://localhost:8000"
        echo "Chat: http://localhost:8001"
        echo "Para ver logs: ./scripts/dev.sh logs"
        ;;
    
    "stop")
        echo -e "${YELLOW}🛑 Parando servicios...${NC}"
        check_docker
        docker-compose down
        echo -e "${GREEN}✅ Servicios parados.${NC}"
        ;;
    
    "restart")
        echo -e "${BLUE}🔄 Reiniciando servicios...${NC}"
        check_docker
        docker-compose down
        docker-compose up -d
        echo -e "${GREEN}✅ Servicios reiniciados.${NC}"
        ;;
    
    "logs")
        echo -e "${BLUE}📋 Mostrando logs...${NC}"
        check_docker
        docker-compose logs -f
        ;;
    
    "test")
        echo -e "${BLUE}🧪 Ejecutando tests...${NC}"
        if [ -d "venv" ]; then
            source venv/bin/activate
        fi
        python -m pytest tests/ -v
        echo -e "${GREEN}✅ Tests completados.${NC}"
        ;;
    
    "build")
        echo -e "${BLUE}🔨 Construyendo imágenes Docker...${NC}"
        check_docker
        docker-compose build
        echo -e "${GREEN}✅ Imágenes construidas.${NC}"
        ;;
    
    "clean")
        echo -e "${YELLOW}🧹 Limpiando contenedores e imágenes...${NC}"
        check_docker
        docker-compose down --rmi all --volumes --remove-orphans
        docker system prune -f
        echo -e "${GREEN}✅ Limpieza completada.${NC}"
        ;;
    
    "status")
        echo -e "${BLUE}📊 Estado de los servicios:${NC}"
        check_docker
        docker-compose ps
        echo ""
        echo -e "${BLUE}🔍 Verificando endpoints:${NC}"
        if curl -s http://localhost:8000/products > /dev/null; then
            echo -e "${GREEN}✅ API (puerto 8000): OK${NC}"
        else
            echo -e "${RED}❌ API (puerto 8000): No disponible${NC}"
        fi
        
        if curl -s http://localhost:8001/health > /dev/null 2>&1; then
            echo -e "${GREEN}✅ Chat (puerto 8001): OK${NC}"
        else
            echo -e "${YELLOW}⚠️  Chat (puerto 8001): No disponible${NC}"
        fi
        ;;
    
    "help"|*)
        show_help
        ;;
esac
