
import chromadb
import os
from const import EMBEDDING_MODEL_NAME

DEFAULT_CHROMA_DIR = os.path.abspath('./chromadb_store')


class VectorStore:
    def __init__(self, chroma_dir: str = DEFAULT_CHROMA_DIR, collection_name: str = 'docs', embedding_model_name: str = EMBEDDING_MODEL_NAME):
        self.client = chromadb.PersistentClient(path=chroma_dir)
        self.collection = None
        self.collection_name = collection_name
        try:
            self.collection = self.client.get_collection(collection_name)
        except Exception:
            # Use default embedding function (ONNX-based, more compatible)
            self.collection = self.client.create_collection(collection_name)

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
