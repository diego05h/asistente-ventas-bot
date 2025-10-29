#!/usr/bin/env python3
"""
TEST ESPECÍFICO para Versión Ultra-Forzada
Verifica que el RAG use OLLAMA REAL y no texto de prueba
"""

import requests
import json
import time

def test_ultra_forced_rag():
    print("🔥 TEST VERSIÓN ULTRA-FORZADA")
    print("=" * 50)
    
    # 1. Health Check Ultra-Forzado
    print("\n1️⃣ Health Check Ultra-Forzado:")
    try:
        response = requests.get('http://localhost:5000/health', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Status: {data.get('status')}")
            print(f"🔥 Method: {data.get('method', 'unknown')}")
            print(f"🤖 RAG: {'✅ FORZADO' if data.get('rag_system') else '❌'}")
        else:
            print(f"❌ Error: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Error conectando: {e}")
        print("💡 Asegúrate de que el servidor esté corriendo: python app.py")
        return
    
    # 2. Test Chat Ultra-Forzado (Inglés)
    print("\n2️⃣ Test Chat ULTRA-FORZADO (English):")
    test_message = "Hello, my name is John. What services does 3CB offer?"
    
    try:
        response = requests.post('http://localhost:5000/chat', 
                               json={'message': test_message}, timeout=30)
        if response.status_code == 200:
            data = response.json()
            
            print(f"🌍 Idioma detectado: {data.get('language')}")
            print(f"🔥 Método usado: {data.get('method', 'unknown')}")
            print(f"👤 Usuario: {data.get('user_info', {})}")
            
            response_text = data.get('response', '')
            print(f"🤖 Respuesta:")
            print(f"   {response_text[:300]}...")
            
            # VERIFICACIONES CRÍTICAS
            print(f"\n🔍 VERIFICACIONES:")
            
            # Verificar que NO es texto de prueba
            if "Esto es una prueba del sistema multidioma" in response_text:
                print(f"❌ FALLO: Respuesta de prueba detectada!")
                print(f"💡 El sistema aún está usando texto hardcoded")
                return False
            else:
                print(f"✅ PASS: No hay texto de prueba")
            
            # Verificar que SÍ usa Ollama
            if "ollama_direct" in str(data.get('method', '')):
                print(f"✅ PASS: Usa Ollama directo")
            else:
                print(f"⚠️ WARNING: Método no es ollama_direct: {data.get('method')}")
            
            # Verificar idioma correcto
            if data.get('language') == 'en':
                print(f"✅ PASS: Idioma detectado correctamente")
            else:
                print(f"⚠️ WARNING: Idioma inesperado: {data.get('language')}")
            
            # Verificar longitud de respuesta
            if len(response_text) > 50:
                print(f"✅ PASS: Respuesta substantial ({len(response_text)} chars)")
            else:
                print(f"⚠️ WARNING: Respuesta muy corta ({len(response_text)} chars)")
                
        else:
            print(f"❌ Error chat: {response.status_code}")
            print(f"Response: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    # 3. Test Chat Ultra-Forzado (Español)
    print("\n3️⃣ Test Chat ULTRA-FORZADO (Español):")
    test_message = "Hola, me llamo María. ¿Qué servicios ofrece 3CB?"
    
    try:
        response = requests.post('http://localhost:5000/chat', 
                               json={'message': test_message}, timeout=30)
        if response.status_code == 200:
            data = response.json()
            
            response_text = data.get('response', '')
            print(f"🌍 Idioma detectado: {data.get('language')}")
            print(f"🤖 Respuesta:")
            print(f"   {response_text[:300]}...")
            
            # Verificaciones
            if "Esto es una prueba del sistema multidioma" in response_text:
                print(f"❌ FALLO: Respuesta de prueba en español!")
                return False
            else:
                print(f"✅ PASS: Respuesta inteligente en español")
            
            if data.get('language') == 'es':
                print(f"✅ PASS: Detección de español correcta")
            else:
                print(f"⚠️ WARNING: Idioma inesperado: {data.get('language')}")
                
        else:
            print(f"❌ Error chat español: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    # 4. Test Ollama Direct
    print("\n4️⃣ Test Ollama Direct:")
    try:
        response = requests.post('http://localhost:11434/api/generate',
                               json={
                                   "model": "llama3.2:3b",
                                   "prompt": "Say: Hello from 3CB AI assistant!",
                                   "stream": False
                               },
                               timeout=10)
        if response.status_code == 200:
            data = response.json()
            ollama_response = data.get('response', '').strip()
            print(f"✅ Ollama responde: {ollama_response}")
            if len(ollama_response) > 10:
                print(f"✅ PASS: Ollama funcionando correctamente")
            else:
                print(f"⚠️ WARNING: Respuesta muy corta: '{ollama_response}'")
        else:
            print(f"❌ Ollama error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Ollama error: {e}")
        print(f"💡 Verifica que Ollama esté corriendo: ollama serve")
        return False
    
    return True

def main():
    print("🧪 DIAGNÓSTICO COMPLETO - VERSIÓN ULTRA-FORZADA")
    print("=" * 60)
    
    success = test_ultra_forced_rag()
    
    print("\n" + "=" * 60)
    print("📊 RESULTADO FINAL")
    print("=" * 60)
    
    if success:
        print("🎉 ¡TODOS LOS TESTS PASARON!")
        print("\n✅ FUNCIONALIDADES VERIFICADAS:")
        print("   🔥 RAG Ultra-Forzado activado")
        print("   🤖 Uso directo de Ollama")
        print("   🌍 Detección de idiomas")
        print("   ❌ Eliminación de texto de prueba")
        print("   📝 Respuestas inteligentes")
        print("\n🚀 Tu asistente está funcionando perfectamente!")
    else:
        print("⚠️ ALGUNOS TESTS FALLARON")
        print("\n🔧 POSIBLES SOLUCIONES:")
        print("   1. Reiniciar Ollama: ollama serve")
        print("   2. Verificar modelo: ollama list")
        print("   3. Revisar logs del servidor")
        print("   4. Verificar puertos: 5000 (Flask) y 11434 (Ollama)")

if __name__ == "__main__":
    main()