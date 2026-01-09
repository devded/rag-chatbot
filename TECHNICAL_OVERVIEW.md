# RAG Chatbot - Technical Overview

This document provides a detailed technical overview of the RAG Chatbot codebase, including its services, UI components, and core logic.

## 📂 Project Structure

```
rag-chatbot/
├── app.py                 # Main entry point (Streamlit app)
├── const.py               # Constants, configuration, and prompts
├── services.py            # Service layer (manages core logic)
├── requirements.txt       # Python dependencies
├── core/                  # Core RAG functionality
│   ├── ingest.py          # Document ingestion logic
│   ├── vectorstore.py     # ChromaDB interaction wrapper
│   └── utils.py           # File reading and text chunking utilities
├── ui/                    # UI Components
│   ├── chat.py            # Chat interface logic
│   ├── sidebar.py         # Sidebar settings logic
│   └── inspector.py       # Database inspection tool
└── data/                  # Default folder for user documents
```

## 🛠️ Services

The application uses a **Service Layer** pattern to separate logic from the UI. Services are initialized in `app.py` and passed to UI components.

### `IngestionService` (`services.py`)
Handles the processing of documents from a source directory into the vector database.
- **`ingest(source_dir, chunk_size, overlap)`**: Orchestrates the loading and chunking of files and adding them to ChromaDB. Uses `core.ingest.Ingestor`.

### `VectorDBService` (`services.py`)
Manages interactions with the vector database for retrieval.
- **`query(query_text, k)`**: Searches the database for the `k` most similar document chunks to the query.
- **`get_collections()`**: Lists available ChromaDB collections.
- **`get_collection_data(collection_name)`**: Retrieves raw data (IDs, documents, metadata) for inspection.

### `ChatService` (`services.py`)
Handles interactions with the LLM (Groq API).
- **`generate_response(user_input, context, ...)`**: Constructs the prompt (system + user) and calls the LLM. it handles:
    - **Strict Mode**: Uses a strict system prompt to only answer from context.
    - **LLM Only**: Ignores context, acts as a general chatbot.
    - **Thinking Parsing**: Extracts `<think>` tags from the model response (if supported).

## 🖥️ UI Components

The UI is built with Streamlit and organized into modular classes in the `ui/` directory.

### `ChatUI` (`ui/chat.py`)
The main chat interface.
- **`render()`**: Draws the chat history and input area.
- **`_handle_user_input()`**: Orchestrates the RAG flow:
    1.  Get user input.
    2.  Retrieve context via `VectorDBService` (if RAG is enabled).
    3.  Generate answer via `ChatService`.
    4.  Display the result.

### `SidebarUI` (`ui/sidebar.py`)
Manages configuration and settings.
- **Settings**: API Key input, RAG Mode selection (Strict/Default/LLM Only).
- **Ingestion**: Inputs for ChromaDB path, data directory, chunk size, and overlap. value.
- **Navigation**: Switch between "Chat" and "DB Inspector" views.

### `InspectorUI` (`ui/inspector.py`)
A tool to visualize what is stored in the vector database.
- Allows users to see total document counts and raw chunk content to verify ingestion quality.

## ⚙️ Core Logic (`core/`)

### `Ingestor` (`core/ingest.py`)
- **`ingest_directory()`**: 
    1.  Scans a directory for supported files (`.pdf`, `.txt`, `.csv`, images).
    2.  Uses `utils.load_documents_from_dir` to extract text.
    3.  Uses `utils.chunk_text` to split text into overlapping chunks.
    4.  Upserts valid chunks into ChromaDB.

### `VectorStore` (`core/vectorstore.py`)
A wrapper around `chromadb.PersistentClient`.
- **`query()`**: Performs the actual vector similarity search. Returns ids, distances, metadatas, and document text.

### `Utilities` (`core/utils.py`)
- **`read_pdf()`**: Extracts text using `pdfplumber`.
- **`read_csv()`**: Converts CSV rows into a readable key-value text format.
- **`read_image()`**: Uses `pytesseract` (OCR) to extract text from images.
- **`chunk_text()`**: Implements a sliding window algorithm to split text into chunks with defined overlap.
