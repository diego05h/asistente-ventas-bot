#!/bin/bash

# =============================================================================
# INSTALADOR AUTOMÁTICO - ASISTENTE VIRTUAL 3CB v2.0
# Script para instalación completa en sistemas Linux/Ubuntu
# =============================================================================

set -e  # Salir en cualquier error

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Funciones auxiliares
print_header() {
    echo -e "${BLUE}"
    echo "============================================================================"
    echo "🤖 ASISTENTE VIRTUAL 3CB v2.0 - INSTALADOR AUTOMÁTICO"
    echo "============================================================================"
    echo -e "${NC}"
}

print_step() {
    echo -e "${YELLOW}[$(date +%H:%M:%S)] $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# Verificar requisitos del sistema
check_requirements() {
    print_step "Verificando requisitos del sistema..."
    
    # Verificar RAM
    memory_gb=$(free -g | awk '/^Mem:/{print $2}')
    if [ $memory_gb -lt 8 ]; then
        print_warning "Advertencia: Se recomienda mínimo 8GB de RAM (detectados ${memory_gb}GB)"
        read -p "¿Continuar de todos modos? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    else
        print_success "RAM suficiente: ${memory_gb}GB"
    fi
    
    # Verificar espacio en disco
    space_gb=$(df -BG . | awk 'NR==2{print $4}' | sed 's/G//')
    if [ $space_gb -lt 10 ]; then
        print_error "Espacio insuficiente. Se requieren al menos 10GB disponibles"
        exit 1
    else
        print_success "Espacio en disco suficiente: ${space_gb}GB"
    fi
}

# Instalar Docker
install_docker() {
    print_step "Instalando Docker..."
    
    if command -v docker &> /dev/null; then
        print_success "Docker ya está instalado"
        return
    fi
    
    # Instalar Docker
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    
    # Añadir usuario al grupo docker
    sudo usermod -aG docker $USER
    
    # Habilitar servicio
    sudo systemctl enable docker
    sudo systemctl start docker
    
    print_success "Docker instalado correctamente"
}

# Instalar Docker Compose
install_docker_compose() {
    print_step "Instalando Docker Compose..."
    
    if command -v docker-compose &> /dev/null; then
        print_success "Docker Compose ya está instalado"
        return
    fi
    
    # Instalar Docker Compose
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
    
    print_success "Docker Compose instalado correctamente"
}

# Instalar Ollama
install_ollama() {
    print_step "Instalando Ollama..."
    
    if command -v ollama &> /dev/null; then
        print_success "Ollama ya está instalado"
    else
        curl -fsSL https://ollama.ai/install.sh | sh
        print_success "Ollama instalado correctamente"
    fi
    
    # Iniciar servicio Ollama
    sudo systemctl enable ollama
    sudo systemctl start ollama
    
    print_step "Descargando modelos de IA (esto puede tomar 10-15 minutos)..."
    ollama pull llama3.2:3b
    ollama pull llama3.2:1b
    
    print_success "Modelos de IA descargados"
}

# Configurar Python
setup_python() {
    print_step "Configurando entorno Python..."
    
    # Instalar Python 3 y pip
    sudo apt update
    sudo apt install -y python3 python3-pip python3-venv git curl
    
    # Crear entorno virtual
    python3 -m venv venv_3cb
    source venv_3cb/bin/activate
    
    # Instalar dependencias
    pip install --upgrade pip
    pip install -r requirements.txt
    
    print_success "Entorno Python configurado"
}

# Crear estructura de directorios
setup_directories() {
    print_step "Creando estructura de directorios..."
    
    mkdir -p logs
    mkdir -p data/backups
    mkdir -p config
    
    print_success "Estructura de directorios creada"
}

# Configurar variables de entorno
setup_environment() {
    print_step "Configurando variables de entorno..."
    
    cat > .env << 'EOF'
# Configuración Asistente Virtual 3CB v2.0

# Flask
FLASK_ENV=development
SECRET_KEY=3cb-chatbot-super-secret-2024-production-ready

# Ollama
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
OLLAMA_EMBEDDING_MODEL=llama3.2:1b

# n8n
N8N_HOST=localhost
N8N_PORT=5678
N8N_BASIC_AUTH_USER=admin
N8N_BASIC_AUTH_PASSWORD=3cb_password_2024

# Base de datos
DATABASE_URL=postgresql://chatbot_user:3cb_password_2024@localhost:5432/chatbot_db

# Redis
REDIS_URL=redis://localhost:6379
EOF
    
    print_success "Variables de entorno configuradas"
}

# Iniciar servicios
start_services() {
    print_step "Iniciando servicios Docker..."
    
    # Iniciar servicios en background
    docker-compose up -d
    
    # Esperar a que estén listos
    print_step "Esperando a que los servicios estén listos..."
    sleep 30
    
    # Verificar servicios
    check_services
}

# Verificar servicios
check_services() {
    print_step "Verificando servicios..."
    
    services=("n8n" "postgres" "redis")
    
    for service in "${services[@]}"; do
        if docker-compose ps | grep -q "$service.*Up"; then
            print_success "$service: ✅ Activo"
        else
            print_error "$service: ❌ No activo"
        fi
    done
    
    # Verificar Ollama
    if curl -s http://localhost:11434/api/tags > /dev/null; then
        print_success "Ollama: ✅ Activo"
    else
        print_warning "Ollama: ⚠️ Puede necesitar más tiempo para iniciar"
    fi
    
    # Verificar Flask app
    if curl -s http://localhost:5000/health > /dev/null; then
        print_success "Aplicación Flask: ✅ Activo"
    else
        print_warning "Aplicación Flask: ⚠️ Debe iniciarse manualmente con 'python app.py'"
    fi
}

# Mostrar información final
show_final_info() {
    print_header "INSTALACIÓN COMPLETADA"
    
    echo -e "${GREEN}🎉 ¡Asistente Virtual 3CB instalado exitosamente!${NC}"
    echo ""
    echo "📋 INFORMACIÓN DE ACCESO:"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo -e "🌐 Interfaz Web:     ${BLUE}http://localhost:5000${NC}"
    echo -e "⚙️  n8n Workflow:    ${BLUE}http://localhost:5678${NC}"
    echo -e "🤖 Ollama API:       ${BLUE}http://localhost:11434${NC}"
    echo -e "🗄️  PostgreSQL:      ${BLUE}localhost:5432${NC}"
    echo -e "⚡ Redis:            ${BLUE}localhost:6379${NC}"
    echo ""
    echo "🔑 CREDENCIALES:"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo -e "📧 n8n Admin:        ${YELLOW}admin / 3cb_password_2024${NC}"
    echo -e "🗄️  PostgreSQL:      ${YELLOW}chatbot_user / 3cb_password_2024${NC}"
    echo ""
    echo "🚀 COMANDOS ÚTILES:"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo -e "▶️  Iniciar app:      ${CYAN}source venv_3cb/bin/activate && python app.py${NC}"
    echo -e "🔄 Reiniciar servicios: ${CYAN}docker-compose restart${NC}"
    echo -e "📊 Ver logs:         ${CYAN}docker-compose logs -f${NC}"
    echo -e "🎬 Ejecutar demo:     ${CYAN}python demo_script.py${NC}"
    echo -e "🛑 Detener servicios: ${CYAN}docker-compose down${NC}"
    echo ""
    echo "📚 DOCUMENTACIÓN:"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo -e "📖 README:           ${BLUE}./README.md${NC}"
    echo -e "📘 Docs Completas:   ${BLUE}./DOCUMENTACION_COMPLETA.md${NC}"
    echo -e "🎬 Scripts Demo:     ${BLUE}./demo_script.py${NC}"
    echo ""
    echo -e "${GREEN}✅ ¡Listo para usar! El asistente virtual está completamente configurado.${NC}"
}

# Menú principal
show_menu() {
    echo ""
    echo "🎯 SELECCIONA OPCIÓN DE INSTALACIÓN:"
    echo "1. Instalación completa (recomendado)"
    echo "2. Solo verificación de requisitos"
    echo "3. Instalar solo servicios Docker"
    echo "4. Configurar solo Python"
    echo "5. Verificar servicios existentes"
    echo "6. Mostrar información de acceso"
    echo "7. Salir"
    echo ""
    read -p "Opción (1-7): " choice
    
    case $choice in
        1)
            main_installation
            ;;
        2)
            check_requirements
            ;;
        3)
            install_docker
            install_docker_compose
            start_services
            ;;
        4)
            setup_python
            ;;
        5)
            check_services
            ;;
        6)
            show_final_info
            ;;
        7)
            echo "👋 ¡Hasta luego!"
            exit 0
            ;;
        *)
            print_error "Opción inválida"
            show_menu
            ;;
    esac
}

# Instalación principal
main_installation() {
    print_header "INICIANDO INSTALACIÓN COMPLETA"
    
    check_requirements
    install_docker
    install_docker_compose
    install_ollama
    setup_python
    setup_directories
    setup_environment
    start_services
    
    show_final_info
}

# Función principal
main() {
    print_header
    
    # Verificar que estamos en el directorio correcto
    if [ ! -f "app.py" ] || [ ! -f "docker-compose.yml" ]; then
        print_error "Este script debe ejecutarse desde el directorio raíz del proyecto"
        print_error "Asegúrate de estar en la carpeta 'proyecto_completo'"
        exit 1
    fi
    
    show_menu
}

# Ejecutar
main "$@"
