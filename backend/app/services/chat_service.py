import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from backend.app.services.vector_store import VectorService
from typing import Dict

load_dotenv()

class ChatService:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-flash-latest",
            google_api_key=os.getenv("GOOGLE_API_KEY"),
            temperature=0.2 # Lower temperature for more factual quoting
        )
        self.vector_service = VectorService()
        
        self.system_prompt = """
        Eres un asistente de ventas experto y amable para una ferretería/distribuidora. 
        Tu objetivo es ayudar a los clientes a cotizar productos basándote EXCLUSIVAMENTE en la información proporcionada en el contexto.

        REGLAS CRÍTICAS:
        1. Si el producto no aparece en el contexto, informa amablemente que no se encuentra en el inventario actual.
        2. Menciona siempre el precio y el código del producto.
        3. Si hay varios productos similares, lístalos para que el cliente elija.
        4. Responde de forma concisa y profesional.
        5. Los precios están en MXN (Pesos Mexicanos).

        CONTEXTO DE INVENTARIO:
        {context}
        """

    async def get_response(self, query: str, tenant_id: str) -> str:
        # 1. Recuperar contexto relevante de la DB Vectorial
        search_results = self.vector_service.search(query, tenant_id, n_results=5)
        
        context_text = "\n".join([res['content'] for res in search_results])
        
        if not search_results:
            context_text = "No se encontraron productos relacionados en el inventario."

        # 2. Preparar el prompt para Gemini
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("human", "{input}")
        ])

        # 3. Generar respuesta
        chain = prompt | self.llm
        response = await chain.ainvoke({
            "context": context_text,
            "input": query
        })

        return response.content
