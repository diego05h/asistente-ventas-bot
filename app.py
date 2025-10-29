from flask import Flask, request, jsonify, render_template, session, send_from_directory
from flask_cors import CORS
import os
import json
import uuid
import re
from datetime import datetime
import requests
import urllib.parse

# Configuración
OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://localhost:11434')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3.2:3b')
EMB_MODEL = os.getenv('EMB_MODEL', 'nomic-embed-text')

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', '3cb-virtual-assistant-secret-key-2024')
CORS(app)

# --- Sistema RAG Ultra-Simple (Forzado) ---
class ULTRA_SIMPLE_RAG:
    def __init__(self):
        self.url = OLLAMA_URL
        self.model = OLLAMA_MODEL
        self.available = self.test_connection()
        print("🔥 ULTRA-SIMPLE RAG FORZADO ACTIVADO")
    
    def test_connection(self):
        """Testea la conexión con Ollama"""
        try:
            response = requests.get(f"{self.url}/api/tags", timeout=10)
            if response.status_code == 200:
                print("✅ Conexión con Ollama exitosa")
                return True
            else:
                print(f"❌ Ollama no disponible: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Error conectando a Ollama: {e}")
            return False
    
    def invoke(self, inputs):
        """Invocación ULTRA-SIMPLE que GARANTIZA el uso de Ollama"""
        question = inputs.get("question", "")
        context = inputs.get("context", "")
        
        print(f"🔥 FORZANDO: Uso directo de Ollama para: {question[:50]}...")
        
        # Detectar idioma y generar prompt adaptativo
        idioma = detectar_idioma(question)
        print(f"🌍 Idioma detectado: {idioma}")
        
        # Prompts por idioma
        if idioma == "en":
            prompt = f'''You are a helpful AI assistant for 3CB company. Always generate intelligent and useful responses.

Context: {context if context else "No additional context provided."}

User Question: {question}

Provide a professional and helpful response in English:'''
        else:
            prompt = f'''Eres un asistente AI útil para la empresa 3CB. Siempre genera respuestas inteligentes y útiles.

Contexto: {context if context else "No hay contexto adicional proporcionado."}

Pregunta del Usuario: {question}

Proporciona una respuesta profesional y útil en español:'''
        
        try:
            print(f"🚀 ENVIANDO a Ollama: {self.model}")
            print(f"📝 Prompt: {prompt[:100]}...")
            
            response = requests.post(
                f"{self.url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "num_ctx": 2048,
                    }
                },
                timeout=60
            )
            
            print(f"📡 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result.get('response', '').strip()
                
                print(f"✅ Ollama Response: {generated_text[:100]}...")
                
                if generated_text and len(generated_text) > 10:
                    # Asegurar respuesta en idioma correcto
                    if idioma == "en" and not any(word in generated_text.lower() for word in ["hello", "yes", "no", "how", "what", "thank"]):
                        print(f"⚠️ Respuesta no parece en inglés, agregando instrucción...")
                        generated_text = f"I understand you're asking: '{question}'. {generated_text}"
                    
                    return {
                        'result': generated_text,
                        'source_documents': [],
                        'method': 'ollama_direct',
                        'language': idioma
                    }
                else:
                    print(f"⚠️ Respuesta vacía o muy corta: '{generated_text}'")
            else:
                print(f"❌ Ollama Error: {response.status_code}")
                print(f"Response: {response.text[:200]}")
                
        except requests.exceptions.Timeout:
            print("⏰ TIMEOUT en Ollama")
        except Exception as e:
            print(f"❌ ERROR en Ollama: {e}")
        
        # FALLBACK inteligente
        idioma = detectar_idioma(question)
        fallback_responses = {
            "es": f"Hola, soy tu asistente virtual de 3CB. He recibido tu pregunta: '{question}'. Actualmente estoy aquí para ayudarte con información sobre productos, soporte técnico y procesos de compra. ¿En qué más puedo asistirte?",
            "en": f"Hello, I'm your 3CB virtual assistant. I've received your question: '{question}'. I'm here to help you with product information, technical support, and purchasing processes. How else can I assist you?",
        }
        
        return {
            'result': fallback_responses.get(idioma, fallback_responses["es"]),
            'source_documents': [],
            'method': 'intelligent_fallback'
        }

def detectar_idioma(texto):
    """Detecta el idioma del texto"""
    if not texto:
        return "es"
    
    texto_lower = texto.lower()
    
    palabras_espanol = ["hola", "gracias", "cómo", "cuál", "qué", "dónde", "cuándo", "por qué", "soporte", "ayuda", "buenos", "buenas", "información"]
    palabras_ingles = ["hello", "thanks", "how", "what", "where", "when", "why", "support", "help", "hi", "good morning", "information"]
    
    contador_es = sum(1 for palabra in palabras_espanol if palabra in texto_lower)
    contador_en = sum(1 for palabra in palabras_ingles if palabra in texto_lower)
    
    return "en" if contador_en > contador_es else "es"

def extraer_datos(mensaje):
    """Extrae nombre y email CORREGIDO"""
    nombre = ""
    email = ""
    
    if mensaje:
        # CORREGIDO: Regex mejorado para extraer email (solo hasta el primer espacio después del @)
        correo_match = re.search(r'[\w\.-]+@[\w\.-]+\b', mensaje)
        if correo_match:
            email = correo_match.group(0)
        
        # Patrones mejorados para nombres
        nombre_patterns = [
            # Español
            r"(?:mi nombre es|soy|me llamo|llamo)\s*([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)*)",
            # Inglés
            r"(?:my name is|i am|named|my name)\s*([A-Z][a-z]+\s+[A-Z][a-z]+)",
            # Patrón general para nombres al inicio
            r"^([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)\b"
        ]
        
        for pattern in nombre_patterns:
            match = re.search(pattern, mensaje, re.IGNORECASE)
            if match:
                nombre = match.group(1).strip()
                break
    
    return nombre, email

def enviar_lead_webhook(nombre, email, consulta, session_id):
    """Envía información de lead al webhook de n8n con todos los campos requeridos"""
    if not nombre and not email:
        print("🔍 No hay datos de lead para enviar")
        return False
    
    # URL correcta del webhook de n8n
    webhook_url = "http://localhost:5678/webhook/lead-capture"
    
    # SOLO los campos básicos que necesitas
    lead_data = {
        "nombre": nombre or "",
        "email": email or "", 
        "consulta": consulta or "",
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    try:
        print(f"🚀 Enviando lead a webhook:")
        print(f"   📧 Email: {lead_data['email']}")
        print(f"   👤 Nombre: {lead_data['nombre']}")
        print(f"   ❓ Consulta: {lead_data['consulta'][:50]}...")
        print(f"   📅 Fecha: {lead_data['fecha']}")
        print(f"   🌐 URL: {webhook_url}")
        
        response = requests.post(
            webhook_url,
            json=lead_data,
            timeout=10
        )
        
        print(f"📡 Response Status: {response.status_code}")
        print(f"📡 Response Text: {response.text[:200]}")
        
        if response.status_code in [200, 201]:
            print(f"✅ Lead enviado exitosamente: {nombre} ({email})")
            return True
        else:
            print(f"❌ Error enviando lead: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error de conexión enviando lead: {e}")
        return False
    except Exception as e:
        print(f"❌ Error inesperado enviando lead: {e}")
        return False

def obtener_contexto(session_id):
    """Obtiene el contexto de conversación"""
    try:
        with open('conversaciones.json', 'r', encoding='utf-8') as f:
            conversaciones = json.load(f)
        
        if session_id in conversaciones:
            conversacion = conversaciones[session_id]
            contexto = []
            ultima_parte = conversacion['mensajes'][-3:]  # Solo últimos 3 mensajes
            
            for item in ultima_parte:
                contexto.append(f"Usuario: {item['usuario']}")
                contexto.append(f"Asistente: {item['asistente']}")
            
            return '\n'.join(contexto)
        return ""
    except Exception as e:
        print(f"Error obteniendo contexto: {e}")
        return ""

def agregar_a_memoria(session_id, mensaje_usuario, respuesta_asistente):
    """Agrega un intercambio a la memoria"""
    try:
        try:
            with open('conversaciones.json', 'r', encoding='utf-8') as f:
                conversaciones = json.load(f)
        except:
            conversaciones = {}

        if session_id not in conversaciones:
            conversaciones[session_id] = {'inicio': datetime.now().isoformat(), 'mensajes': []}

        conversaciones[session_id]['mensajes'].append({
            'timestamp': datetime.now().isoformat(),
            'usuario': mensaje_usuario,
            'asistente': respuesta_asistente
        })

        # Mantener solo últimos 10 mensajes
        if len(conversaciones[session_id]['mensajes']) > 10:
            conversaciones[session_id]['mensajes'] = conversaciones[session_id]['mensajes'][-10:]

        with open('conversaciones.json', 'w', encoding='utf-8') as f:
            json.dump(conversaciones, f, indent=2, ensure_ascii=False)
            
    except Exception as e:
        print(f"Error guardando memoria: {e}")

def obtener_historial(session_id):
    """Obtiene el historial de conversación para el frontend"""
    try:
        with open('conversaciones.json', 'r', encoding='utf-8') as f:
            conversaciones = json.load(f)
        
        if session_id in conversaciones:
            historial = []
            for msg in conversaciones[session_id]['mensajes']:
                historial.append({
                    'text': msg['usuario'],
                    'sender': 'user',
                    'timestamp': msg['timestamp']
                })
                historial.append({
                    'text': msg['asistente'],
                    'sender': 'assistant', 
                    'timestamp': msg['timestamp']
                })
            return historial
        return []
    except Exception as e:
        print(f"Error obteniendo historial: {e}")
        return []

# Inicializar RAG FORZADO
rag_system = ULTRA_SIMPLE_RAG()

# --- RUTAS ---
@app.route('/')
def index():
    # Inicializar sesión si no existe
    if '_id' not in session:
        session['_id'] = str(uuid.uuid4())
        session['user_info'] = {'nombre': '', 'email': ''}
    
    # Pasar estado del RAG al template
    rag_status = rag_system.available if rag_system else False
    return render_template('index.html', rag_available=rag_status)

@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory('static', filename)

@app.route('/health')
def health_check():
    rag_status = rag_system.available if rag_system else False
    return jsonify({
        'status': 'healthy',
        'rag_available': rag_status,
        'ollama_url': OLLAMA_URL,
        'ollama_model': OLLAMA_MODEL,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/status')
def api_status():
    """Endpoint específico para verificar estado del RAG"""
    rag_status = rag_system.available if rag_system else False
    return jsonify({
        'rag_available': rag_status,
        'ollama_connected': rag_status,
        'model': OLLAMA_MODEL,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/chat', methods=['POST'])
def api_chat():
    """Endpoint principal para el chat"""
    if '_id' not in session:
        session['_id'] = str(uuid.uuid4())
        session['user_info'] = {'nombre': '', 'email': ''}
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400
    
    mensaje = data.get('message', '').strip()
    
    if not mensaje:
        return jsonify({'error': 'Mensaje vacío'}), 400

    try:
        print(f"\n🎯 NUEVA CONSULTA:")
        print(f"📝 Mensaje: {mensaje}")
        print(f"🆔 Session: {session['_id']}")

        # Extraer datos
        nombre, email = extraer_datos(mensaje)
        
        # Actualizar información de usuario en sesión
        if nombre:
            session['user_info']['nombre'] = nombre
        if email:
            session['user_info']['email'] = email
        
        # NUEVO: Enviar lead al webhook si tenemos datos (incluye consulta)
        lead_enviado = False
        if nombre or email:
            lead_enviado = enviar_lead_webhook(nombre, email, mensaje, session['_id'])
        
        # Obtener contexto
        contexto_conversacion = obtener_contexto(session['_id'])

        # USAR RAG
        respuesta = rag_system.invoke({
            "question": mensaje,
            "context": contexto_conversacion
        })
        
        respuesta_texto = respuesta['result']
        metodo = respuesta.get('method', 'unknown')
        
        print(f"✅ RESPUESTA GENERADA via: {metodo}")
        print(f"📄 Respuesta: {respuesta_texto[:100]}...")

        # Guardar en memoria
        agregar_a_memoria(session['_id'], mensaje, respuesta_texto)

        return jsonify({
            'response': respuesta_texto,
            'language': detectar_idioma(mensaje),
            'user_info': session['user_info'],
            'method': metodo,
            'rag_available': rag_system.available,
            'lead_enviado': lead_enviado,  # NUEVO: Indica si el lead se envió
            'status': 'success'
        })

    except Exception as e:
        print(f"❌ ERROR en chat: {e}")
        return jsonify({'error': 'Error interno del servidor'}), 500

@app.route('/api/history', methods=['GET'])
def api_history():
    """Endpoint para obtener el historial de conversación"""
    if '_id' not in session:
        session['_id'] = str(uuid.uuid4())
        session['user_info'] = {'nombre': '', 'email': ''}
        return jsonify([])
    
    try:
        historial = obtener_historial(session['_id'])
        return jsonify(historial)
    except Exception as e:
        print(f"Error obteniendo historial: {e}")
        return jsonify([])

@app.route('/api/clear_history', methods=['POST'])
def clear_history():
    """Endpoint para limpiar el historial de la sesión actual"""
    if '_id' not in session:
        return jsonify({'error': 'No active session'}), 400
    
    try:
        session_id = session['_id']
        
        # Cargar conversaciones existentes
        try:
            with open('conversaciones.json', 'r', encoding='utf-8') as f:
                conversaciones = json.load(f)
        except:
            conversaciones = {}
        
        # Eliminar la sesión actual
        if session_id in conversaciones:
            del conversaciones[session_id]
            
            # Guardar de vuelta
            with open('conversaciones.json', 'w', encoding='utf-8') as f:
                json.dump(conversaciones, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Historial limpiado para sesión: {session_id}")
            return jsonify({'message': 'Historial limpiado correctamente'})
        else:
            return jsonify({'message': 'No hay historial para limpiar'})
            
    except Exception as e:
        print(f"Error limpiando historial: {e}")
        return jsonify({'error': 'Error interno del servidor'}), 500

# --- MAIN ---
if __name__ == '__main__':
    print("🚀 Asistente Virtual 3CB - SISTEMA COMPLETO v2.7")
    print("=" * 60)
    print(f"🤖 RAG System: {'✅ DISPONIBLE' if rag_system.available else '❌ NO DISPONIBLE'}")
    print(f"🔗 Ollama URL: {OLLAMA_URL}")
    print(f"📱 Modelo: {OLLAMA_MODEL}")
    print("=" * 60)
    print("🌐 Endpoints activos:")
    print("   GET  /                   - Interfaz web")
    print("   POST /api/chat           - Chat principal") 
    print("   GET  /api/history        - Historial")
    print("   GET  /api/status         - Estado del sistema")
    print("   POST /api/clear_history  - Limpiar historial")
    print("   GET  /health             - Health check")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)