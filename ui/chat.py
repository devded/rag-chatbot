import streamlit as st
import os

def render_chat(services):
    chat_service = services['chat_service']
    vector_service = services['vector_service']

    # Initialize session state
    if 'messages' not in st.session_state:
        st.session_state.messages = []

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
        
        # Query vector store
        results = []
        
        # Derive modes from the radio button state
        rag_mode = st.session_state.get('rag_mode', 'Strict RAG')
        llm_only = (rag_mode == "LLM Only")
        strict_mode = (rag_mode == "Strict RAG")
        
        if not llm_only:
            with st.spinner('🔍 Searching documents...'):
                try:
                    results = vector_service.query(user_input, k=3)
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
        with st.spinner('🤖 Generating response...'):
            from const import API_KEY_ENV_VAR
            api_key = os.getenv(API_KEY_ENV_VAR)
            
            response_data = chat_service.generate_response(
                user_input=user_input,
                context=context,
                strict_mode=strict_mode,
                llm_only=llm_only,
                api_key=api_key
            )
            
            answer = response_data['answer']
            thinking = response_data.get('thinking')
            
            # Use 'error_type' if needed to handle specific cases, though currently just displaying answer
        
        # Add bot message with structured data
        st.session_state.messages.append({
            'role': 'bot',
            'content': answer,
            'thinking': thinking,
            'answer': answer,
            'sources': sources
        })
        
        st.rerun()
