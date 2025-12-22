import streamlit as st
import os
from services import IngestionService, VectorDBService
from const import API_KEY_ENV_VAR

class SidebarUI:
    def __init__(self, services):
        self.services = services

    def render(self):
        with st.sidebar:
            st.header('⚙️ Settings')
            page = st.radio("Navigation", ["Chat", "DB Inspector"])
            
            if page == "Chat":
                self._render_api_key_section()
                st.divider()
                self._render_rag_settings()
                st.divider()
                self._render_ingestion_section()
                st.divider()
                self._render_metrics_section()
                st.divider()
                st.caption('💡 Tip: Place your PDF/TXT/CSV/Image files in the "data" folder and click "Ingest Documents"')
            
            return page

    def _render_api_key_section(self):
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

    def _render_rag_settings(self):
        # RAG Settings
        with st.expander('🎛️ RAG Settings', expanded=False):
            mode_options = ["Strict RAG", "Default (RAG)", "LLM Only"]
            
            if 'rag_mode' not in st.session_state:
                st.session_state.rag_mode = "Strict RAG"
            
            st.radio(
                "Response Mode",
                options=mode_options,
                key="rag_mode",
                help="Strict: Only docs. Default: Docs + General. LLM Only: No docs."
            )

    def _render_ingestion_section(self):
        # Document Ingestion
        with st.expander('📚 Document Ingestion', expanded=True):
            chroma_dir = st.text_input('ChromaDB Directory', value='./chromadb_store', help='Path to store embeddings')
            source_dir = st.text_input('Data Directory', value='data', help='Directory with PDF/TXT/CSV/Image files')
            
            # Update service with new chroma_dir if changed
            self.services['vector_service'] = VectorDBService(chroma_dir=chroma_dir)
            self.services['ingestion_service'] = IngestionService(chroma_dir=chroma_dir)
            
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
                            n = self.services['ingestion_service'].ingest(source_dir, chunk_size, overlap)
                            st.success(f'✅ Successfully indexed {n} chunks')
                        except Exception as e:
                            st.error(f'Error: {str(e)[:100]}')

    def _render_metrics_section(self):
        # Metrics Display
        with st.expander('📊 Quantitative Metrics', expanded=False):
            if 'metrics_service' in self.services:
                stats = self.services['metrics_service'].get_aggregate_stats()
                
                c1, c2 = st.columns(2)
                c1.metric("Total Requests", stats['total_requests'])
                c2.metric("Success Rate", f"{stats['success_rate']}%")
                
                c3, c4 = st.columns(2)
                c3.metric("Avg Response", f"{stats['avg_response_time']}s")
                c4.metric("Pos. Feedback", f"{stats['positive_feedback_rate']}%")
                
                if st.button("🔄 Refresh Stats"):
                    st.rerun()
            else:
                st.caption("Metrics service not available")
