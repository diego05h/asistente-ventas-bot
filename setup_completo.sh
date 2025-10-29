#!/bin/bash
# Script de configuración completa para el Asistente Virtual 3CB v2.8
# Incluye: Docker, n8n, y configuración de webhook

echo "🚀 Configuración del Asistente Virtual 3CB v2.8"
echo "=============================================="

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Función para imprimir con colores
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[OK]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Verificar Docker
check_docker() {
    print_status "Verificando Docker..."
    if command -v docker &> /dev/null; then
        print_success "Docker está instalado"
        docker --version
    else
        print_error "Docker no está instalado. Instalando..."
        # Ubuntu/Debian
        if command -v apt-get &> /dev/null; then
            sudo apt-get update
            sudo apt-get install -y docker.io docker-compose
            sudo systemctl start docker
            sudo systemctl enable docker
            sudo usermod -aG docker $USER
        # CentOS/RHEL
        elif command -v yum &> /dev/null; then
            sudo yum install -y docker docker-compose
            sudo systemctl start docker
            sudo systemctl enable docker
        else
            print_error "No se pudo instalar Docker automáticamente"
            print_status "Por favor instala Docker manualmente desde: https://docs.docker.com/get-docker/"
            exit 1
        fi
    fi
}

# Verificar Docker Compose
check_docker_compose() {
    print_status "Verificando Docker Compose..."
    if command -v docker-compose &> /dev/null; then
        print_success "Docker Compose está instalado"
        docker-compose --version
    else
        print_error "Docker Compose no está instalado"
        print_status "Instalando Docker Compose..."
        sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
        sudo chmod +x /usr/local/bin/docker-compose
    fi
}

# Iniciar servicios de Docker
start_docker_services() {
    print_status "Iniciando servicios Docker (n8n, PostgreSQL, Redis)..."
    
    # Crear network si no existe
    if ! docker network ls | grep -q "proyecto_final_completo_chatbot_network"; then
        docker network create proyecto_final_completo_chatbot_network
    fi
    
    # Iniciar servicios
    docker-compose up -d
    
    if [ $? -eq 0 ]; then
        print_success "Servicios Docker iniciados correctamente"
        print_status "n8n disponible en: http://localhost:5678"
        print_status "Usuario: admin, Password: password123"
    else
        print_error "Error al iniciar servicios Docker"
        return 1
    fi
}

# Verificar que los servicios estén corriendo
check_services() {
    print_status "Verificando estado de los servicios..."
    
    # Esperar a que n8n esté listo
    print_status "Esperando a que n8n esté listo..."
    for i in {1..30}; do
        if curl -s http://localhost:5678/healthz &> /dev/null; then
            print_success "n8n está listo"
            break
        fi
        if [ $i -eq 30 ]; then
            print_error "n8n no responde después de 30 segundos"
            return 1
        fi
        sleep 2
    done
    
    # Verificar PostgreSQL
    if docker ps | grep -q "chatbot_db"; then
        print_success "PostgreSQL está corriendo"
    else
        print_error "PostgreSQL no está corriendo"
    fi
    
    # Verificar Redis
    if docker ps | grep -q "chatbot_redis"; then
        print_success "Redis está corriendo"
    else
        print_error "Redis no está corriendo"
    fi
}

# Crear workflow básico en n8n
setup_n8n_workflow() {
    print_status "Configurando workflow básico en n8n..."
    
    # Datos del webhook
    WEBHOOK_URL="http://localhost:5678/webhook/chatbot-lead"
    
    # Crear workflow JSON para n8n
    cat > /tmp/chatbot_workflow.json << 'EOF'
{
  "name": "ChatBot Lead Handler",
  "nodes": [
    {
      "parameters": {
        "path": "chatbot-lead",
        "options": {}
      },
      "id": "webhook-node",
      "name": "Webhook",
      "type": "n8n-nodes-base.webhook",
      "typeVersion": 1,
      "position": [240, 300],
      "webhookId": "chatbot-lead-webhook"
    },
    {
      "parameters": {
        "toEmail": "{{$json.email}}",
        "subject": "Nuevo Lead - Asistente Virtual 3CB",
        "emailBody": "Nuevo lead recibido:\n\nNombre: {{$json.nombre}}\nEmail: {{$json.email}}\nSesión: {{$json.session_id}}\nTimestamp: {{$json.timestamp}}\n\nSaludos,\nSistema 3CB",
        "options": {
          "allowUnauthorizedCerts": true
        }
      },
      "id": "email-node",
      "name": "Send Email",
      "type": "n8n-nodes-base.emailSend",
      "typeVersion": 1,
      "position": [460, 300],
      "credentials": {
        "smtp": {
          "id": "smtp-credentials",
          "name": "SMTP Credentials"
        }
      }
    }
  ],
  "connections": {
    "Webhook": {
      "main": [
        [
          {
            "node": "Send Email",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  },
  "active": true,
  "settings": {}
}
EOF

    print_status "Para configurar n8n manualmente:"
    print_status "1. Abre http://localhost:5678 en tu navegador"
    print_status "2. Login: admin / password123"
    print_status "3. Crear nuevo workflow"
    print_status "4. Añadir nodo 'Webhook' con path: chatbot-lead"
    print_status "5. Conectar con nodo 'Email' para enviar notificaciones"
    print_status "6. Activar el workflow"
    print_status "7. El webhook estará disponible en: $WEBHOOK_URL"
}

# Verificar Python y dependencias
setup_python() {
    print_status "Verificando Python y dependencias..."
    
    # Verificar Python
    if command -v python3 &> /dev/null; then
        print_success "Python 3 encontrado"
        python3 --version
    else
        print_error "Python 3 no está instalado"
        exit 1
    fi
    
    # Instalar dependencias Python
    if [ -f "requirements.txt" ]; then
        print_status "Instalando dependencias Python..."
        pip3 install -r requirements.txt
        if [ $? -eq 0 ]; then
            print_success "Dependencias Python instaladas"
        else
            print_error "Error instalando dependencias Python"
        fi
    else
        print_warning "requirements.txt no encontrado"
    fi
}

# Verificar Ollama
setup_ollama() {
    print_status "Verificando Ollama..."
    
    if command -v ollama &> /dev/null; then
        print_success "Ollama está instalado"
        ollama --version
    else
        print_error "Ollama no está instalado"
        print_status "Instalando Ollama..."
        curl -fsSL https://ollama.ai/install.sh | sh
        if [ $? -eq 0 ]; then
            print_success "Ollama instalado correctamente"
        else
            print_error "Error instalando Ollama"
            return 1
        fi
    fi
    
    # Verificar si el servicio está corriendo
    if pgrep -f "ollama serve" > /dev/null; then
        print_success "Ollama está corriendo"
    else
        print_status "Iniciando Ollama..."
        ollama serve &
        sleep 3
        if pgrep -f "ollama serve" > /dev/null; then
            print_success "Ollama iniciado correctamente"
        else
            print_error "Error iniciando Ollama"
            return 1
        fi
    fi
    
    # Verificar modelo
    if ollama list | grep -q "llama3.2:3b"; then
        print_success "Modelo llama3.2:3b está disponible"
    else
        print_status "Descargando modelo llama3.2:3b..."
        ollama pull llama3.2:3b
        if [ $? -eq 0 ]; then
            print_success "Modelo descargado correctamente"
        else
            print_error "Error descargando modelo"
            return 1
        fi
    fi
}

# Crear script de inicio
create_startup_script() {
    print_status "Creando script de inicio..."
    
    cat > start_chatbot.sh << 'EOF'
#!/bin/bash
echo "🚀 Iniciando Asistente Virtual 3CB..."
echo "===================================="

# Verificar Docker
if command -v docker &> /dev/null; then
    echo "Iniciando servicios Docker..."
    docker-compose up -d
    sleep 5
else
    echo "⚠️ Docker no está disponible, saltando servicios..."
fi

# Verificar Ollama
if command -v ollama &> /dev/null; then
    if ! pgrep -f "ollama serve" > /dev/null; then
        echo "Iniciando Ollama..."
        ollama serve &
        sleep 3
    fi
else
    echo "⚠️ Ollama no está disponible"
fi

# Iniciar aplicación Python
echo "Iniciando aplicación Python..."
python3 app.py
EOF

    chmod +x start_chatbot.sh
    print_success "Script de inicio creado: ./start_chatbot.sh"
}

# Crear script de pruebas
create_test_script() {
    print_status "Creando scripts de prueba..."
    
    cat > test_complete.sh << 'EOF'
#!/bin/bash
echo "🧪 Ejecutando pruebas completas..."
echo "================================="

echo "🔍 Prueba 1: Verificando conectividad..."
curl -s http://localhost:5000/health | jq '.'

echo ""
echo "🔍 Prueba 2: Test de sistema completo..."
python3 test_sistema_completo.py

echo ""
echo "🔍 Prueba 3: Test de leads..."
python3 test_leads_completo.py

echo ""
echo "🔍 Prueba 4: Test manual del webhook..."
curl -X POST http://localhost:5678/webhook/chatbot-lead \
  -H "Content-Type: application/json" \
  -d '{"nombre":"Test User","email":"test@example.com","session_id":"test"}'
EOF

    chmod +x test_complete.sh
    print_success "Script de pruebas creado: ./test_complete.sh"
}

# Función principal
main() {
    echo ""
    print_status "Iniciando configuración completa..."
    echo ""
    
    # Verificar que estamos en el directorio correcto
    if [ ! -f "app.py" ]; then
        print_error "app.py no encontrado. Asegúrate de estar en el directorio del proyecto."
        exit 1
    fi
    
    # Ejecutar configuraciones
    check_docker
    echo ""
    
    check_docker_compose
    echo ""
    
    start_docker_services
    echo ""
    
    check_services
    echo ""
    
    setup_n8n_workflow
    echo ""
    
    setup_python
    echo ""
    
    setup_ollama
    echo ""
    
    create_startup_script
    echo ""
    
    create_test_script
    echo ""
    
    # Resumen final
    echo "=============================================="
    print_success "🎉 CONFIGURACIÓN COMPLETADA"
    echo "=============================================="
    echo ""
    echo "🚀 Para iniciar el sistema:"
    echo "   ./start_chatbot.sh"
    echo "   o"
    echo "   python3 app.py"
    echo ""
    echo "🌐 URLs importantes:"
    echo "   - Chatbot: http://localhost:5000"
    echo "   - n8n Admin: http://localhost:5678 (admin/password123)"
    echo ""
    echo "🔧 Para probar el sistema:"
    echo "   ./test_complete.sh"
    echo ""
    echo "📋 Próximos pasos:"
    echo "   1. Configurar SMTP en n8n para emails automáticos"
    echo "   2. Abrir http://localhost:5000 en tu navegador"
    echo "   3. Enviar mensaje con tu nombre y email"
    echo "   4. Verificar que el lead se envíe al webhook"
    echo ""
    print_success "¡Sistema listo para usar! 🎉"
}

# Ejecutar función principal
main "$@"