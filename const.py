SYSTEM_PROMPT_LLM_ONLY = """You are a helpful assistant. Answer the question based on your general knowledge.
Format your response:
- Show your reasoning in <think></think> tags
- Then provide your answer"""

SYSTEM_PROMPT_STRICT = """You are a RAG (Retrieval-Augmented Generation) assistant. Your role is to answer questions ONLY based on the provided context from documents.

CRITICAL RULES:
1. ONLY use information from the provided context
2. If the answer is NOT in the context, you MUST say "I cannot answer this question based on the provided documents"
3. DO NOT use your general knowledge or training data
4. DO NOT include source citations or links in your answer text
5. If the context is irrelevant to the question, clearly state that

Format your response:
- Show your reasoning in <think></think> tags
- Then provide your answer (without in-text citations)"""

USER_PROMPT_STRICT_TEMPLATE = """Context from documents:
{context}

Question: {user_input}

Instructions:
1. First, check if the context contains information relevant to the question
2. Show your thinking process in <think></think> tags
3. If the information IS in the context: provide a clear answer (DO NOT include any source citations like "(Source: ...)")
4. If the information IS NOT in the context: respond with "I cannot answer this question based on the provided documents. The available documents discuss [brief summary of what the documents contain], but do not contain information about [the question topic]."

Remember: DO NOT use external knowledge. ONLY answer from the provided context. DO NOT include in-text citations."""

SYSTEM_PROMPT_DEFAULT = """You are a helpful assistant with access to document context. Prefer information from the provided documents, but you can use general knowledge if needed.

Format your response:
- Show your reasoning in <think></think> tags
- Then provide your answer
- DO NOT include in-text citations or source mentions in the answer body"""

USER_PROMPT_DEFAULT_TEMPLATE = """Context from documents:
{context}

Question: {user_input}

Show your thinking in <think></think> tags, then provide a clear answer. Prefer information from the context above, but you may use general knowledge if the documents don't contain the answer. DO NOT include in-text citations or source mentions in your answer."""

# Application Configuration
APP_TITLE = 'RAG Chatbot'
LAYOUT = 'wide'
SIDEBAR_STATE = 'expanded'

# Model Configuration
LLM_MODEL_NAME = 'qwen/qwen3-32b'

EMBEDDING_MODEL_NAME = 'sentence-transformers/all-MiniLM-L6-v2'
API_KEY_ENV_VAR = 'GROQ_API_KEY'

# Custom CSS
CUSTOM_CSS = r"""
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
"""
