from backend.app.services.file_processor import FileProcessor
from backend.app.services.vector_store import VectorService
import os

def test_flow():
    # 1. Setup
    file_path = "convertcsv.md"
    tenant_id = "tenant_test_001"
    vector_service = VectorService(persist_directory="./backend/test_db")
    
    print(f"--- Procesando archivo: {file_path} ---")
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # 2. Process
    processed_docs = FileProcessor.process_inventory(content, "md", tenant_id)
    print(f"Total productos procesados: {len(processed_docs)}")
    
    # 3. Index (Limit to first 100 for test)
    print("Indexando en ChromaDB...")
    vector_service.add_documents(processed_docs[:100])
    
    # 4. Search
    query = "aceite multiusos"
    print(f"--- Buscando: '{query}' para el tenant: {tenant_id} ---")
    results = vector_service.search(query, tenant_id, n_results=3)
    
    for res in results:
        print(f"Resultado: {res['content']} (Distancia: {res['distance']})")

if __name__ == "__main__":
    test_flow()
