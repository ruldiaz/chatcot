import chromadb
from chromadb.config import Settings
from typing import List, Dict
import os

class VectorService:
    def __init__(self, persist_directory: str = "./backend/db"):
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_or_create_collection(
            name="inventory_collection",
            metadata={"hnsw:space": "cosine"} # Using cosine similarity
        )

    def add_documents(self, documents: List[Dict]):
        """
        Adds documents to the vector store.
        Expects format: [{"content": str, "metadata": dict}]
        """
        ids = [f"{doc['metadata']['tenant_id']}_{doc['metadata']['sku']}" for doc in documents]
        contents = [doc['content'] for doc in documents]
        metadatas = [doc['metadata'] for doc in documents]
        
        # In a real scenario, we'd use an embedding function here.
        # ChromaDB by default uses sentence-transformers if not specified.
        self.collection.add(
            ids=ids,
            documents=contents,
            metadatas=metadatas
        )

    def search(self, query: str, tenant_id: str, n_results: int = 5) -> List[Dict]:
        """
        Searches for products filtering by tenant_id.
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
            where={"tenant_id": tenant_id} # Critical for Multi-tenancy
        )
        
        # Format results for easier consumption
        formatted_results = []
        for i in range(len(results['documents'][0])):
            formatted_results.append({
                "content": results['documents'][0][i],
                "metadata": results['metadatas'][0][i],
                "distance": results['distances'][0][i]
            })
        return formatted_results
