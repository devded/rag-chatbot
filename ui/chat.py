import streamlit as st
import os

class ChatUI:
    def __init__(self, services):
        self.services = services
        self.chat_service = services['chat_service']
        self.vector_service = services['vector_service']

    def render(self):
        self._initialize_session_state()
        self._render_header()
        self._render_chat_history()
        st.divider()
        self._render_input_area()

    def _initialize_session_state(self):
        if 'messages' not in st.session_state:
            st.session_state.messages = []

    def _render_header(self):
        st.subheader('💬 Conversation')

    def _render_chat_history(self):
        chat_container = st.container()
        with chat_container:
            for msg in st.session_state.messages:
                if msg['role'] == 'user':
                    with st.chat_message('user', avatar='👤'):
                        st.markdown(msg['content'])
                else:
                    self._render_assistant_message(msg)

    def _render_assistant_message(self, msg):
        with st.chat_message('assistant', avatar='🤖'):
            thinking = msg.get('thinking', '')
            answer = msg.get('answer', msg.get('content', ''))
            sources = msg.get('sources', [])
            
            if thinking:
                with st.expander('🤔 View Thinking Process', expanded=False):
                    st.markdown(thinking)
            
            if answer:
                st.markdown(answer)
            
            if sources:
                with st.expander('📖 View Sources', expanded=False):
                    for i, source in enumerate(sources, 1):
                        st.markdown(f"**{i}. {source.get('source', 'Unknown')}**")
                        st.caption(source.get('text', '')[:200] + '...')

    def _render_input_area(self):
        st.subheader('Ask a Question')
        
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

        if send_button and user_input:
            self._handle_user_input(user_input)

    def _handle_user_input(self, user_input):
        # Add user message
        st.session_state.messages.append({'role': 'user', 'content': user_input})
        
        # Get settings
        rag_mode = st.session_state.get('rag_mode', 'Strict RAG')
        llm_only = (rag_mode == "LLM Only")
        strict_mode = (rag_mode == "Strict RAG")
        
        # Retrieve context
        context = ""
        sources = []
        if not llm_only:
            context, sources = self._retrieve_context(user_input)
        
        # Generate response
        with st.spinner('🤖 Generating response...'):
            from const import API_KEY_ENV_VAR
            api_key = os.getenv(API_KEY_ENV_VAR)
            
            response_data = self.chat_service.generate_response(
                user_input=user_input,
                context=context,
                strict_mode=strict_mode,
                llm_only=llm_only,
                api_key=api_key
            )
            
            answer = response_data['answer']
            thinking = response_data.get('thinking')
        
        # Add bot message
        st.session_state.messages.append({
            'role': 'bot',
            'content': answer,
            'thinking': thinking,
            'answer': answer,
            'sources': sources
        })
        
        st.rerun()

    def _retrieve_context(self, user_input):
        try:
            with st.spinner('🔍 Searching documents...'):
                results = self.vector_service.query(user_input, k=3)
        except Exception as e:
            st.error(f'❌ Error querying documents: {e}')
            st.stop()
            return "", []

        context_parts = []
        sources = []
        max_context_chars = 6000
        current_chars = 0
        
        for r in results:
            source = r['metadata'].get('source', 'Unknown') if r['metadata'] else r['id']
            doc_text = r['document']
            
            if current_chars + len(doc_text) > max_context_chars:
                remaining = max_context_chars - current_chars
                if remaining > 100:
                    doc_text = doc_text[:remaining] + '...'
                else:
                    break
            
            context_parts.append(f"Source: {source}\nText: {doc_text}")
            sources.append({'source': source, 'text': r['document']})
            current_chars += len(doc_text)
            
            if current_chars >= max_context_chars:
                break
        
        return '\n\n'.join(context_parts), sources
