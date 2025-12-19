import streamlit as st
import os
from services import IngestionService, VectorDBService
from const import API_KEY_ENV_VAR

def render_sidebar(services):
    with st.sidebar:
        st.header('⚙️ Settings')
        page = st.radio("Navigation", ["Chat", "DB Inspector"])
        
        if page == "Chat":
            # API Key Management
            with st.expander('🔑 Groq API Key', expanded=False):
                api_key = os.getenv(API_KEY_ENV_VAR)
                if api_key:
                    st.success('✅ Loaded from .env file')
                    st.caption(f'Key: {api_key[:20]}...')
                else:
                    st.warning('⚠️ No API key found in .env')
                    new_key = st.text_input('Enter Groq API Key', type='password', help='Will use .env if not provided')
                    if new_key:
                        os.environ[API_KEY_ENV_VAR] = new_key
                        st.success('API key set for this session')
            
            st.divider()
            
            # RAG Settings
            with st.expander('🎛️ RAG Settings', expanded=False):
                strict_mode = st.checkbox(
                    'Strict Mode (Answer only from documents)',
                    value=True,
                    help='When enabled, the chatbot will refuse to answer questions not covered in your documents'
                )
                st.session_state['strict_mode'] = strict_mode
                
                llm_only = st.checkbox(
                    'LLM Only Mode (Do not use documents)',
                    value=False,
                    help='When enabled, the chatbot will answer from its own knowledge base without searching your documents'
                )
                st.session_state['llm_only'] = llm_only
            
            st.divider()
            
            # Document Ingestion
            with st.expander('📚 Document Ingestion', expanded=True):
                chroma_dir = st.text_input('ChromaDB Directory', value='./chromadb_store', help='Path to store embeddings')
                source_dir = st.text_input('Data Directory', value='data', help='Directory with PDF/TXT/CSV/Image files')
                
                # Update service with new chroma_dir if changed
                # We update the services in the session state indirectly by updating the mutable dictionary passed in
                services['vector_service'] = VectorDBService(chroma_dir=chroma_dir)
                services['ingestion_service'] = IngestionService(chroma_dir=chroma_dir)
                
                col1, col2 = st.columns(2)
                with col1:
                    chunk_size = st.number_input('Chunk Size', value=512, step=64, min_value=128)
                with col2:
                    overlap = st.number_input('Overlap', value=64, step=16, min_value=0)
                
                if st.button('📤 Ingest Documents', width='stretch', type='secondary'):
                    if not os.path.isdir(source_dir):
                        st.error(f'❌ Directory not found: {source_dir}')
                    else:
                        with st.spinner('⏳ Indexing documents...'):
                            try:
                                n = services['ingestion_service'].ingest(source_dir, chunk_size, overlap)
                                st.success(f'✅ Successfully indexed {n} chunks')
                            except Exception as e:
                                st.error(f'Error: {str(e)[:100]}')
            
            st.divider()
            st.caption('💡 Tip: Place your PDF/TXT/CSV/Image files in the "data" folder and click "Ingest Documents"')
            
        return page
