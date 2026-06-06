import asyncio
from backend.app.services.chat_service import ChatService
import os

async def test_chat():
    print("--- Iniciando Chatbot (RAG + Gemini) ---")
    chat_service = ChatService()
    tenant_id = "tenant_test_001" # El mismo que usamos en la ingesta
    
    queries = [
        "Hola, ¿tienes aceite multiusos y cuánto cuesta?",
        "¿Qué abrazaderas tienes disponibles?",
        "¿Cuál es el precio del producto con código 13470?"
    ]

    for q in queries:
        print(f"\nCliente: {q}")
        response = await chat_service.get_response(q, tenant_id)
        print(f"Chatbot: {response}")

if __name__ == "__main__":
    asyncio.run(test_chat())
