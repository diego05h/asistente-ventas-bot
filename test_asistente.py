#!/usr/bin/env python3
"""
Script de prueba para verificar que el asistente virtual funciona correctamente
"""
import requests
import json

def test_asistente():
    print("🧪 Probando Asistente Virtual 3CB...")
    
    base_url = "http://localhost:5000"
    
    # Test 1: Health Check
    print("\n1. Probando health check...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Health check OK")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {e}")
    
    # Test 2: Chat endpoint
    print("\n2. Probando endpoint de chat...")
    try:
        test_message = "Hola, me llamo Juan Pérez, mi email es juan@test.com, ¿cuál es su horario de atención?"
        
        response = requests.post(
            f"{base_url}/chat",
            json={"message": test_message},
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Chat endpoint OK")
            print(f"🤖 Respuesta: {data.get('response', 'N/A')[:100]}...")
        else:
            print(f"❌ Chat failed: {response.status_code}")
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"❌ Chat error: {e}")
    
    print("\n🎯 Tests completados")

if __name__ == "__main__":
    test_asistente()