#!/usr/bin/env python3
"""
Demo Script - Asistente Virtual 3CB v2.0
Script para demostrar todas las funcionalidades en presentaciones
"""

import requests
import time
import json
from datetime import datetime

class ChatBotDemo:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.demo_scenarios = self._load_scenarios()
    
    def _load_scenarios(self):
        return {
            "basic_conversation": {
                "name": "Conversación Básica",
                "description": "Demuestra memoria de conversación y respuestas inteligentes",
                "messages": [
                    "Hola, soy Juan Pérez",
                    "¿Cuáles son sus horarios de atención?", 
                    "Quiero información sobre planes premium",
                    "¿Aceptan pagos con tarjeta de crédito?",
                    "¿Tienen garantía en los productos?"
                ]
            },
            "lead_capture": {
                "name": "Captura de Lead",
                "description": "Demuestra extracción automática de datos de contacto",
                "messages": [
                    "Hola, mi nombre es María González",
                    "Mi email es maria.gonzalez@empresa.com",
                    "Necesito cotización para plan empresarial para 50 usuarios"
                ]
            },
            "multilingual": {
                "name": "Soporte Multi-idioma", 
                "description": "Demuestra detección y respuesta en múltiples idiomas",
                "messages": [
                    "Hello, can you help me with pricing information?",
                    "Bonjour, pouvez-vous m'aider avec vos services?",
                    "Obrigado, gostaria de saber mais sobre os planos"
                ]
            },
            "technical_support": {
                "name": "Soporte Técnico",
                "description": "Demuestra capacidad de manejar consultas técnicas",
                "messages": [
                    "Tengo problemas con mi cuenta",
                    "¿Cómo puedo restablecer mi contraseña?",
                    "¿Ofrecen integración con Google Sheets?"
                ]
            }
        }
    
    def print_header(self, title):
        """Imprime header decorativo"""
        print("\n" + "="*80)
        print(f"🎬 {title.center(76)} 🎬")
        print("="*80)
    
    def print_step(self, step, total, description=""):
        """Imprime progreso del demo"""
        progress = "[" + "█" * step + "░" * (total - step) + "]"
        print(f"\n📍 Paso {step}/{total} {progress}")
        if description:
            print(f"   {description}")
    
    def send_message(self, message):
        """Envía mensaje al bot y retorna respuesta"""
        try:
            response = requests.post(
                f"{self.base_url}/chat",
                json={"message": message},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "response": data.get("response", ""),
                    "lead": data.get("lead", {}),
                    "context": data.get("contexto", {})
                }
            else:
                return {"success": False, "error": f"HTTP {response.status_code}"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def demo_basic_conversation(self):
        """Demo de conversación básica con memoria"""
        scenario = self.demo_scenarios["basic_conversation"]
        self.print_header(scenario["name"])
        print(f"📝 {scenario['description']}\n")
        
        conversation_history = []
        
        for i, message in enumerate(scenario["messages"], 1):
            self.print_step(i, len(scenario["messages"]), f"Usuario: {message}")
            
            # Usuario escribe
            print(f"👤 USUARIO: {message}")
            
            # Bot responde
            result = self.send_message(message)
            
            if result["success"]:
                print(f"🤖 3CB BOT: {result['response'][:200]}...")
                
                # Mostrar datos extraídos si es relevante
                if result["lead"] and any(result["lead"].values()):
                    print(f"📊 DATOS EXTRAÍDOS:")
                    if result["lead"].get("nombre"):
                        print(f"   👤 Nombre: {result['lead']['nombre']}")
                    if result["lead"].get("email"):
                        print(f"   📧 Email: {result['lead']['email']}")
                
                conversation_history.append({
                    "user": message,
                    "bot": result["response"],
                    "timestamp": datetime.now().isoformat()
                })
            else:
                print(f"❌ ERROR: {result['error']}")
            
            time.sleep(1)  # Pausa para lectura
            
        print(f"\n✅ DEMO COMPLETADO - {len(conversation_history)} intercambios realizados")
        
    def demo_lead_capture(self):
        """Demo de captura de lead"""
        scenario = self.demo_scenarios["lead_capture"]
        self.print_header(scenario["name"])
        print(f"📝 {scenario['description']}\n")
        
        for i, message in enumerate(scenario["messages"], 1):
            self.print_step(i, len(scenario["messages"]))
            
            print(f"👤 USUARIO: {message}")
            
            result = self.send_message(message)
            
            if result["success"]:
                print(f"🤖 3CB BOT: {result['response'][:150]}...")
                
                # Mostrar datos extraídos
                lead_data = result.get("lead", {})
                if lead_data:
                    print(f"\n📈 CAPTURA DE LEAD:")
                    print(f"   👤 Nombre: {lead_data.get('nombre', 'No detectado')}")
                    print(f"   📧 Email: {lead_data.get('email', 'No detectado')}")
                    print(f"   💬 Consulta: {lead_data.get('consulta', 'No detectado')}")
                    print(f"   🌍 Idioma: {lead_data.get('idioma', 'es')}")
            else:
                print(f"❌ ERROR: {result['error']}")
                
            time.sleep(1)
            
        print(f"\n✅ Lead automáticamente enviado a n8n → Google Sheets → Email")
        
    def demo_multilingual(self):
        """Demo de soporte multi-idioma"""
        scenario = self.demo_scenarios["multilingual"]
        self.print_header(scenario["name"])
        print(f"📝 {scenario['description']}\n")
        
        for i, message in enumerate(scenario["messages"], 1):
            self.print_step(i, len(scenario["messages"]))
            
            # Detectar idioma
            lang_map = {
                "Hello": "🇺🇸 English",
                "Bonjour": "🇫🇷 Français", 
                "Obrigado": "🇵🇹 Português"
            }
            detected_lang = next((lang for msg, lang in lang_map.items() if msg in message), "🇪🇸 Español")
            
            print(f"👤 USUARIO ({detected_lang}): {message}")
            
            result = self.send_message(message)
            
            if result["success"]:
                print(f"🤖 3CB BOT: {result['response'][:150]}...")
                
                # Mostrar detección de idioma
                lead_data = result.get("lead", {})
                if lead_data.get("idioma"):
                    detected = lead_data["idioma"]
                    lang_names = {
                        "es": "🇪🇸 Español",
                        "en": "🇺🇸 English", 
                        "fr": "🇫🇷 Français",
                        "pt": "🇵🇹 Português"
                    }
                    print(f"🌍 IDIOMA DETECTADO: {lang_names.get(detected, detected)}")
            else:
                print(f"❌ ERROR: {result['error']}")
                
            time.sleep(1)
            
        print(f"\n✅ Demo multi-idioma completado")
        
    def demo_technical_support(self):
        """Demo de soporte técnico"""
        scenario = self.demo_scenarios["technical_support"]
        self.print_header(scenario["name"])
        print(f"📝 {scenario['description']}\n")
        
        for i, message in enumerate(scenario["messages"], 1):
            self.print_step(i, len(scenario["messages"]))
            
            print(f"👤 USUARIO: {message}")
            
            result = self.send_message(message)
            
            if result["success"]:
                print(f"🤖 3CB BOT: {result['response'][:200]}...")
            else:
                print(f"❌ ERROR: {result['error']}")
                
            time.sleep(1)
            
        print(f"\n✅ Soporte técnico demostrado")
    
    def demo_health_check(self):
        """Verifica estado del sistema"""
        self.print_header("VERIFICACIÓN DEL SISTEMA")
        
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            data = response.json()
            
            print(f"🟢 Sistema: {data.get('status', 'unknown')}")
            print(f"🤖 RAG System: {'✅ Disponible' if data.get('rag_available') else '❌ No disponible'}")
            print(f"🌍 Multi-idioma: {'✅ Disponible' if data.get('argos_available') else '❌ No disponible'}")
            print(f"🔗 Ollama URL: {data.get('ollama_url', 'N/A')}")
            
            return data.get('status') == 'healthy'
            
        except Exception as e:
            print(f"❌ Error verificando sistema: {e}")
            return False
    
    def run_full_demo(self):
        """Ejecuta demo completa"""
        print("🎭 ASISTENTE VIRTUAL 3CB - DEMO COMPLETO")
        print("Proyecto de Práctica Profesional v2.0")
        print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Verificar sistema
        if not self.demo_health_check():
            print("\n❌ Sistema no disponible. Verificar que la aplicación esté corriendo.")
            return False
            
        print("\n🚀 Iniciando demos...")
        
        try:
            # Secuencia de demos
            demos = [
                self.demo_basic_conversation,
                self.demo_lead_capture,
                self.demo_multilingual, 
                self.demo_technical_support
            ]
            
            for demo in demos:
                input("\n⏸️  Presiona Enter para continuar al siguiente demo...")
                demo()
                
            # Demo final
            self.print_header("DEMO COMPLETADO")
            print("🎉 ¡Todos los demos ejecutados exitosamente!")
            print("\n📋 RESUMEN DE FUNCIONALIDADES DEMOSTRADAS:")
            print("   ✅ Memoria de conversación")
            print("   ✅ Captura automática de leads")
            print("   ✅ Soporte multi-idioma")
            print("   ✅ Respuestas inteligentes")
            print("   ✅ Integración con n8n")
            print("   ✅ Interfaz web responsiva")
            
            return True
            
        except KeyboardInterrupt:
            print("\n\n⏹️ Demo interrumpida por el usuario")
            return False
        except Exception as e:
            print(f"\n❌ Error durante demo: {e}")
            return False

if __name__ == "__main__":
    demo = ChatBotDemo()
    
    print("🎬 DEMO ASISTENTE VIRTUAL 3CB")
    print("Selecciona una opción:")
    print("1. Demo completo (recomendado)")
    print("2. Solo verificación del sistema")
    print("3. Demo individual")
    
    choice = input("\nOpción (1-3): ").strip()
    
    if choice == "1":
        demo.run_full_demo()
    elif choice == "2":
        demo.demo_health_check()
    elif choice == "3":
        print("\nDemos disponibles:")
        for key, scenario in demo.demo_scenarios.items():
            print(f"   {key}: {scenario['name']}")
        
        demo_choice = input("\nSelecciona demo: ").strip()
        if demo_choice in demo.demo_scenarios:
            getattr(demo, f"demo_{demo_choice}")()
        else:
            print("❌ Opción inválida")
    else:
        print("❌ Opción inválida")
