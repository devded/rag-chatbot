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

## Prerequisites

-   Python 3.8 or higher
-   [Groq API Key](https://console.groq.com/keys) (Optional, but required for LLM responses)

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

3.  **Install dependencies:**

    ```bash
    pip install -r requirements.txt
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

2.  **Application Config**:
    Edit `const.py` to customize:
    -   `LLM_MODEL_NAME`: Change the LLM model (default: `qwen/qwen3-32b`).
    -   `EMBEDDING_MODEL_NAME`: Change the embedding model.
    -   `CUSTOM_CSS`: Modify the visual theme.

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

## Troubleshooting

-   **Parallelism Warnings**: Usage of `TOKENIZERS_PARALLELISM=false` is handled automatically in `app.py`.
-   **No answers generated?** Ensure your `GROQ_API_KEY` is set and documents are ingested.

