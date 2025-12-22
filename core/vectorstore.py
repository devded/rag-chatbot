
import chromadb
import os
from const import EMBEDDING_MODEL_NAME
from .embeddings import get_embedding_function

DEFAULT_CHROMA_DIR = os.path.abspath('./chromadb_store')


class VectorStore:
    def __init__(self, chroma_dir: str = DEFAULT_CHROMA_DIR, collection_name: str = 'docs', embedding_model_name: str = EMBEDDING_MODEL_NAME):
        self.client = chromadb.PersistentClient(path=chroma_dir)
        self.collection = None
        self.collection_name = collection_name
        self.embedding_function = get_embedding_function(embedding_model_name)
        
        try:
            self.collection = self.client.get_or_create_collection(name=collection_name, embedding_function=self.embedding_function)
        except Exception as e:
            if "Embedding function conflict" in str(e):
                print(f"Warning: Embedding function conflict detected. Recreating collection '{collection_name}'...")
                self.client.delete_collection(name=collection_name)
                self.collection = self.client.create_collection(name=collection_name, embedding_function=self.embedding_function)
            else:
                raise e

    def query(self, text: str, k: int = 5):
        res = self.collection.query(query_texts=[text], n_results=k)
        # results contain 'documents', 'metadatas', 'distances', 'ids'
        items = []
        for idx in range(len(res['ids'][0])):
            items.append({
                'id': res['ids'][0][idx],
                'document': res['documents'][0][idx],
                'metadata': res['metadatas'][0][idx],
                'distance': res['distances'][0][idx]
            })
        return items
