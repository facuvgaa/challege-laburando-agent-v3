# 🚀 Guía de Deployment - Laburando v3

Esta guía explica cómo configurar y ejecutar el deployment automático de Laburando v3.

## 📋 Requisitos Previos

### En el servidor:
- Docker y Docker Compose instalados
- Git configurado
- Usuario con permisos de Docker
- SSH configurado

### En GitHub:
- Repositorio configurado
- Secrets configurados (opcional para deployment automático)

## 🔧 Configuración del Servidor

### 1. Preparar el servidor

```bash
# Instalar Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Instalar Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Agregar usuario al grupo docker
sudo usermod -aG docker $USER
```

### 2. Clonar el proyecto

```bash
# Crear directorio del proyecto
sudo mkdir -p /opt/laburando-v3
sudo chown $USER:$USER /opt/laburando-v3

# Clonar repositorio
cd /opt
git clone https://github.com/facuvgaa/challege-laburando-agent-v3.git laburando-v3
cd laburando-v3
```

### 3. Configurar variables de entorno

```bash
# Crear archivo .env
echo "GEMINI_API_KEY=tu_api_key_de_gemini_aqui" > .env
```

### 4. Configurar SSH (para deployment automático)

```bash
# Generar clave SSH si no existe
ssh-keygen -t rsa -b 4096 -C "deploy@laburando-v3"

# Agregar clave pública al servidor
cat ~/.ssh/id_rsa.pub >> ~/.ssh/authorized_keys

# Copiar clave privada para GitHub Secrets
cat ~/.ssh/id_rsa
```

## 🔑 Configuración de GitHub Secrets

Para habilitar deployment automático, configura estos secrets en GitHub:

1. Ve a tu repositorio en GitHub
2. Settings → Secrets and variables → Actions
3. Agrega estos secrets:

```
SERVER_HOST=tu-servidor.com
SERVER_USER=tu-usuario
SSH_PRIVATE_KEY=tu-clave-privada-ssh
```

## 🚀 Deployment

### Deployment Automático

El deployment automático se ejecuta cuando:
- Se hace push a la rama `main`
- Se ejecuta manualmente desde GitHub Actions

**Nota**: Si no tienes secrets configurados, el deployment se saltará automáticamente.

### Deployment Manual

#### Usando el script de deployment:

```bash
# Deployment normal
./scripts/deploy.sh deploy

# Solo health check
./scripts/deploy.sh health

# Crear backup
./scripts/deploy.sh backup

# Rollback
./scripts/deploy.sh rollback
```

#### Usando Docker Compose directamente:

```bash
# Levantar servicios
docker-compose up -d

# Ver logs
docker-compose logs -f

# Parar servicios
docker-compose down

# Reconstruir y levantar
docker-compose up --build -d
```

## 📊 Monitoreo

### Verificar estado de servicios:

```bash
# Estado de contenedores
docker-compose ps

# Logs en tiempo real
docker-compose logs -f

# Logs de servicio específico
docker-compose logs -f api
docker-compose logs -f chat
docker-compose logs -f whatsapp
```

### Health checks:

```bash
# API
curl http://localhost:8000/products

# Chat Service
curl http://localhost:8001/docs

# Verificar que WhatsApp esté conectado
docker-compose logs whatsapp | grep "QR"
```

## 🔄 Rollback

Si algo sale mal, puedes hacer rollback:

```bash
# Rollback automático
./scripts/deploy.sh rollback

# O manualmente
docker-compose down
git checkout HEAD~1  # Volver al commit anterior
docker-compose up -d
```

## 🛠️ Troubleshooting

### Problemas comunes:

#### 1. Puerto ocupado
```bash
# Ver qué está usando el puerto
sudo netstat -tulpn | grep :8000

# Matar proceso
sudo kill -9 PID
```

#### 2. Permisos de Docker
```bash
# Agregar usuario al grupo docker
sudo usermod -aG docker $USER
# Reiniciar sesión
```

#### 3. Base de datos corrupta
```bash
# Recrear base de datos
rm data/productos.db
python scripts/setup_test_db.py
```

#### 4. WhatsApp no conecta
```bash
# Limpiar sesión de WhatsApp
rm -rf whatsapp/session/*
docker-compose restart whatsapp
```

### Logs importantes:

```bash
# Ver todos los logs
docker-compose logs

# Logs de error
docker-compose logs | grep -i error

# Logs de WhatsApp
docker-compose logs whatsapp | grep -i qr
```

## 📁 Estructura de Deployment

```
/opt/laburando-v3/
├── api/                    # API Service
├── agent/                  # Chat Service
├── whatsapp/              # WhatsApp Bot
├── data/                  # Base de datos
├── scripts/               # Scripts de deployment
├── docker-compose.yml     # Orquestación
├── .env                   # Variables de entorno
└── .github/workflows/     # CI/CD
```

## 🔒 Seguridad

### Recomendaciones:

1. **Firewall**: Configura firewall para solo permitir puertos necesarios
2. **SSL**: Usa un proxy reverso (nginx) con SSL
3. **Backups**: Configura backups automáticos de la base de datos
4. **Updates**: Mantén el sistema actualizado
5. **Monitoring**: Configura alertas de monitoreo

### Configuración de nginx (opcional):

```nginx
server {
    listen 80;
    server_name tu-dominio.com;
    
    location /api/ {
        proxy_pass http://localhost:8000/;
    }
    
    location /chat/ {
        proxy_pass http://localhost:8001/;
    }
}
```

## 📞 Soporte

Si tienes problemas:

1. Revisa los logs: `docker-compose logs`
2. Verifica el estado: `docker-compose ps`
3. Ejecuta health check: `./scripts/deploy.sh health`
4. Revisa la documentación en el README.md

---

**¡Tu bot de WhatsApp está listo para conquistar el mundo del e-commerce!** 🛍️🤖
