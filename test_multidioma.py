#!/usr/bin/env python3
"""
Script de prueba para verificar la funcionalidad multidioma del asistente virtual
"""

import requests
import json
import time

# URL del servidor
BASE_URL = "http://127.0.0.1:5000"

# Pruebas en diferentes idiomas
pruebas = [
    {
        "idioma": "Español",
        "mensaje": "Hola, necesito información sobre los servicios de su empresa",
        "idioma_codigo": "es"
    },
    {
        "idioma": "Inglés", 
        "mensaje": "Hello, I need information about your company services",
        "idioma_codigo": "en"
    },
    {
        "idioma": "Francés",
        "mensaje": "Bonjour, j'ai besoin d'informations sur vos services",
        "idioma_codigo": "fr"
    },
    {
        "idioma": "Portugués",
        "mensaje": "Olá, preciso de informações sobre seus serviços",
        "idioma_codigo": "pt"
    }
]

def probar_idioma(idioma, mensaje, idioma_codigo):
    """Prueba un idioma específico"""
    print(f"\n{'='*60}")
    print(f"🧪 PRUEBA EN {idioma.upper()}")
    print(f"{'='*60}")
    print(f"📝 Mensaje: {mensaje}")
    
    try:
        # Enviar solicitud
        response = requests.post(
            f"{BASE_URL}/chat",
            headers={"Content-Type": "application/json"},
            json={"message": mensaje},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"✅ Éxito - Status: {response.status_code}")
            print(f"🌍 Idioma detectado: {data.get('language', 'N/A')}")
            print(f"📋 Idioma esperado: {idioma_codigo}")
            
            # Verificar detección de idioma
            idioma_detectado = data.get('language', '')
            if idioma_detectado == idioma_codigo:
                print(f"✅ Detección de idioma: CORRECTA")
            else:
                print(f"❌ Detección de idioma: INCORRECTA (esperado: {idioma_codigo}, detectado: {idioma_detectado})")
            
            # Mostrar respuesta
            respuesta = data.get('response', '')
            print(f"🤖 Respuesta del bot:")
            print(f"   {respuesta}")
            
            # Verificar saludo en el idioma correcto
            saludos_esperados = {
                'es': '¡Hola',
                'en': 'Hello', 
                'fr': 'Bonjour',
                'pt': 'Olá'
            }
            
            saludo_esperado = saludos_esperados.get(idioma_codigo, '')
            if saludo_esperado in respuesta:
                print(f"✅ Saludo en idioma correcto: {saludo_esperado}")
            else:
                print(f"⚠️ No se detectó saludo en {idioma_codigo}")
            
            print(f"📊 Metadatos del usuario:")
            user_info = data.get('user_info', {})
            print(f"   - Consulta: {user_info.get('consulta', 'N/A')}")
            print(f"   - Email: {user_info.get('email', 'N/A')}")
            print(f"   - Nombre: {user_info.get('nombre', 'N/A')}")
            print(f"   - Idioma: {user_info.get('idioma', 'N/A')}")
            
        else:
            print(f"❌ Error - Status: {response.status_code}")
            print(f"Respuesta: {response.text}")
            
    except Exception as e:
        print(f"❌ Error en la prueba: {e}")

def main():
    """Función principal"""
    print("🚀 INICIANDO PRUEBAS DEL SISTEMA MULTIIDIOMA")
    print("="*60)
    
    # Verificar que el servidor esté funcionando
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Servidor funcionando correctamente")
        else:
            print("⚠️ Servidor con problemas")
    except:
        print("❌ No se puede conectar al servidor")
        return
    
    # Ejecutar pruebas
    for prueba in pruebas:
        probar_idioma(
            prueba["idioma"], 
            prueba["mensaje"], 
            prueba["idioma_codigo"]
        )
        time.sleep(1)  # Pausa entre pruebas
    
    print(f"\n{'='*60}")
    print("🏁 PRUEBAS COMPLETADAS")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()