from fastapi import FastAPI, UploadFile, File, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os

from backend.app.services.file_processor import FileProcessor
from backend.app.services.vector_store import VectorService
from backend.app.services.chat_service import ChatService

app = FastAPI(title="Multi-Tenant RAG Chatbot API")

# Setup CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Services Initialization
vector_service = VectorService()
chat_service = ChatService()

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def read_root():
    return {"status": "online", "message": "Multi-Tenant RAG Chatbot API is running"}

@app.post("/upload-inventory")
async def upload_inventory(
    file: UploadFile = File(...), 
    x_tenant_id: str = Header(...)
):
    """
    Endpoint to upload an inventory file (MD or CSV).
    The file is processed and indexed in the vector store for the specific tenant.
    """
    content = await file.read()
    file_extension = file.filename.split(".")[-1].lower()
    
    if file_extension not in ["md", "csv"]:
        raise HTTPException(status_code=400, detail="Only .md and .csv files are supported")
    
    try:
        processed_docs = FileProcessor.process_inventory(
            content.decode("utf-8"), 
            file_extension, 
            x_tenant_id
        )
        if not processed_docs:
            raise ValueError("No se pudieron procesar filas del archivo. Verifica el formato.")
            
        vector_service.add_documents(processed_docs)
        return {
            "message": f"Inventory uploaded successfully for tenant {x_tenant_id}",
            "products_processed": len(processed_docs)
        }
    except Exception as e:
        import traceback
        print(f"ERROR UPLOAD: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")

@app.post("/chat")
async def chat(
    request: ChatRequest, 
    x_tenant_id: str = Header(...)
):
    """
    Main chat endpoint. Uses RAG to answer customer queries.
    """
    try:
        response = await chat_service.get_response(request.message, x_tenant_id)
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
