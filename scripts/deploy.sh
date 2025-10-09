#!/bin/bash

# Script de deployment para Laburando v3
# Uso: ./scripts/deploy.sh [environment]

set -e

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuración
ENVIRONMENT=${1:-production}
PROJECT_DIR="/opt/laburando-v3"  # Cambiar por la ruta real del servidor
BACKUP_DIR="/opt/backups/laburando-v3"

echo -e "${BLUE}🚀 Iniciando deployment de Laburando v3${NC}"
echo -e "${BLUE}Environment: ${ENVIRONMENT}${NC}"
echo -e "${BLUE}Project directory: ${PROJECT_DIR}${NC}"

# Función para crear backup
create_backup() {
    echo -e "${YELLOW}📦 Creando backup...${NC}"
    mkdir -p $BACKUP_DIR
    BACKUP_NAME="backup-$(date +%Y%m%d-%H%M%S)"
    
    if [ -d "$PROJECT_DIR" ]; then
        cp -r $PROJECT_DIR $BACKUP_DIR/$BACKUP_NAME
        echo -e "${GREEN}✅ Backup creado: $BACKUP_DIR/$BACKUP_NAME${NC}"
    else
        echo -e "${YELLOW}⚠️ No hay directorio anterior para hacer backup${NC}"
    fi
}

# Función para verificar servicios
check_services() {
    echo -e "${BLUE}🔍 Verificando servicios...${NC}"
    
    # Verificar que Docker esté corriendo
    if ! docker info > /dev/null 2>&1; then
        echo -e "${RED}❌ Docker no está corriendo${NC}"
        exit 1
    fi
    
    # Verificar que Docker Compose esté disponible
    if ! docker compose version > /dev/null 2>&1; then
        echo -e "${RED}❌ Docker Compose no está disponible${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✅ Servicios verificados${NC}"
}

# Función para verificar base de datos
check_database() {
    echo -e "${BLUE}🗄️ Verificando base de datos...${NC}"
    
    # Crear directorio data si no existe
    mkdir -p $PROJECT_DIR/data
    
    # Verificar si la base de datos existe
    if [ ! -f "$PROJECT_DIR/data/productos.db" ]; then
        echo -e "${YELLOW}⚠️ Base de datos no encontrada, será creada${NC}"
        return 1
    else
        echo -e "${GREEN}✅ Base de datos encontrada${NC}"
        return 0
    fi
}

# Función para inicializar base de datos
init_database() {
    echo -e "${BLUE}🗄️ Inicializando base de datos...${NC}"
    
    # Ir al directorio del proyecto
    cd $PROJECT_DIR
    
    # Verificar si Python está disponible
    if ! python3 --version > /dev/null 2>&1; then
        echo -e "${RED}❌ Python3 no está disponible${NC}"
        exit 1
    fi
    
    # Verificar si pandas está instalado
    if ! python3 -c "import pandas" > /dev/null 2>&1; then
        echo -e "${YELLOW}📦 Instalando dependencias de Python...${NC}"
        pip3 install pandas openpyxl
    fi
    
    # Crear base de datos con datos de prueba
    echo -e "${YELLOW}📊 Creando base de datos con datos de prueba...${NC}"
    python3 scripts/setup_test_db.py
    
    # Si existe el archivo Excel, cargar datos reales
    if [ -f "db/products.xlsx" ]; then
        echo -e "${YELLOW}📊 Cargando datos desde Excel...${NC}"
        cd db
        python3 carga_carrito.py
        python3 carga_db.py
        cd ..
        echo -e "${GREEN}✅ Base de datos inicializada con datos reales${NC}"
    else
        echo -e "${GREEN}✅ Base de datos inicializada con datos de prueba${NC}"
    fi
}

# Función para deployment
deploy() {
    echo -e "${BLUE}🔄 Iniciando deployment...${NC}"
    
    # Ir al directorio del proyecto
    cd $PROJECT_DIR
    
    # Pull latest changes
    echo -e "${YELLOW}📥 Descargando cambios...${NC}"
    git pull origin main
    
    # Verificar que existe docker-compose.yml
    if [ ! -f "docker-compose.yml" ]; then
        echo -e "${RED}❌ docker-compose.yml no encontrado${NC}"
        exit 1
    fi
    
    # Verificar e inicializar base de datos si es necesario
    if ! check_database; then
        init_database
    fi
    
    # Parar contenedores existentes
    echo -e "${YELLOW}🛑 Parando contenedores existentes...${NC}"
    docker compose down || echo "No hay contenedores corriendo"
    
    # Construir y levantar nuevos contenedores
    echo -e "${YELLOW}🔨 Construyendo y levantando contenedores...${NC}"
    docker compose up --build -d
    
    # Limpiar imágenes antiguas
    echo -e "${YELLOW}🧹 Limpiando imágenes antiguas...${NC}"
    docker image prune -f
    
    echo -e "${GREEN}✅ Deployment completado${NC}"
}

# Función para health check
health_check() {
    echo -e "${BLUE}🏥 Ejecutando health check...${NC}"
    
    # Esperar a que los servicios estén listos
    sleep 30
    
    # Verificar base de datos
    if [ -f "$PROJECT_DIR/data/productos.db" ]; then
        echo -e "${GREEN}✅ Base de datos: OK${NC}"
    else
        echo -e "${RED}❌ Base de datos: No encontrada${NC}"
        return 1
    fi
    
    # Verificar API
    if curl -f http://localhost:8000/products > /dev/null 2>&1; then
        echo -e "${GREEN}✅ API (puerto 8000): OK${NC}"
    else
        echo -e "${RED}❌ API (puerto 8000): No disponible${NC}"
        return 1
    fi
    
    # Verificar Chat Service
    if curl -f http://localhost:8001/docs > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Chat Service (puerto 8001): OK${NC}"
    else
        echo -e "${YELLOW}⚠️ Chat Service (puerto 8001): No disponible${NC}"
    fi
    
    # Verificar contenedores
    echo -e "${BLUE}📊 Estado de contenedores:${NC}"
    docker compose ps
    
    echo -e "${GREEN}✅ Health check completado${NC}"
}

# Función para rollback
rollback() {
    echo -e "${YELLOW}🔄 Ejecutando rollback...${NC}"
    
    # Parar contenedores actuales
    cd $PROJECT_DIR
    docker compose down
    
    # Buscar el último backup
    LATEST_BACKUP=$(ls -t $BACKUP_DIR | head -n1)
    
    if [ -z "$LATEST_BACKUP" ]; then
        echo -e "${RED}❌ No hay backups disponibles${NC}"
        exit 1
    fi
    
    echo -e "${YELLOW}📦 Restaurando desde backup: $LATEST_BACKUP${NC}"
    
    # Restaurar backup
    rm -rf $PROJECT_DIR
    cp -r $BACKUP_DIR/$LATEST_BACKUP $PROJECT_DIR
    
    # Levantar servicios
    cd $PROJECT_DIR
    docker compose up -d
    
    echo -e "${GREEN}✅ Rollback completado${NC}"
}

# Función para mostrar ayuda
show_help() {
    echo -e "${BLUE}🛍️ Laburando v3 - Script de Deployment${NC}"
    echo ""
    echo "Uso: ./scripts/deploy.sh [comando]"
    echo ""
    echo "Comandos disponibles:"
    echo "  ${GREEN}deploy${NC}     - Deploy normal (default)"
    echo "  ${GREEN}rollback${NC}   - Rollback al último backup"
    echo "  ${GREEN}health${NC}     - Solo health check"
    echo "  ${GREEN}backup${NC}     - Solo crear backup"
    echo "  ${GREEN}init-db${NC}    - Solo inicializar base de datos"
    echo "  ${GREEN}help${NC}       - Mostrar esta ayuda"
    echo ""
    echo "Variables de entorno:"
    echo "  PROJECT_DIR: Directorio del proyecto (default: /opt/laburando-v3)"
    echo "  BACKUP_DIR: Directorio de backups (default: /opt/backups/laburando-v3)"
}

# Función principal
main() {
    case "${1:-deploy}" in
        "deploy")
            check_services
            create_backup
            deploy
            health_check
            ;;
        "rollback")
            rollback
            health_check
            ;;
        "health")
            health_check
            ;;
        "backup")
            create_backup
            ;;
        "init-db")
            check_services
            init_database
            echo -e "${GREEN}✅ Base de datos inicializada${NC}"
            ;;
        "help"|*)
            show_help
            ;;
    esac
}

# Ejecutar función principal
main "$@"
