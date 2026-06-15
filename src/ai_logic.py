import requests
import ollama

def comprobar_ollama():
    """Verifica si Ollama está corriendo en la PC local"""
    try:
        # Intentamos contactar al servidor de Ollama (puerto 11434)
        response = requests.get("http://localhost:11434", timeout=1)
        return True if response.status_code == 200 else False
    except:
        return False

import requests
import json

def conversar_con_profesor(historial_mensajes):
    """
    Se conecta a Ollama localmente pasándole todo el historial de la conversación.
    """
    url = "http://localhost:11434/api/chat" 
    # Preparamos los datos estructurados con el historial completo que viene de app.py
    payload = {
        "model": "llama3", # modelo exacto de ia usada (ej: llama3, o uncen, etc.)
        "messages": historial_mensajes, # Historial-memoria
        "stream": False
    }
    
    try:
        respuesta = requests.post(url, json=payload, timeout=30)
        if respuesta.status_code == 200:
            datos = respuesta.json()
            # Extraccion de texto que responde la IA dentro de la estructura de chat
            return datos["message"]["content"]
        else:
            return f"Error del servidor Ollama (Código {respuesta.status_code})"
    except requests.exceptions.RequestException as e:
        return f"No se pudo conectar con Ollama. ¿Está encendido en tu PC? Error: {e}"