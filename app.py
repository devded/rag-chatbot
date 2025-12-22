import os
# Fix for huggingface/tokenizers parallelism warning
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import streamlit as st
from dotenv import load_dotenv
from services import IngestionService, VectorDBService, ChatService, MetricsService
from ui.sidebar import SidebarUI
from ui.chat import ChatUI
from ui.inspector import InspectorUI
from const import (
    APP_TITLE,
    LAYOUT,
    SIDEBAR_STATE,
    CUSTOM_CSS
)

# Load environment variables from .env
load_dotenv()

# Page config
st.set_page_config(
    page_title=APP_TITLE,
    layout=LAYOUT,
    initial_sidebar_state=SIDEBAR_STATE,
    menu_items={}
)

# Custom CSS for modern UI
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Initialize Services
if 'services' not in st.session_state:
    st.session_state.services = {
        'chat_service': ChatService(),
        'ingestion_service': None, # Initialized when dir is known or default
        'vector_service': VectorDBService(chroma_dir='./chromadb_store'), # Default
        'metrics_service': MetricsService(data_dir='./data')
    }

services = st.session_state.services

# Header
col1, col2 = st.columns([0.8, 0.2], gap='large')
with col1:
    st.title('🤖 RAG Chatbot')
    st.markdown('Ask questions about your documents using AI-powered retrieval')

# Render Sidebar and get current page
sidebar_ui = SidebarUI(services)
page = sidebar_ui.render()

# Render Main Content
if page == "Chat":
    chat_ui = ChatUI(services)
    chat_ui.render()
elif page == "DB Inspector":
    inspector_ui = InspectorUI(services)
    inspector_ui.render()

