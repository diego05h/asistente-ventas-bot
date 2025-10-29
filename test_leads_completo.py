#!/usr/bin/env python3
"""
Script de prueba para verificar el envío de leads del Asistente Virtual 3CB
Versión: 2.8 - Sistema con Envío de Leads
"""

import requests
import json
import time
import sys
from datetime import datetime

# Configuración
BASE_URL = "http://localhost:5000"

class TestLeads3CB:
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
        
    def test_extraction_with_name_only(self):
        """Prueba extracción solo con nombre"""
        test_message = "Hello, my name is Sarah Johnson"
        expected_name = "Sarah Johnson"
        
        try:
            response = requests.post(
                f"{BASE_URL}/api/chat",
                json={"message": test_message},
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('status') == 'success':
                    user_info = data.get('user_info', {})
                    detected_name = user_info.get('nombre', '')
                    
                    if expected_name in detected_name:
                        self.log_test(
                            "Extracción Nombre", 
                            True, 
                            f"'{test_message}' → Nombre: '{detected_name}'"
                        )
                        return True
                    else:
                        self.log_test(
                            "Extracción Nombre", 
                            False, 
                            f"'{test_message}' → Esperado: '{expected_name}', Obtenido: '{detected_name}'"
                        )
                        return False
                else:
                    self.log_test(
                        "Extracción Nombre", 
                        False, 
                        f"Status: {data.get('status')}"
                    )
                    return False
            else:
                self.log_test(
                    "Extracción Nombre", 
                    False, 
                    f"Error HTTP {response.status_code}"
                )
                return False
                
        except Exception as e:
            self.log_test(
                "Extracción Nombre", 
                False, 
                f"Error: {str(e)}"
            )
            return False
    
    def test_extraction_with_email_only(self):
        """Prueba extracción solo con email"""
        test_message = "My email is sarah.johnson@example.com and I need help"
        expected_email = "sarah.johnson@example.com"
        
        try:
            response = requests.post(
                f"{BASE_URL}/api/chat",
                json={"message": test_message},
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('status') == 'success':
                    user_info = data.get('user_info', {})
                    detected_email = user_info.get('email', '')
                    
                    if expected_email == detected_email:
                        self.log_test(
                            "Extracción Email", 
                            True, 
                            f"'{test_message}' → Email: '{detected_email}'"
                        )
                        return True
                    else:
                        self.log_test(
                            "Extracción Email", 
                            False, 
                            f"'{test_message}' → Esperado: '{expected_email}', Obtenido: '{detected_email}'"
                        )
                        return False
                else:
                    self.log_test(
                        "Extracción Email", 
                        False, 
                        f"Status: {data.get('status')}"
                    )
                    return False
            else:
                self.log_test(
                    "Extracción Email", 
                    False, 
                    f"Error HTTP {response.status_code}"
                )
                return False
                
        except Exception as e:
            self.log_test(
                "Extracción Email", 
                False, 
                f"Error: {str(e)}"
            )
            return False
    
    def test_complete_lead_scenario(self):
        """Prueba escenario completo de lead con nombre y email"""
        test_message = "Hello, my name is John Smith and my email is john.smith@company.com. I want to know about your services."
        
        try:
            response = requests.post(
                f"{BASE_URL}/api/chat",
                json={"message": test_message},
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('status') == 'success':
                    user_info = data.get('user_info', {})
                    lead_enviado = data.get('lead_enviado', False)
                    
                    # Verificar que se extrajeron los datos
                    has_name = bool(user_info.get('nombre', ''))
                    has_email = bool(user_info.get('email', ''))
                    
                    checks = []
                    checks.append(("Nombre extraído", has_name))
                    checks.append(("Email extraído", has_email))
                    checks.append(("Respuesta válida", len(data.get('response', '')) > 10))
                    
                    all_passed = all(check[1] for check in checks)
                    
                    for check_name, check_result in checks:
                        self.log_test(
                            f"Lead Completo - {check_name}", 
                            check_result, 
                            f"OK" if check_result else "FAILED"
                        )
                    
                    if all_passed:
                        self.log_test(
                            "Lead Completo", 
                            True, 
                            f"Nombre: {user_info.get('nombre')}, Email: {user_info.get('email')}, Lead enviado: {lead_enviado}"
                        )
                        return True
                    else:
                        self.log_test(
                            "Lead Completo", 
                            False, 
                            "Fallo en verificación de datos"
                        )
                        return False
                else:
                    self.log_test(
                        "Lead Completo", 
                        False, 
                        f"Status: {data.get('status')}"
                    )
                    return False
            else:
                self.log_test(
                    "Lead Completo", 
                    False, 
                    f"Error HTTP {response.status_code}"
                )
                return False
                
        except Exception as e:
            self.log_test(
                "Lead Completo", 
                False, 
                f"Error: {str(e)}"
            )
            return False
    
    def test_webhook_connectivity(self):
        """Prueba conectividad con webhook de n8n"""
        webhook_url = "http://localhost:5678/webhook/lead-capture"
        
        test_data = {
            "nombre": "Test User",
            "email": "test@example.com",
            "session_id": "test-session-123",
            "timestamp": datetime.now().isoformat(),
            "source": "test_script"
        }
        
        try:
            response = requests.post(
                webhook_url,
                json=test_data,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                self.log_test(
                    "Webhook n8n", 
                    True, 
                    f"Webhook accesible. Status: {response.status_code}"
                )
                return True
            elif response.status_code == 404:
                self.log_test(
                    "Webhook n8n", 
                    False, 
                    "Webhook no encontrado (404). Necesitas crear el workflow en n8n en /webhook/chatbot-lead"
                )
                return False
            else:
                self.log_test(
                    "Webhook n8n", 
                    False, 
                    f"Error HTTP {response.status_code}: {response.text[:100]}"
                )
                return False
                
        except requests.exceptions.RequestException:
            self.log_test(
                "Webhook n8n", 
                False, 
                "No se puede conectar a n8n. Asegúrate de ejecutar: docker-compose up -d"
            )
            return False
        except Exception as e:
            self.log_test(
                "Webhook n8n", 
                False, 
                f"Error inesperado: {str(e)}"
            )
            return False
    
    def run_all_tests(self):
        """Ejecuta todas las pruebas"""
        print("🧪 PRUEBAS DE LEADS - ASISTENTE VIRTUAL 3CB v2.8")
        print("=" * 60)
        
        tests = [
            self.test_extraction_with_name_only,
            self.test_extraction_with_email_only,
            self.test_complete_lead_scenario,
            self.test_webhook_connectivity
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_func in tests:
            print(f"\n🔍 Ejecutando: {test_func.__doc__.strip()}")
            if test_func():
                passed_tests += 1
            time.sleep(0.5)
        
        # Resumen final
        print("\n" + "=" * 60)
        print("📊 RESUMEN DE PRUEBAS DE LEADS")
        print("=" * 60)
        
        for result in self.results:
            status_icon = "✅" if result['status'] else "❌"
            print(f"{status_icon} {result['test']}: {result['message']}")
        
        print(f"\n🏆 RESULTADO FINAL: {passed_tests}/{total_tests} pruebas exitosas")
        
        if passed_tests == total_tests:
            print("🎉 ¡TODAS LAS PRUEBAS PASARON! Sistema de leads completamente funcional.")
            return True
        else:
            print("⚠️ Algunas pruebas fallaron. Revisa los errores arriba.")
            print("\n💡 SUGERENCIAS:")
            print("- Si 'Webhook n8n' falla, ejecuta: docker-compose up -d")
            print("- Crea un workflow en n8n con webhook: /webhook/chatbot-lead")
            print("- Verifica que Ollama esté funcionando correctamente")
            return False

def main():
    """Función principal"""
    print("🚀 PRUEBAS DE LEADS DEL ASISTENTE VIRTUAL 3CB v2.8")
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
    tester = TestLeads3CB()
    success = tester.run_all_tests()
    
    if success:
        print("\n🌟 SISTEMA DE LEADS COMPLETAMENTE FUNCIONAL")
        print("📝 Prueba manual: Envía un mensaje con tu nombre y email en http://localhost:5000")
        sys.exit(0)
    else:
        print("\n🔧 REQUIERE CORRECCIÓN")
        print("📝 Revisa los errores arriba y configura n8n si es necesario")
        sys.exit(1)

if __name__ == "__main__":
    main()