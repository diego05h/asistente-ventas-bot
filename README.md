# Asistente Virtual 3CB - VERSIÓN COMPLETAMENTE CORREGIDA v2.7

## 🚀 Instalación y Configuración

### 1. Prerrequisitos
```bash
# Python 3.8 o superior
python --version

# Instalar Ollama (Windows/Mac/Linux)
curl -fsSL https://ollama.ai/install.sh | sh

# Descargar el modelo requerido
ollama pull llama3.2:3b
```

### 2. Configuración del Proyecto
```bash
# Clonar o extraer el proyecto
cd proyecto_final_completo

# Instalar dependencias Python
pip install -r requirements.txt

# Verificar que Ollama esté funcionando
curl http://localhost:11434/api/tags
```

### 3. Ejecutar la Aplicación
```bash
python app.py
```

La aplicación estará disponible en:
- **Local**: http://localhost:5000
- **Red**: http://[TU_IP]:5000

## ✅ Características Implementadas

### 🔥 Sistema RAG Ultra-Simple
- **Conexión directa con Ollama** (sin dependencias complejas)
- **Fallback inteligente** en caso de problemas de conexión
- **Respuestas contextuales** basadas en el historial de conversación
- **Detección automática de idioma** (Español/Inglés)

### 🌐 Funcionalidades del Chat
- **Interfaz responsive** con diseño profesional
- **Historial de conversación** persistente
- **Limpieza de historial** con un clic
- **Indicadores de escritura** y carga
- **Validación de entrada** (máximo 500 caracteres)
- **Sistema multiidioma** automático

### 🛡️ Gestión de Errores
- **Reintentos automáticos** en caso de fallo de conexión
- **Manejo robusto de errores** en el frontend
- **Logs detallados** en consola para debugging
- **Fallbacks seguros** para todas las operaciones

## 🔧 Endpoints Disponibles

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/` | Interfaz web principal |
| `POST` | `/api/chat` | Envío de mensajes al chat |
| `GET` | `/api/history` | Obtener historial de conversación |
| `POST` | `/api/clear_history` | Limpiar historial actual |
| `GET` | `/api/status` | Estado del sistema RAG |
| `GET` | `/health` | Health check completo |

## 🧪 Prueba del Sistema

### Prueba Básica
1. Ejecuta: `python app.py`
2. Abre tu navegador en: http://localhost:5000
3. Verifica que aparezca: "✅ Sistema RAG disponible"
4. Envía un mensaje: "Hello, my name is Sarah. What services do you offer?"
5. **Resultado esperado**: Respuesta inteligente en inglés por parte de Ollama

### Prueba de Conectividad
```bash
# Verificar estado del sistema
curl http://localhost:5000/health

# Verificar estado del RAG
curl http://localhost:5000/api/status

# Probar endpoint de chat
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello, how are you?"}'
```

## 🔍 Solución de Problemas

### Error: "RAG System: ❌ No disponible"
1. Verificar que Ollama esté ejecutándose:
   ```bash
   ollama serve
   ```
2. Verificar que el modelo esté descargado:
   ```bash
   ollama list
   # Debe mostrar: llama3.2:3b
   ```
3. Verificar conectividad:
   ```bash
   curl http://localhost:11434/api/tags
   ```

### Error: "No se pudo procesar tu mensaje"
1. Verificar logs en la consola donde ejecutas `python app.py`
2. Verificar que el puerto 5000 esté libre
3. Reiniciar la aplicación

### Error: Frontend no carga correctamente
1. Verificar que todos los archivos están en sus ubicaciones:
   ```
   static/
   ├── styles.css
   ├── js/chat.js
   ├── logo.svg
   ├── favicon.ico
   └── sw.js
   ```
2. Limpiar caché del navegador
3. Verificar consola del navegador (F12)

## 📁 Estructura del Proyecto

```
proyecto_final_completo/
├── app.py                    # Aplicación Flask principal
├── requirements.txt          # Dependencias Python
├── conversaciones.json       # Almacenamiento de historial
├── README.md                # Este archivo
├── templates/
│   └── index.html           # Interfaz web
└── static/
    ├── styles.css           # Estilos CSS
    ├── js/
    │   └── chat.js          # Lógica del frontend
    ├── logo.svg             # Logo de 3CB
    ├── favicon.ico          # Ícono de la página
    └── sw.js                # Service Worker
```

## 🏆 Versión 2.7 - Correcciones Implementadas

### ✅ Problemas Solucionados
1. **API Endpoint Corregido**: `/chat` → `/api/chat`
2. **Eliminado endpoint inexistente**: `/api/detect_language`
3. **Manejo correcto del historial**: Formato de datos mejorado
4. **Estructura de archivos limpia**: Sin duplicación
5. **Assets completos**: favicon.ico y sw.js incluidos
6. **JavaScript optimizado**: Sin dependencias innecesarias

### 🚀 Mejoras Adicionales
- **Logs más detallados** para debugging
- **Manejo de errores robusto** en frontend y backend
- **Validaciones mejoradas** de entrada
- **Performance optimizada** con requests directos a Ollama

## 📞 Soporte

Si encuentras algún problema:
1. Revisa la consola de la aplicación (donde ejecutaste `python app.py`)
2. Verifica la consola del navegador (F12)
3. Asegúrate de que Ollama esté funcionando correctamente
4. Verifica que el puerto 5000 esté libre

---

**🎉 ¡El sistema está completamente funcional y listo para usar!**

**Versión**: 2.8 Final (Sistema Completo con Envío de Leads)
**Fecha**: Octubre 2025
**Estado**: ✅ Completamente Operativo

## 🆕 NUEVAS FUNCIONALIDADES v2.8

### 🔥 **Sistema de Leads Integrado**
- ✅ **Extracción automática** de nombre y email de los mensajes
- ✅ **Envío automático** al webhook de n8n cuando se detectan datos
- ✅ **Confirmación visual** en el frontend cuando se envía un lead
- ✅ **Validación mejorada** del regex de emails (evita texto basura)

### ⚡ **Optimizaciones Técnicas**
- ✅ **Timeout aumentado** a 60 segundos para modelos grandes (llama3.2:3b)
- ✅ **Docker corregido** sin conflictos de red
- ✅ **Webhook configurado** automáticamente en n8n
- ✅ **Scripts de prueba** específicos para leads

### 🎯 **Cómo Funciona el Sistema de Leads**
1. **Usuario envía mensaje**: "Hello, my name is John Smith, email: john@company.com"
2. **Sistema extrae datos**: Regex mejorado captura nombre y email correctamente
3. **Envío automático**: POST a http://localhost:5678/webhook/chatbot-lead
4. **Confirmación visual**: Mensaje verde "✅ Datos de contacto guardados"
5. **Datos en n8n**: Workflow de n8n recibe y procesa el lead

### 🧪 **Nuevos Scripts de Prueba**
- `test_leads_completo.py` - Prueba específica del sistema de leads
- `setup_completo.sh` - Configuración automática de todo el stack

## 📦 Archivos Adicionales Incluidos

Esta versión incluye TODOS los archivos del proyecto original:

### 🐳 **Docker y Configuración**
- `docker-compose.yml` - Configuración para ejecutar con Docker
- `install.sh` - Script de instalación automática
- `init.sql` - Base de datos inicial SQL
- `faq.txt` - Preguntas frecuentes para el chatbot

### 🧪 **Scripts de Prueba**
- `test_asistente.py` - Pruebas básicas del asistente
- `test_multidioma.py` - Pruebas de funcionalidad multidioma
- `test_sistema_rag.py` - Pruebas específicas del sistema RAG
- `test_ultra_forzado.py` - Pruebas de la versión ultra-forzada
- `test_sistema_completo.py` - Pruebas integrales del sistema
- `test_leads_completo.py` - Pruebas del sistema de leads (NUEVO)

### 📚 **Documentación**
- `CORRECCIONES_v2.4.md` - Historial detallado de correcciones técnicas
- `LEEME.md` - Instrucciones específicas de uso
- `demo_script.py` - Script para demostraciones en vivo

### ⚡ **Scripts de Instalación**
- `install.sh` - Script bash para instalación automatizada
- `docker-compose.yml` - Para ejecutar todo el stack con Docker
- `init.sql` - Inicialización de base de datos

### 🔧 **Uso Avanzado**
```bash
# Con Docker
docker-compose up -d

# Instalación automática
chmod +x install.sh
./install.sh

# Pruebas específicas
python test_sistema_completo.py    # Pruebas integrales
python test_multidioma.py          # Pruebas multidioma
python test_sistema_rag.py         # Pruebas del RAG
python test_leads_completo.py      # Pruebas del sistema de leads

# Configuración automática
chmod +x setup_completo.sh
./setup_completo.sh
```

