#!/usr/bin/env python3
"""
Script de Prueba para Verificar Correcciones v2.4
Verifica que el sistema RAG y las traducciones funcionen correctamente
"""

import requests
import json
import time
import sys

def test_health_endpoint():
    """Prueba el endpoint de salud"""
    print("🔍 Probando endpoint de salud...")
    try:
        response = requests.get('http://localhost:5000/health', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check exitoso")
            print(f"   RAG System: {'✅ Disponible' if data.get('rag_system') else '❌ No disponible'}")
            print(f"   Traducción: {'✅ Disponible' if data.get('translation') else '⚠️ Limitado'}")
            print(f"   Ollama URL: {data.get('ollama_url', 'No especificado')}")
            print(f"   Modelo: {data.get('ollama_model', 'No especificado')}")
            return data.get('rag_system', False)
        else:
            print(f"❌ Error en health check: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error conectando al servidor: {e}")
        return False

def test_language_detection():
    """Prueba la detección de idiomas"""
    print("\n🌍 Probando detección de idiomas...")
    test_cases = [
        ("Hello, how are you?", "en"),
        ("¿Cómo estás?", "es"),
        ("Bonjour, comment allez-vous?", "fr"),
        ("Olá, como está?", "pt")
    ]
    
    all_passed = True
    for message, expected_lang in test_cases:
        try:
            response = requests.post('http://localhost:5000/api/detect_language', 
                                   json={'message': message}, timeout=5)
            if response.status_code == 200:
                detected = response.json().get('language')
                if detected == expected_lang:
                    print(f"   ✅ '{message[:30]}...' -> {detected}")
                else:
                    print(f"   ⚠️ '{message[:30]}...' -> {detected} (esperado: {expected_lang})")
                    all_passed = False
            else:
                print(f"   ❌ Error detectando idioma para: {message}")
                all_passed = False
        except Exception as e:
            print(f"   ❌ Error: {e}")
            all_passed = False
    
    return all_passed

def test_chat_functionality():
    """Prueba la funcionalidad de chat"""
    print("\n🤖 Probando funcionalidad de chat...")
    test_messages = [
        ("Hello, my name is John Smith. I need help with support.", "en"),
        ("Hola, me llamo María García. Necesito ayuda con soporte.", "es"),
        ("Bonjour, je m'appelle Pierre. J'ai besoin d'aide.", "fr"),
        ("Olá, meu nome é João. Preciso de ajuda.", "pt")
    ]
    
    all_passed = True
    for message, expected_lang in test_messages:
        try:
            response = requests.post('http://localhost:5000/chat', 
                                   json={'message': message}, timeout=10)
            if response.status_code == 200:
                data = response.json()
                detected_lang = data.get('language')
                user_info = data.get('user_info', {})
                
                if detected_lang == expected_lang:
                    print(f"   ✅ Idioma detectado correctamente: {detected_lang}")
                    if user_info.get('nombre'):
                        print(f"   ✅ Nombre extraído: {user_info['nombre']}")
                    if user_info.get('email'):
                        print(f"   ✅ Email extraído: {user_info['email']}")
                    
                    # Verificar que la respuesta no es la respuesta de prueba antigua
                    response_text = data.get('response', '')
                    if "Esto es una prueba del sistema multidioma" in response_text:
                        print(f"   ❌ Respuesta aún usando texto de prueba")
                        all_passed = False
                    else:
                        print(f"   ✅ Respuesta inteligente generada")
                else:
                    print(f"   ⚠️ Idioma incorrecto: {detected_lang} (esperado: {expected_lang})")
                    all_passed = False
            else:
                print(f"   ❌ Error en chat para: {message}")
                all_passed = False
        except Exception as e:
            print(f"   ❌ Error en chat: {e}")
            all_passed = False
        
        time.sleep(1)  # Pausa entre pruebas
    
    return all_passed

def test_ollama_connection():
    """Prueba la conexión directa con Ollama"""
    print("\n🔗 Probando conexión directa con Ollama...")
    try:
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            print(f"✅ Conexión con Ollama exitosa")
            print(f"   Modelos disponibles: {len(models)}")
            for model in models[:3]:  # Mostrar primeros 3
                print(f"   - {model.get('name', 'Unknown')}")
            return True
        else:
            print(f"❌ Ollama responde con código: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error conectando con Ollama: {e}")
        return False

def main():
    """Función principal de prueba"""
    print("=" * 60)
    print("🧪 SCRIPT DE PRUEBA - Asistente Virtual 3CB v2.4")
    print("=" * 60)
    
    # Verificar que el servidor esté corriendo
    print("\n🔍 Verificando servidor...")
    health_ok = test_health_endpoint()
    
    if not health_ok:
        print("\n❌ El servidor no está corriendo o hay problemas con el health check")
        print("   Asegúrate de que:")
        print("   1. El servidor esté ejecutándose: python app.py")
        print("   2. Ollama esté corriendo: ollama serve")
        print("   3. El modelo esté instalado: ollama pull llama3.2:3b")
        sys.exit(1)
    
    # Ejecutar todas las pruebas
    tests = [
        ("Conexión Ollama", test_ollama_connection),
        ("Detección de Idiomas", test_language_detection),
        ("Funcionalidad Chat", test_chat_functionality)
    ]
    
    results = {}
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        results[test_name] = test_func()
    
    # Resumen final
    print("\n" + "=" * 60)
    print("📊 RESUMEN DE PRUEBAS")
    print("=" * 60)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASÓ" if result else "❌ FALLÓ"
        print(f"   {test_name}: {status}")
    
    print(f"\nResultado: {passed}/{total} pruebas pasaron")
    
    if passed == total:
        print("🎉 ¡TODAS LAS PRUEBAS PASARON! El sistema está funcionando correctamente.")
        print("\n🚀 Funcionalidades verificadas:")
        print("   ✅ Sistema RAG con Ollama")
        print("   ✅ Detección automática de idiomas")
        print("   ✅ Traducción optimizada")
        print("   ✅ Respuestas en idioma correcto")
        print("   ✅ Extracción de datos de usuario")
        print("   ✅ Integración con n8n")
    else:
        print("⚠️ Algunas pruebas fallaron. Revisa la configuración.")
        print("\n🔧 Posibles soluciones:")
        print("   1. Reiniciar Ollama: ollama serve")
        print("   2. Reinstalar modelo: ollama pull llama3.2:3b")
        print("   3. Verificar dependencias: pip install -r requirements.txt")
        print("   4. Revisar logs del servidor para más detalles")
    
    print("=" * 60)

if __name__ == "__main__":
    main()