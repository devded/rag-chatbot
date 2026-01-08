# RAG Chatbot

A modular Retrieval-Augmented Generation (RAG) chatbot built with **Streamlit**, **ChromaDB**, and **Groq**. This application features a clean **Solarized Light** theme and a modular architecture for easy maintenance and scalability.

## Features

-   **RAG Architecture**: Retrieve relevant context from your local documents to answer questions.
-   **Vector Database**: Uses **ChromaDB** for efficient similarity search.
-   **LLM Integration**: Supports **Groq** for fast inference (default: `qwen/qwen3-32b`).
-   **Modern UI**:
    -   **Chat Interface**: Ask questions, view sources, and see the AI's thinking process.
    -   **Solarized Light Theme**: A professionally designed, easy-on-the-eyes color scheme.
    -   **DB Inspector**: specialized tool to view stored chunks and **test search queries** with distance metrics.
-   **Configurable Ingestion**: Adjust chunk size and overlap for your specific documents.
-   **Modular Codebase**: Organized into clear services and UI components.

## System Design

### High-Level Architecture
The application follows a modular service-oriented architecture, separating the UI from core logic.

```mermaid
graph TD
    User((User)) --> Streamlit[Streamlit Frontend]
    
    subgraph "Service Layer"
        Streamlit --> IngestionService[Ingestion Service]
        Streamlit --> VectorDBService[Vector DB Service]
        Streamlit --> ChatService[Chat Service]
    end
    
    subgraph "Core Components"
        IngestionService --> Ingestor[Ingestor]
        Ingestor --> Utils[File Utils / OCR]
        Ingestor --> ChromaDB[(ChromaDB)]
        
        VectorDBService --> VectorStore[VectorStore Wrapper]
        VectorStore --> ChromaDB
        
        ChatService --> GroqAPI[Groq API]
    end
    
    DataDir[/Data Directory/] --> Ingestor
```

### RAG Flow
The following sequence diagram illustrates the Retrieval-Augmented Generation process during a chat session.

```mermaid
sequenceDiagram
    participant U as User
    participant S as Streamlit UI
    participant V as VectorDBService
    participant C as ChatService
    participant LLM as Groq LLM (Cloud)
    participant DB as ChromaDB (Local)

    U->>S: Enter Message
    S->>V: query(user_input)
    V->>DB: search similarity
    DB-->>V: return top chunks
    V-->>S: contexts retrieved
    
    S->>C: generate_response(query, contexts)
    C->>LLM: prompt (system + context + query)
    LLM-->>C: completion (thinking + answer)
    C-->>S: parsed response
    S->>U: Display Thinking & Answer
```

## Prerequisites

-   **Python 3.8 or higher**
-   **Tesseract OCR** (Required for image text extraction)
    -   macOS: `brew install tesseract`
    -   Ubuntu/Debian: `sudo apt-get install tesseract-ocr`
    -   Windows: Download installer from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
-   **Groq API Key** - [Get one here](https://console.groq.com/keys) (Required for LLM-powered responses)

## Installation

1.  **Clone the repository:**

    ```bash
    git clone <repository_url>
    cd rag-chatbot
    ```

2.  **Create and activate a virtual environment (Recommended):**

    ```bash
    python -m venv venv
    # On macOS/Linux:
    source venv/bin/activate
    # On Windows:
    venv\Scripts\activate
    ```

3.  **Install Python dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Create the data directory:**

    ```bash
    mkdir -p data
    ```

## Configuration

1.  **Environment Variables**:
    Create a `.env` file in the root directory:

    ```bash
    touch .env
    ```

    Add your Groq API Key:

    ```env
    GROQ_API_KEY=gsk_your_api_key_here
    ```
    
    > **Note**: Without a valid Groq API key, the chatbot will not be able to generate responses.

2.  **Application Config** (Optional):
    Edit `const.py` to customize:
    -   `LLM_MODEL_NAME`: Change the LLM model (default: `qwen/qwen3-32b`).
    -   `EMBEDDING_MODEL_NAME`: Change the embedding model.
    -   `CUSTOM_CSS`: Modify the visual theme.

3.  **Verify Installation**:
    
    ```bash
    # Verify Tesseract is installed
    tesseract --version
    
    # Verify Python packages
    python -c "import streamlit, chromadb, groq; print('All packages installed successfully!')"
    ```

## Quick Start

Here's the fastest way to get up and running:

```bash
# 1. Set up environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Create .env file with your Groq API key
echo "GROQ_API_KEY=your_api_key_here" > .env

# 3. Ensure data directory exists
mkdir -p data

# 4. Place your documents in the data folder
# (PDFs, TXT files, CSVs, Images, etc.)

# 5. Run the application
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

## Usage

1.  **Prepare your Data:**
    -   Create a `data` folder in the project root if it doesn't exist.
    -   Place your documents (PDF, TXT, CSV, Images) into the `data` folder.

2.  **Run the Application:**

    ```bash
    streamlit run app.py
    ```

3.  **Ingest Documents:**
    -   On the **Sidebar**, expand **Document Ingestion**.
    -   Ensure "Data Directory" is set to `data`.
    -   Click **Ingest Documents**.

4.  **Chat:**
    -   Navigate to the **Chat** page via the Sidebar.
    -   **Response Models**:
        -   **Strict RAG**: The bot will *only* answer using information found in your uploaded documents. If the answer isn't there, it will say so.
        -   **Default (RAG)**: The bot prioritizes your documents but will use its own general knowledge to fill in gaps or answer outside questions.
        -   **LLM Only**: The bot ignores your documents and acts like a standard AI assistant (ChatGPT-style).
    -   Ask questions about your documents.

5.  **Inspect Database:**
    -   Navigate to the **DB Inspector** page via the Sidebar.
    -   View stored document chunks.
    -   Use the **Test Search** feature to run a query and see semantic distance scores.

## Project Structure

The project follows a modular architecture:

-   `app.py`: Main entry point. Handles routing and initialization.
-   `services.py`: High-level business logic (`IngestionService`, `VectorDBService`, `ChatService`).
-   `const.py`: Configuration constants and UI styling.
-   `ui/`: UI Components.
    -   `sidebar.py`: Sidebar settings and navigation.
    -   `chat.py`: Chat interface.
    -   `inspector.py`: Database inspector and search test.
-   `core/`: Core low-level functionality.
    -   `ingest.py`: Document processing and embedding logic.
    -   `vectorstore.py`: ChromaDB interaction logic.
    -   `utils.py`: File reading and text chunking helpers.
-   `chromadb_store/`: Persisted Vector Database.
-   `data/`: Your documents directory (for ingestion).

## Supported File Formats

The chatbot can process the following file types:

-   **PDF** (`.pdf`) - Extracted using `pdfplumber`
-   **Text Files** (`.txt`) - Plain text documents
-   **CSV Files** (`.csv`) - Tabular data
-   **Excel Files** (`.xlsx`) - Using `openpyxl`
-   **Images** (`.png`, `.jpg`, `.jpeg`) - Text extraction via OCR (Tesseract)

## Troubleshooting

### Common Issues

#### **1. `TesseractNotFoundError`**
-   **Cause**: Tesseract OCR is not installed or not in PATH
-   **Solution**: 
    -   Install Tesseract: `brew install tesseract` (macOS) or `sudo apt-get install tesseract-ocr` (Linux)
    -   Verify: `tesseract --version`

#### **2. No LLM responses / API errors**
-   **Cause**: Invalid or missing Groq API key
-   **Solution**: 
    -   Ensure `.env` file exists in project root
    -   Verify key format: `GROQ_API_KEY=gsk_...`
    -   Get a valid key from [Groq Console](https://console.groq.com/keys)

#### **3. Documents not found during ingestion**
-   **Cause**: Data directory doesn't exist or is empty
-   **Solution**: 
    -   Create directory: `mkdir -p data`
    -   Place documents in `data/` folder
    -   Check sidebar "Data Directory" setting matches your folder

#### **4. Parallelism warnings in terminal**
-   **Cause**: Tokenizers library parallelism
-   **Solution**: This is handled automatically in `app.py` via `TOKENIZERS_PARALLELISM=false`

#### **5. Streamlit not found**
-   **Cause**: Virtual environment not activated or dependencies not installed
-   **Solution**:
    ```bash
    source venv/bin/activate  # Activate venv
    pip install -r requirements.txt  # Reinstall dependencies
    ```

#### **6. ChromaDB errors / Database corruption**
-   **Cause**: Corrupted vector database
-   **Solution**: 
    -   Delete `chromadb_store/` folder
    -   Re-ingest documents from the sidebar

### Getting Help

If you encounter issues not listed here:
1. Check that all prerequisites are installed
2. Verify your Python version: `python --version` (should be 3.8+)
3. Review error messages carefully - they often indicate missing dependencies

