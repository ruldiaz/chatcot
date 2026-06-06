import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv(dotenv_path="backend/.env")
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key or api_key == "tu_api_key_aqui":
    print("Error: API Key no configurada correctamente en backend/.env")
else:
    genai.configure(api_key=api_key)
    print("Modelos disponibles:")
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(m.name)
    except Exception as e:
        print(f"Error al listar modelos: {e}")
