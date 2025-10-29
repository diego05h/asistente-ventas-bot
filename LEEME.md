# 🚀 Asistente Virtual 3CB - Proyecto Completo v2.0

## ✨ Nuevas Funcionalidades Implementadas (Semanas 5-6)

### 🧠 **Memoria de Conversación**
- ✅ Sistema completo de contexto y memoria
- ✅ Recordar últimos 10 intercambios por sesión
- ✅ Personalización de respuestas basada en historial
- ✅ Gestión inteligente de sesiones de usuario

### 🌍 **Soporte Multi-idioma** 
- ✅ Detección automática de idioma (ES, EN, FR, PT)
- ✅ Traducción inteligente con Argos Translate
- ✅ Interfaz adaptativa por idioma
- ✅ Respuestas contextuales en idioma del usuario

### 🎨 **Branding Corporativo Avanzado**
- ✅ Interfaz personalizada con colores 3CB
- ✅ Logo integrado y diseño profesional
- ✅ Responsive design para móviles
- ✅ Animaciones y UX pulida

### 📊 **Automatización Mejorada**
- ✅ Captura inteligente de leads con IA
- ✅ Extracción automática de datos de contacto
- ✅ Integración completa con n8n
- ✅ Notificaciones automáticas por email

### 📚 **Documentación Completa**
- ✅ Manual de instalación paso a paso
- ✅ Documentación técnica detallada
- ✅ Scripts de demo para presentaciones
- ✅ Guías de troubleshooting

---

## ⚡ Instalación Rápida

```bash
# Opción 1: Instalación automática
chmod +x install.sh
./install.sh

# Opción 2: Instalación manual
docker-compose up -d
ollama pull llama3.2:3b
pip install -r requirements.txt
python app.py
```

## 🌐 Acceso

- **🌐 Web**: http://localhost:5000
- **⚙️ n8n**: http://localhost:5678
- **🤖 Ollama**: http://localhost:11434

---

## 🎬 Demo Completo

```bash
# Ejecutar demo interactivo
python demo_script.py

# Demo automático de todas las funcionalidades
python demo_script.py
# Seleccionar opción 1 para demo completo
```

---

## 📋 Funcionalidades Destacadas

### Para Administradores
- 🔧 **Configuración fácil** via variables de entorno
- 📊 **Métricas automáticas** en PostgreSQL
- 🔍 **Monitoreo de sistema** con health checks
- 📧 **Gestión de leads** via Google Sheets

### Para Usuarios
- 💬 **Conversación natural** con IA local
- 🧠 **Memoria contextual** de interacciones
- 🌍 **Multi-idioma** automático
- 📱 **Interfaz responsiva** y moderna

### Para Desarrolladores
- 🛠️ **API RESTful** completa
- 🔄 **Integración n8n** lista
- 📦 **Docker ready** para deployment
- 🧪 **Testing scripts** incluidos

---

## 🏗️ Arquitectura

```
Frontend Web → Flask Backend → RAG System → n8n Workflow
     ↓              ↓              ↓            ↓
   HTML/CSS       Python        Ollama      Automation
   JavaScript     LangChain     FAISS       Email/Sheets
```

---

## 📞 Soporte

- **📧 Email**: soporte@3cbsoluciones.com  
- **📱 WhatsApp**: +57 300 0000000
- **📖 Documentación**: `DOCUMENTACION_COMPLETA.md`

---

## 🎯 Casos de Uso

### ✅ **Demo de Ventas**
- Cliente hace preguntas → Bot responde con IA
- Captura nombre y email automáticamente  
- Lead se guarda en Google Sheets
- Email automático al equipo de ventas

### ✅ **Soporte Técnico**
- Memoria de conversaciones anteriores
- Respuestas basadas en FAQ
- Escalamiento a soporte humano

### ✅ **Capacitaciones**
- Demo en vivo para clientes
- Presentación de innovación IA
- Capacitación empresarial

---

## 🔧 Configuración

### Variables de Entorno (.env)
```env
FLASK_ENV=development
SECRET_KEY=tu-clave-secreta
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
```

### Base de Datos
```sql
-- PostgreSQL configurado automáticamente
-- Tablas: conversaciones, leads, configuracion, metricas
```

---

## 🚀 Deployment

### Desarrollo Local
```bash
python app.py  # Puerto 5000
```

### Producción Docker
```bash
docker-compose -f docker-compose.yml up -d
```

### n8n Workflow
- Importar: `automatizacion/Procesamiento Leads Chatbot.json`
- Configurar SMTP y Google Sheets
- Activar workflow

---

**© 2024 3CB Soluciones - Proyecto de Práctica Profesional Completo**  
*Implementación completa de Semanas 1-6 con funcionalidades avanzadas*
