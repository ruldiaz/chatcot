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
        Adds documents to the vector store with batching and logging.
        """
        if not documents:
            return

        total = len(documents)
        batch_size = 100
        print(f"Starting indexing of {total} documents in batches of {batch_size}...")

        for i in range(0, total, batch_size):
            batch = documents[i : i + batch_size]
            
            ids = []
            for j, doc in enumerate(batch):
                sku = doc['metadata'].get('sku', 'no_sku')
                ids.append(f"{doc['metadata']['tenant_id']}_{sku}_{i+j}")
            
            contents = [doc['content'] for doc in batch]
            metadatas = [doc['metadata'] for doc in batch]
            
            self.collection.upsert(
                ids=ids,
                documents=contents,
                metadatas=metadatas
            )
            print(f"Indexed {min(i + batch_size, total)}/{total} documents...")
        
        print("Indexing complete.")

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
