from typing import List
from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from langchain_huggingface import HuggingFaceEmbeddings
from const import EMBEDDING_MODEL_NAME

class LangChainEmbeddingAdapter(EmbeddingFunction):
    """
    Adapter to make LangChain Embeddings compatible with ChromaDB's EmbeddingFunction interface.
    """
    def __init__(self, langchain_embeddings):
        self.embeddings = langchain_embeddings

    def __call__(self, input: Documents) -> Embeddings:
        # ChromaDB expects a list of embeddings
        return self.embeddings.embed_documents(input)

def get_embedding_function(model_name: str = EMBEDDING_MODEL_NAME) -> EmbeddingFunction:
    """
    Returns a ChromaDB-compatible embedding function using LangChain's HuggingFaceEmbeddings.
    """
    print(f"Loading embedding model: {model_name} via LangChain...")
    embeddings = HuggingFaceEmbeddings(model_name=model_name)
    return LangChainEmbeddingAdapter(embeddings)
