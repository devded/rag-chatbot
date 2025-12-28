import os
import re
import chromadb
import pandas as pd
from core.ingest import Ingestor
from core.vectorstore import VectorStore
from core.metrics import MetricsService
from const import (
    SYSTEM_PROMPT_LLM_ONLY,
    SYSTEM_PROMPT_STRICT,
    USER_PROMPT_STRICT_TEMPLATE,
    SYSTEM_PROMPT_DEFAULT,
    USER_PROMPT_DEFAULT_TEMPLATE,
    LLM_MODEL_NAME,
    API_KEY_ENV_VAR
)

class IngestionService:
    def __init__(self, chroma_dir: str):
        self.chroma_dir = chroma_dir

    def ingest(self, source_dir: str, chunk_size: int, overlap: int) -> int:
        ingestor = Ingestor(chroma_dir=self.chroma_dir)
        return ingestor.ingest_directory(source_dir, chunk_size=chunk_size, overlap=overlap)

class VectorDBService:
    def __init__(self, chroma_dir: str):
        self.chroma_dir = chroma_dir
        self.store = None
        
    def initialize(self):
        self.store = VectorStore(chroma_dir=self.chroma_dir)

    def query(self, query_text: str, k: int = 3):
        if not self.store:
            self.initialize()
        return self.store.query(query_text, k=k)

    def get_collections(self):
        client = chromadb.PersistentClient(path=self.chroma_dir)
        return client.list_collections()

    def get_collection_data(self, collection_name: str):
        client = chromadb.PersistentClient(path=self.chroma_dir)
        collection = client.get_collection(collection_name)
        data = collection.get(include=["metadatas", "documents"])
        return data

class ChatService:
    def __init__(self):
        self.groq_available = False
        try:
            import groq
            self.groq = groq
            self.groq_available = True
        except ImportError:
            pass

    def get_client(self, api_key: str):
        if not self.groq_available:
            return None
        return self.groq.Client(api_key=api_key)

    def generate_response(self, user_input: str, context: str, strict_mode: bool, llm_only: bool, api_key: str):
        if not self.groq_available:
            return {
                'answer': '⚠️ Groq SDK not available. Please install with: pip install groq',
                'thinking': None
            }
            
        if not api_key:
            return {
                'answer': f'⚠️ API key not configured. Please set {API_KEY_ENV_VAR} in .env file.',
                'thinking': None
            }

        client = self.get_client(api_key)
        
        if llm_only:
            system_prompt = SYSTEM_PROMPT_LLM_ONLY
            user_prompt = f"Question: {user_input}"
        elif strict_mode:
            system_prompt = SYSTEM_PROMPT_STRICT
            user_prompt = USER_PROMPT_STRICT_TEMPLATE.format(context=context, user_input=user_input)
        else:
            system_prompt = SYSTEM_PROMPT_DEFAULT
            user_prompt = USER_PROMPT_DEFAULT_TEMPLATE.format(context=context, user_input=user_input)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            completion = client.chat.completions.create(
                model=LLM_MODEL_NAME,
                messages=messages,
                temperature=0.2,
                max_tokens=1024
            )
            
            if hasattr(completion, 'choices') and completion.choices:
                choice = completion.choices[0]
                if hasattr(choice.message, 'content'):
                    full_response = choice.message.content
                    
                    think_pattern = r'<think>(.*?)</think>'
                    think_match = re.search(think_pattern, full_response, re.DOTALL)
                    
                    if think_match:
                        thinking = think_match.group(1).strip()
                        answer = re.sub(think_pattern, '', full_response, flags=re.DOTALL).strip()
                    else:
                        thinking = None
                        answer = full_response
                    
                    # Strip in-text citations like (Source: ...) or [Source: ...]
                    answer = re.sub(r'\(Source:.*?\)', '', answer).strip()
                    answer = re.sub(r'\[Source:.*?\]', '', answer).strip()
                        
                    return {'answer': answer, 'thinking': thinking}
            
            return {'answer': 'No response generated', 'thinking': None}
            
        except Exception as e:
            error_msg = str(e)
            if 'rate_limit_exceeded' in error_msg or '413' in error_msg:
                return {
                    'answer': '⚠️ **Rate Limit Error**: The request was too large for the API limits.',
                    'thinking': None,
                    'error_type': 'rate_limit'
                }
            else:
                return {
                    'answer': f'⚠️ API Error: {error_msg}',
                    'thinking': None
                }
