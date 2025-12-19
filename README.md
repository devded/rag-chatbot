# RAG Chatbot

A Retrieval-Augmented Generation (RAG) chatbot built with **Streamlit**, **ChromaDB**, and **Groq**. This application allows you to ingest valid documents (PDF, TXT, CSV, Images) and ask questions about them using an LLM.

## Features

- **RAG Architecture**: Retrieve relevant context from your local documents to answer questions.
- **Vector Database**: Uses **ChromaDB** for efficient similarity search.
- **LLM Integration**: Supports **Groq** for fast inference (e.g., Llama 3, Mixtral).
- **Interactive UI**:
    - **Chat Interface**: Ask questions and view sources/reasoning.
    - **DB Inspector**: specialized tool to view stored chunks in the database.
- **Configurable Ingestion**: Adjust chunk size and overlap for your specific documents.
- **Source Citations**: Answers include references to the specific documents used.

## Prerequisites

- Python 3.8 or higher
- [Groq API Key](https://console.groq.com/keys) (Optional, but required for LLM responses)

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd rag-chatbot
   ```

2. **Create and activate a virtual environment (Recommended):**
   ```bash
   python -m venv venv
   # On macOS/Linux:
   source venv/bin/activate
   # On Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

1. Create a `.env` file in the root directory:
   ```bash
   touch .env
   ```
2. Add your Groq API Key to the `.env` file:
   ```env
   GROQ_API_KEY=gsk_your_api_key_here
   ```
   *Note: If you don't have an API key, you can also enter it manually in the application sidebar.*

## Usage

1. **Prepare your Data:**
   - Create a `data` folder in the project root if it doesn't exist.
   - Place your documents (PDF, TXT, etc.) into the `data` folder.

2. **Run the Application:**
   ```bash
   streamlit run app.py
   ```

3. **Ingest Documents:**
   - Open the app in your browser (usually `http://localhost:8501`).
   - In the sidebar, expand **Document Ingestion**.
   - Ensure "Data Directory" is set to `data` (or your custom folder).
   - Click **Ingest Documents**.
   - Wait for the success message confirming chunks have been indexed.

4. **Chat:**
   - Go to the **Chat** section in the main window.
   - Type your question and hit Enter or click **Send**.
   - View the AI's answer, reasoning process, and cited sources.

## Project Structure

- `app.py`: Main Streamlit application and UI logic.
- `ingest.py`: Handles document loading, splitting, and embedding into ChromaDB.
- `vectorstore.py`: Interface for querying the vector database.
- `utils.py`: Helper functions.
- `chromadb_store/`: Directory where the vector database is persisted.
- `data/`: Directory for input documents.

## Troubleshooting

- **No answers generated?** Ensure your `GROQ_API_KEY` is valid and that you have ingested documents.
- **Errors during ingestion?** Check that your files are in a supported format and not corrupted.
- **Rate Limit Errors?** The app handles rate limits gracefully, but if you hit them frequently, try reducing the complexity of your queries or waiting a few moments.
