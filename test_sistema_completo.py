#!/usr/bin/env python3
"""
Script de prueba para verificar el funcionamiento completo del Asistente Virtual 3CB
Versión: 2.7 - Sistema Completamente Corregido
"""

import requests
import json
import time
import sys
from datetime import datetime

# Configuración
BASE_URL = "http://localhost:5000"
OLLAMA_URL = "http://localhost:11434"

class TestAsistente3CB:
    def __init__(self):
        self.results = []
        
    def log_test(self, test_name, status, message=""):
        """Registra el resultado de una prueba"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        status_icon = "✅" if status else "❌"
        
        result = {
            "timestamp": timestamp,
            "test": test_name,
            "status": status,
            "message": message
        }
        self.results.append(result)
        
        print(f"[{timestamp}] {status_icon} {test_name}: {message}")
        
    def test_ollama_connection(self):
        """Prueba la conexión con Ollama"""
        try:
            response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=10)
            if response.status_code == 200:
                models = response.json().get('models', [])
                llama3_models = [m for m in models if 'llama3' in m.get('name', '').lower()]
                
                if llama3_models:
                    model_name = llama3_models[0]['name']
                    self.log_test(
                        "Conexión Ollama", 
                        True, 
                        f"Conectado exitosamente. Modelo disponible: {model_name}"
                    )
                    return True
                else:
                    self.log_test(
                        "Conexión Ollama", 
                        False, 
                        "No se encontró modelo llama3. Ejecuta: ollama pull llama3.2:3b"
                    )
                    return False
            else:
                self.log_test(
                    "Conexión Ollama", 
                    False, 
                    f"Error HTTP {response.status_code}"
                )
                return False
        except requests.exceptions.RequestException as e:
            self.log_test(
                "Conexión Ollama", 
                False, 
                f"Error de conexión: {str(e)}. Ejecuta: ollama serve"
            )
            return False
    
    def test_web_app_startup(self):
        """Prueba que la aplicación web esté respondiendo"""
        try:
            response = requests.get(f"{BASE_URL}/", timeout=10)
            if response.status_code == 200 and "Asistente Virtual" in response.text:
                self.log_test("Aplicación Web", True, "Aplicación ejecutándose correctamente")
                return True
            else:
                self.log_test(
                    "Aplicación Web", 
                    False, 
                    f"Error HTTP {response.status_code} o contenido incorrecto"
                )
                return False
        except requests.exceptions.RequestException as e:
            self.log_test(
                "Aplicación Web", 
                False, 
                f"No se puede conectar: {str(e)}. Ejecuta: python app.py"
            )
            return False
    
    def test_health_endpoint(self):
        """Prueba el endpoint de salud"""
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                rag_status = data.get('rag_available', False)
                ollama_url = data.get('ollama_url', 'N/A')
                model = data.get('ollama_model', 'N/A')
                
                status_msg = f"RAG: {rag_status}, URL: {ollama_url}, Modelo: {model}"
                self.log_test("Health Check", True, status_msg)
                return rag_status
            else:
                self.log_test(
                    "Health Check", 
                    False, 
                    f"Error HTTP {response.status_code}"
                )
                return False
        except requests.exceptions.RequestException as e:
            self.log_test(
                "Health Check", 
                False, 
                f"Error de conexión: {str(e)}"
            )
            return False
    
    def test_chat_endpoint(self):
        """Prueba el endpoint de chat con un mensaje en inglés"""
        test_message = "Hello, my name is Sarah. What services do you offer?"
        expected_language = "en"
        
        try:
            response = requests.post(
                f"{BASE_URL}/api/chat",
                json={"message": test_message},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Verificar estructura de respuesta
                required_fields = ['response', 'language', 'status', 'rag_available']
                if all(field in data for field in required_fields):
                    
                    # Verificar idioma detectado
                    detected_lang = data.get('language')
                    status = data.get('status')
                    response_text = data.get('response', '')
                    
                    # Verificar que no sea texto de prueba
                    test_phrases = [
                        "Esto es una prueba del sistema multidioma",
                        "Esta es una respuesta de prueba",
                        "Sistema de prueba activo"
                    ]
                    
                    is_test_text = any(phrase in response_text for phrase in test_phrases)
                    
                    if status == 'success' and not is_test_text and len(response_text) > 20:
                        self.log_test(
                            "Chat Endpoint", 
                            True, 
                            f"Respuesta generada correctamente en {detected_lang}. "
                            f"Longitud: {len(response_text)} caracteres"
                        )
                        
                        # Mostrar parte de la respuesta
                        preview = response_text[:100].replace('\n', ' ')
                        print(f"    📝 Preview: {preview}...")
                        
                        return True
                    else:
                        error_details = []
                        if status != 'success':
                            error_details.append(f"status={status}")
                        if is_test_text:
                            error_details.append("texto de prueba detectado")
                        if len(response_text) <= 20:
                            error_details.append("respuesta muy corta")
                            
                        self.log_test(
                            "Chat Endpoint", 
                            False, 
                            f"Respuesta inválida: {', '.join(error_details)}"
                        )
                        return False
                else:
                    missing_fields = [f for f in required_fields if f not in data]
                    self.log_test(
                        "Chat Endpoint", 
                        False, 
                        f"Campos faltantes: {missing_fields}"
                    )
                    return False
            else:
                self.log_test(
                    "Chat Endpoint", 
                    False, 
                    f"Error HTTP {response.status_code}"
                )
                return False
                
        except requests.exceptions.RequestException as e:
            self.log_test(
                "Chat Endpoint", 
                False, 
                f"Timeout o error de conexión: {str(e)}"
            )
            return False
    
    def test_multilanguage_detection(self):
        """Prueba la detección de múltiples idiomas"""
        test_cases = [
            ("Hola, ¿qué tal?", "es"),
            ("Hello, how are you?", "en"),
            ("Bonjour, comment allez-vous?", "es")  # Debería detectar francés pero responder en español
        ]
        
        all_passed = True
        for message, expected_lang in test_cases:
            try:
                response = requests.post(
                    f"{BASE_URL}/api/chat",
                    json={"message": message},
                    timeout=15
                )
                
                if response.status_code == 200:
                    data = response.json()
                    detected_lang = data.get('language')
                    
                    if detected_lang == expected_lang:
                        self.log_test(
                            f"Detección {expected_lang}", 
                            True, 
                            f"'{message[:20]}...' → {detected_lang}"
                        )
                    else:
                        self.log_test(
                            f"Detección {expected_lang}", 
                            False, 
                            f"'{message[:20]}...' → {detected_lang} (esperado: {expected_lang})"
                        )
                        all_passed = False
                else:
                    self.log_test(
                        f"Detección {expected_lang}", 
                        False, 
                        f"Error HTTP {response.status_code}"
                    )
                    all_passed = False
                    
            except requests.exceptions.RequestException:
                self.log_test(
                    f"Detección {expected_lang}", 
                    False, 
                    "Error de conexión"
                )
                all_passed = False
        
        return all_passed
    
    def test_static_files(self):
        """Prueba que los archivos estáticos se carguen correctamente"""
        static_files = [
            "/static/styles.css",
            "/static/js/chat.js",
            "/static/logo.svg"
        ]
        
        all_loaded = True
        for file_path in static_files:
            try:
                response = requests.get(f"{BASE_URL}{file_path}", timeout=5)
                if response.status_code == 200:
                    self.log_test(f"Archivo {file_path.split('/')[-1]}", True, "Cargado correctamente")
                else:
                    self.log_test(f"Archivo {file_path.split('/')[-1]}", False, f"Error HTTP {response.status_code}")
                    all_loaded = False
            except requests.exceptions.RequestException:
                self.log_test(f"Archivo {file_path.split('/')[-1]}", False, "Error de conexión")
                all_loaded = False
        
        return all_loaded
    
    def run_all_tests(self):
        """Ejecuta todas las pruebas"""
        print("🧪 INICIANDO PRUEBAS DEL ASISTENTE VIRTUAL 3CB")
        print("=" * 60)
        
        # Pruebas en orden de prioridad
        tests = [
            self.test_ollama_connection,
            self.test_web_app_startup,
            self.test_health_endpoint,
            self.test_chat_endpoint,
            self.test_static_files,
            self.test_multilanguage_detection
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_func in tests:
            print(f"\n🔍 Ejecutando: {test_func.__doc__.strip()}")
            if test_func():
                passed_tests += 1
            time.sleep(0.5)  # Pausa breve entre pruebas
        
        # Resumen final
        print("\n" + "=" * 60)
        print("📊 RESUMEN DE PRUEBAS")
        print("=" * 60)
        
        for result in self.results:
            status_icon = "✅" if result['status'] else "❌"
            print(f"{status_icon} {result['test']}: {result['message']}")
        
        print(f"\n🏆 RESULTADO FINAL: {passed_tests}/{total_tests} pruebas exitosas")
        
        if passed_tests == total_tests:
            print("🎉 ¡TODAS LAS PRUEBAS PASARON! El sistema está completamente funcional.")
            return True
        else:
            print("⚠️ Algunas pruebas fallaron. Revisa los errores arriba.")
            return False

def main():
    """Función principal"""
    print("🚀 PRUEBAS DEL ASISTENTE VIRTUAL 3CB v2.7")
    print(f"📅 Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 URL Base: {BASE_URL}")
    print()
    
    # Verificar conectividad básica
    print("🔍 Verificando conectividad...")
    try:
        requests.get(BASE_URL, timeout=2)
    except requests.exceptions.RequestException:
        print(f"❌ No se puede conectar a {BASE_URL}")
        print("💡 Asegúrate de ejecutar: python app.py")
        sys.exit(1)
    
    print(f"✅ Conectividad OK con {BASE_URL}")
    print()
    
    # Ejecutar pruebas
    tester = TestAsistente3CB()
    success = tester.run_all_tests()
    
    if success:
        print("\n🌟 SISTEMA COMPLETAMENTE FUNCIONAL")
        print("📝 Prueba manual: Abre http://localhost:5000 y envía: 'Hello, my name is Sarah. What services do you offer?'")
        sys.exit(0)
    else:
        print("\n🔧 REQUIERE CORRECCIÓN")
        print("📝 Revisa los errores arriba y corrige antes de usar en producción")
        sys.exit(1)

if __name__ == "__main__":
    main()