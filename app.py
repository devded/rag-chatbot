import os

# Suppress HuggingFace tokenizers parallelism warning
os.environ['TOKENIZERS_PARALLELISM'] = 'false'

import streamlit as st
from ingest import Ingestor
from vectorstore import VectorStore
from dotenv import load_dotenv
import re
import chromadb
import pandas as pd

# Load environment variables from .env
load_dotenv()

# Optional: use Groq SDK for LLM responses
try:
    import groq
    GROQ_AVAILABLE = True
except Exception:
    GROQ_AVAILABLE = False

# Page config
st.set_page_config(
    page_title='RAG Chatbot',
    layout='wide',
    initial_sidebar_state='expanded',
    menu_items={}
)

# Custom CSS for modern UI
st.markdown(r"""
<style>
    /* General body and font styles */
    body {
        font-family: 'Inter', sans-serif; /* A more modern font */
    }

    /* Main container and header */
    .main .block-container {
        padding-top: 2rem;
    }
    h1 {
        font-weight: 700;
        color: #111827; /* Darker text for better contrast */
    }

    /* Chat message styling for a cleaner look */
    .stChatMessage {
        padding: 1.25rem;
        border-radius: 0.75rem;
        margin: 1rem 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        border: 1px solid #e5e7eb;
    }

    /* Custom boxes for thinking, response, and sources */
    .thinking-box, .response-box, .sources-box {
        padding: 1rem 1.25rem;
        margin: 1rem 0;
        border-radius: 0.5rem;
        border-left-width: 4px;
    }
    .thinking-box {
        background-color: #fefce8;
        border-left-color: #facc15;
        color: #713f12;
    }
    .response-box {
        background-color: #f0fdf4;
        border-left-color: #4ade80;
        color: #166534;
    }
    .sources-box {
        background-color: #eff6ff;
        border-left-color: #60a5fa;
        color: #1e40af;
    }

    /* General button styling */
    .stButton>button {
        border-radius: 0.5rem;
        font-weight: 600;
        padding: 0.5rem 1rem;
    }
    
    /* Primary button for emphasis */
    .stButton>button[kind="primary"] {
        background-color: #2563eb;
        color: white;
    }

    /* Expander styling for a card-like feel */
    .stExpander {
        border: 1px solid #e5e7eb;
        border-radius: 0.75rem;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }
    .stExpander summary {
        font-weight: 600;
        font-size: 0.9rem;
        padding: 0.5rem 1rem;
    }

    /* Styling for the DB Inspector page */
    div[data-testid="stExpander"] div[data-testid="stVerticalBlock"] {
        padding-left: 1rem;
        padding-right: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Header
col1, col2 = st.columns([0.8, 0.2], gap='large')
with col1:
    st.title('🤖 RAG Chatbot')
    st.markdown('Ask questions about your documents using AI-powered retrieval')

# Sidebar
with st.sidebar:
    st.header('⚙️ Settings')
    page = st.radio("Navigation", ["Chat", "DB Inspector"])
    
    if page == "Chat":
        # API Key Management
        with st.expander('🔑 Groq API Key', expanded=False):
            api_key = os.getenv('GROQ_API_KEY')
            if api_key:
                st.success('✅ Loaded from .env file')
                st.caption(f'Key: {api_key[:20]}...')
            else:
                st.warning('⚠️ No API key found in .env')
                new_key = st.text_input('Enter Groq API Key', type='password', help='Will use .env if not provided')
                if new_key:
                    os.environ['GROQ_API_KEY'] = new_key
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
                            ing = Ingestor(chroma_dir=chroma_dir)
                            n = ing.ingest_directory(source_dir, chunk_size=chunk_size, overlap=overlap)
                            st.success(f'✅ Successfully indexed {n} chunks')
                        except Exception as e:
                            st.error(f'Error: {str(e)[:100]}')
        
        st.divider()
        st.caption('💡 Tip: Place your PDF/TXT/CSV/Image files in the "data" folder and click "Ingest Documents"')

if page == "Chat":
    # Initialize session state
    if 'messages' not in st.session_state:
        st.session_state.messages = []

    if 'chroma_dir' not in st.session_state:
        st.session_state.chroma_dir = './chromadb_store'

    if 'last_processed' not in st.session_state:
        st.session_state.last_processed = None

    # This will fail if the chat page is not active, so we get it from the state if it exists
    if 'chroma_dir' in locals():
        st.session_state.chroma_dir = chroma_dir
    else:
        chroma_dir = st.session_state.chroma_dir


    # Initialize vector store
    try:
        store = VectorStore(chroma_dir=chroma_dir)
    except Exception as e:
        st.error(f'❌ Error initializing vector store: {e}')
        st.stop()

    # Chat display area
    st.subheader('💬 Conversation')

    # Display chat history
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.messages:
            if msg['role'] == 'user':
                with st.chat_message('user', avatar='👤'):
                    st.markdown(msg['content'])
            else:
                with st.chat_message('assistant', avatar='🤖'):
                    # Display thinking if available
                    thinking = msg.get('thinking', '')
                    answer = msg.get('answer', msg.get('content', ''))
                    sources = msg.get('sources', [])
                    
                    # Show thinking in a collapsible dropdown
                    if thinking:
                        with st.expander('🤔 View Thinking Process', expanded=False):
                            st.markdown(thinking)
                    
                    # Show the answer
                    if answer:
                        st.markdown(answer)
                    
                    # Show sources in a collapsible dropdown
                    if sources:
                        with st.expander('📖 View Sources', expanded=False):
                            for i, source in enumerate(sources, 1):
                                st.markdown(f"**{i}. {source.get('source', 'Unknown')}**")
                                st.caption(source.get('text', '')[:200] + '...')

    st.divider()

    # User input area
    st.subheader('Ask a Question')
    
    # Use a form to enable Enter key submission
    with st.form(key='chat_form', clear_on_submit=True):
        col1, col2 = st.columns([5, 1])

        with col1:
            user_input = st.text_input(
                'Your question:',
                placeholder='Type your question about the documents...',
                label_visibility='collapsed',
                key='user_input'
            )

        with col2:
            send_button = st.form_submit_button('➤ Send', width='stretch', type='primary')

    # Process user input only once
    if send_button and user_input:
        # Add user message to history
        st.session_state.messages.append({'role': 'user', 'content': user_input})
        st.session_state.last_processed = user_input
        
        # Query vector store
        results = []
        llm_only = st.session_state.get('llm_only', False)
        
        if not llm_only:
            with st.spinner('🔍 Searching documents...'):
                try:
                    results = store.query(user_input, k=3)  # Reduced from 5 to 3 to avoid token limits
                except Exception as e:
                    st.error(f'❌ Error querying documents: {e}')
                    st.stop()
        
        # Prepare context and sources with token management
        context_parts = []
        sources = []
        max_context_chars = 6000  # Limit context to ~2000 chars to stay within token limits
        current_chars = 0
        
        for r in results:
            source = r['metadata'].get('source', 'Unknown') if r['metadata'] else r['id']
            doc_text = r['document']
            
            # Truncate document if needed to fit within limit
            if current_chars + len(doc_text) > max_context_chars:
                remaining = max_context_chars - current_chars
                if remaining > 100:  # Only add if we have at least 100 chars left
                    doc_text = doc_text[:remaining] + '...'
                else:
                    break  # Stop adding more documents
            
            context_parts.append(f"Source: {source}\nText: {doc_text}")
            sources.append({'source': source, 'text': r['document']})  # Keep full text for sources display
            current_chars += len(doc_text)
            
            if current_chars >= max_context_chars:
                break
        
        context = '\n\n'.join(context_parts)
        
        # Get answer from Groq
        answer = None
        thinking = None
        
        if os.getenv('GROQ_API_KEY') and GROQ_AVAILABLE:
            with st.spinner('🤖 Generating response...'):
                try:
                    client = groq.Client(api_key=os.getenv('GROQ_API_KEY'))
                    
                    # Check strict mode setting
                    strict_mode = st.session_state.get('strict_mode', True)
                    llm_only = st.session_state.get('llm_only', False)
                    
                    if llm_only:
                        system_prompt = """You are a helpful assistant. Answer the question based on your general knowledge.
Format your response:
- Show your reasoning in <think></think> tags
- Then provide your answer"""
                        
                        user_prompt = f"Question: {user_input}"
                    
                    elif strict_mode:
                        system_prompt = """You are a RAG (Retrieval-Augmented Generation) assistant. Your role is to answer questions ONLY based on the provided context from documents.

CRITICAL RULES:
1. ONLY use information from the provided context
2. If the answer is NOT in the context, you MUST say "I cannot answer this question based on the provided documents"
3. DO NOT use your general knowledge or training data
4. ALWAYS cite the specific source when answering
5. If the context is irrelevant to the question, clearly state that

Format your response:
- Show your reasoning in <think></think> tags
- Then provide your answer
- Always mention which sources you used"""
                        
                        user_prompt = f"""Context from documents:
{context}

Question: {user_input}

Instructions:
1. First, check if the context contains information relevant to the question
2. Show your thinking process in <think></think> tags
3. If the information IS in the context: provide a clear answer citing the sources
4. If the information IS NOT in the context: respond with "I cannot answer this question based on the provided documents. The available documents discuss [brief summary of what the documents contain], but do not contain information about [the question topic]."

Remember: DO NOT use external knowledge. ONLY answer from the provided context."""
                    else:
                        system_prompt = """You are a helpful assistant with access to document context. Prefer information from the provided documents, but you can use general knowledge if needed.

Format your response:
- Show your reasoning in <think></think> tags
- Then provide your answer
- Cite sources when using document information"""
                        
                        user_prompt = f"""Context from documents:
{context}

Question: {user_input}

Show your thinking in <think></think> tags, then provide a clear answer. Prefer information from the context above, but you may use general knowledge if the documents don't contain the answer. Always cite sources when using document information."""
                    
                    messages = [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ]
                    
                    completion = client.chat.completions.create(
                        model='qwen/qwen3-32b',
                        messages=messages,
                        temperature=0.2,
                        max_tokens=1024
                    )
                    
                    # Extract response
                    if hasattr(completion, 'choices') and completion.choices:
                        choice = completion.choices[0]
                        if hasattr(choice.message, 'content'):
                            full_response = choice.message.content
                            
                            # Parse thinking and answer
                            think_pattern = r'<think>(.*?)</think>'
                            think_match = re.search(think_pattern, full_response, re.DOTALL)
                            
                            if think_match:
                                thinking = think_match.group(1).strip()
                                answer = re.sub(think_pattern, '', full_response, flags=re.DOTALL).strip()
                            else:
                                answer = full_response
                except Exception as e:
                    error_msg = str(e)
                    if 'rate_limit_exceeded' in error_msg or '413' in error_msg:
                        answer = '⚠️ **Rate Limit Error**: The request was too large for the API limits.\n\n'
                        answer += '**Suggestions:**\n'
                        answer += '- Try asking a more specific question\n'
                        answer += '- The system has automatically reduced context size\n'
                        answer += '- Wait a moment and try again\n\n'
                        answer += '**Relevant context from documents:**\n\n'
                        answer += '\n\n'.join([f"**{s['source']}**\n{s['text'][:200]}..." for s in sources[:2]])
                    else:
                        answer = f'⚠️ API Error: {error_msg}\n\nContext from documents:\n{context[:500]}'
        else:
            if not os.getenv('GROQ_API_KEY'):
                answer = '⚠️ API key not configured. Please set GROQ_API_KEY in .env file.\n\nRelevant context:'
            else:
                answer = '⚠️ Groq SDK not available. Please install with: pip install groq'
            answer += '\n\n' + '\n\n'.join([f"**{s['source']}**\n{s['text'][:300]}" for s in sources[:3]])
        
        # Add bot message with structured data
        st.session_state.messages.append({
            'role': 'bot',
            'content': answer,
            'thinking': thinking,
            'answer': answer if not thinking else answer,
            'sources': sources
        })
        
        st.rerun()

elif page == "DB Inspector":
    st.header("🔍 Vector DB Inspector")
    chroma_dir_inspector = st.text_input('ChromaDB Directory', value='./chromadb_store', help='Path to inspect', key='inspector_chroma_dir')

    try:
        inspector_client = chromadb.PersistentClient(path=chroma_dir_inspector)
        collections = inspector_client.list_collections()
    except Exception as e:
        st.error(f"Error connecting to ChromaDB: {e}")
        st.stop()

    if not collections:
        st.warning("No collections found in this ChromaDB instance.")
    else:
        collection_names = [c.name for c in collections]
        selected_collection_name = st.selectbox("Select a collection to inspect:", collection_names)

        if selected_collection_name:
            try:
                collection = inspector_client.get_collection(selected_collection_name)
                st.success(f"Displaying data for collection: **`{collection.name}`**")
                
                with st.spinner("Loading data..."):
                    data = collection.get(include=["metadatas", "documents"])
                    
                    if not data['ids']:
                        st.info("This collection is empty.")
                    else:
                        st.metric("Total Documents", len(data['ids']))
                        
                        df = pd.DataFrame({
                            'ID': data['ids'],
                            'Document': [doc[:500] + '...' if doc and len(doc) > 500 else doc for doc in data['documents']],
                            'Metadata': [str(meta) for meta in data['metadatas']]
                        })
                        
                        st.dataframe(df, height=600, width='stretch')
                                
            except Exception as e:
                st.error(f"Error fetching collection data: {e}")
