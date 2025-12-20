
import os
from tqdm import tqdm
import chromadb
from .utils import load_documents_from_dir, chunk_text
from const import EMBEDDING_MODEL_NAME


DEFAULT_CHROMA_DIR = os.path.abspath('./chromadb_store')


class Ingestor:
    def __init__(self, chroma_dir: str = DEFAULT_CHROMA_DIR, embedding_model_name: str = EMBEDDING_MODEL_NAME):
        self.client = chromadb.PersistentClient(path=chroma_dir)
        self.model_name = embedding_model_name

    def create_or_get_collection(self, name: str = 'docs'):
        try:
            col = self.client.get_collection(name)
            return col
        except Exception:
            # Use default embedding function (ONNX-based, more compatible)
            return self.client.create_collection(name)

    def ingest_directory(self, directory: str, collection_name: str = 'docs', chunk_size: int = 512, overlap: int = 64):
        docs = load_documents_from_dir(directory)
        collection = self.create_or_get_collection(collection_name)

        to_upsert = []
        for d in tqdm(docs, desc='Files'):
            chunks = chunk_text(d['text'], chunk_size=chunk_size, overlap=overlap)
            for i, c in enumerate(chunks):
                uid = f"{d['id']}_chunk_{i}"
                to_upsert.append({
                    'id': uid,
                    'metadata': {**d['meta'], 'source_id': d['id'], 'chunk_index': i},
                    'document': c
                })

        # chromadb Client collection expects lists of ids, documents, metadatas
        ids = [x['id'] for x in to_upsert]
        documents = [x['document'] for x in to_upsert]
        metadatas = [x['metadata'] for x in to_upsert]

        collection.add(ids=ids, documents=documents, metadatas=metadatas)
        # persist
        try:
            self.client.persist()
        except Exception:
            pass
        return len(ids)


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--dir', required=True, help='Directory with PDF/TXT files to ingest')
    parser.add_argument('--chroma-dir', default=DEFAULT_CHROMA_DIR)
    args = parser.parse_args()

    ing = Ingestor(chroma_dir=args.chroma_dir)
    n = ing.ingest_directory(args.dir)
    print(f'Indexed {n} chunks')
