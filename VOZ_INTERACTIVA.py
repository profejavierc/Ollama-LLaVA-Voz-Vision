import urllib.request
import json
import base64
import os
import subprocess

def hablar(texto):
    """Utiliza el motor de voz nativo de Windows (PowerShell) para hablar."""
    texto_limpio = texto.replace('"', "'").replace("\n", " ").replace("\r", " ")
    comando = f'Add-Type -AssemblyName System.speech; $speak = New-Object System.Speech.Synthesis.SpeechSynthesizer; $speak.Speak("{texto_limpio}")'
    subprocess.run(["powershell", "-Command", comando], capture_output=True)

def chat_interactivo_voz():
    print("=== CHAT DE VISIÓN CON VOZ ===")
    hablar("Bienvenido al chat de visión con voz. Por favor, escribe el nombre de la imagen.")
    
    archivo_imagen = input("\nIntroduce el nombre de la imagen (ej: javi.png): ").strip()
    
    if not os.path.exists(archivo_imagen):
        msg = f"No encuentro la imagen {archivo_imagen}. Asegúrate de que esté en esta carpeta."
        print(msg)
        hablar(msg)
        return

    try:
        with open(archivo_imagen, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
    except Exception as e:
        print(f"Error al leer la imagen: {e}")
        return

    hablar(f"Imagen {archivo_imagen} cargada. ¿Qué quieres saber sobre ella?")
    
    while True:
        print("\n" + "="*30)
        pregunta = input("Tú (escribe 'salir' para terminar): ").strip()
        
        if pregunta.lower() in ["salir", "exit", "quit"]:
            hablar("Hasta luego. Cerrando el chat de voz.")
            break
            
        if not pregunta:
            continue

        # Reforzamos el idioma español en la pregunta interna
        pregunta_reforzada = pregunta + " (Responde siempre en español de forma obligatoria)."
        
        hablar(f"Procesando.")
        print("Analizando...")

        try:
            url = "http://localhost:11434/api/generate"
            payload = {
                "model": "llava-es-cpu",
                "prompt": pregunta_reforzada,
                "images": [encoded_string],
                "stream": False
            }

            data = json.dumps(payload).encode('utf-8')
            req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
            
            with urllib.request.urlopen(req, timeout=120) as response:
                result = json.loads(response.read().decode('utf-8'))
                respuesta = result.get("response", "No pude obtener una respuesta.")
                
                print("\nLLaVA:", respuesta)
                hablar(respuesta)
                
        except Exception as e:
            error_msg = f"Error al conectar con Ollama: {str(e)}"
            print(error_msg)
            hablar(error_msg)

if __name__ == "__main__":
    chat_interactivo_voz()
