# Project Q&A: RAG Chatbot Structure & Implementation

This document contains 30 questions and answers covering the architecture, technology stack, and specific implementation details of the RAG Chatbot project.

## 🏗️ Architecture & High-Level Design

**1. What is the core architecture of this application?**
**A:** It follows a **RAG (Retrieval-Augmented Generation)** architecture. It combines a local vector database (Knowledge Base) with a cloud-based Large Language Model (Generator) to answer questions based on specific documents.

**2. What are the three main components of the system pipeline?**
**A:** 
1. **Ingestion**: Loading and chunking documents.
2. **Retrieval**: Finding relevant chunks from the vector store based on a user query.
3. **Generation**: Sending context + query to the LLM to generate an answer.

**3. Is this a client-server application?**
**A:** Essentially, yes. **Streamlit** acts as the web server and frontend, running locally (or on a server), while the **LLM (Groq)** is accessed via API as a third-party service. The **database (ChromaDB)** is embedded locally on the server.

**4. Does the application behave differently depending on the mode?**
**A:** Yes. It has **Normal RAG Mode**, **Strict Mode** (only answers from docs), and **LLM Only Mode** (bypasses docs entirely).

**5. How is the application state managed?**
**A:** It uses **Streamlit Session State** (`st.session_state`) to persist chat history, settings (strict mode, API keys), and variables across user interactions (reruns).

## 🛠️ Technology Stack

**6. What is the primary language and web framework used?**
**A:** The project is written in **Python** and uses **Streamlit** for the web interface.

**7. Which database is used for storing vector embeddings?**
**A:** **ChromaDB**, an open-source embedding database, is used for storing and retrieving document vectors.

**8. Which LLM provider is currently implemented?**
**A:** The project uses **Groq**, specifically calling the `qwen/qwen3-32b` model (as seen in `app.py`).

**9. What libraries are used for text processing?**
**A:** `sentence-transformers` for embeddings (likely), `pdfplumber` for PDF parsing, and standard libraries like `re` for regex operations.

**10. How are environment variables managed?**
**A:** The `python-dotenv` library loads variables (like `GROQ_API_KEY`) from a local `.env` file.

## 💻 Implementation Details

**11. How is the "DB Inspector" page implemented?**
**A:** It initializes a separate `chromadb.PersistentClient` pointing to the storage directory, lists collections, and displays the raw data (IDs, documents, metadata) in a Pandas DataFrame using `st.dataframe`.

**12. context window management: How does the code prevent token overflow?**
**A:** In `app.py`, there is logic to limit the context size to roughly **6000 characters**. It iterates through retrieved results and stops adding chunks once this limit is reached.

**13. How does the "Strict Mode" work technically?**
**A:** It changes the **System Prompt** sent to the LLM. In strict mode, the prompt explicitly instructs the model to refuse answering if the info is not in the context.

**14. What happens when "LLM Only Mode" is enabled?**
**A:** The `store.query()` (database retrieval) step is skipped entirely. The `results` list is empty, and a generic system prompt is used instead of the RAG context prompt.

**15. How are the "Thinking" process tags handled?**
**A:** The code uses Regex (`re.search(r'<think>(.*?)</think>', ...)` to extract content within `<think>` tags from the LLM's raw response, separating the internal reasoning from the final answer.

**16. Where is the vector database stored physically?**
**A:** It is persisted to the disk in the `./chromadb_store` directory (default setting config in `app.py`).

**17. How does the document ingestion process work?**
**A:** The `Ingestor` class (in `ingest.py`) iterates through the `data` directory, loads files, splits them into chunks (based on user-defined size/overlap), and adds them to the Chroma collection.

**18. What exception handling is in place for the API?**
**A:** The code wraps the Groq API call in a `try...except` block, specifically checking for `rate_limit_exceeded` to provide a user-friendly error message suggesting to wait or reduce query complexity.

**19. How is the user interface styled?**
**A:** While Streamlit has a default style, `app.py` injects custom CSS (via `st.markdown`) to style the chat bubbles, header fonts (Inter), and custom "thinking/sources" boxes.

**20. What is `vectorstore.py` responsible for?**
**A:** It likely contains the `VectorStore` class, acting as a wrapper/abstraction layer over ChromaDB to handle initialization and the `query` method.

## 🔍 Features & Capability

**21. Can the user change chunk sizes dynamically?**
**A:** Yes, the "Document Ingestion" sidebar allows users to set `Chunk Size` (default 512) and `Overlap` (default 64) before running the ingestion.

**22. How does the user know which sources were used?**
**A:** The app displays a "View Sources" expander below the answer. It lists the source filenames (from metadata) and a snippet of the text used.

**23. Is the API key secure?**
**A:** It is loaded from `.env` (not committed to git) or input via a password field (masked characters) in the UI, ensuring it's not displayed in plain text.

**24. What file formats can be ingested?**
**A:** Based on dependencies (`pdfplumber`, `pandas`, `openpyxl`), it supports PDFs, and likely text files, CSVs, and Excel files.

**25. How is the "Thinking" section displayed in the UI?**
**A:** It is hidden by default inside a `st.expander('🤔 View Thinking Process')` to keep the chat clean, but can be opened by the user.

**26. What is the role of `utils.py`?**
**A:** It typically holds pure functions for file I/O operations, such as `load_documents_from_dir` or text splitting logic, keeping the main `app.py` clean.

**27. Does the app support multi-turn conversations (Contextual History)?**
**A:** The current implementation sends the *current* query + retrieved context. It does not appear to send the full conversation history to the LLM for context (based on the visible prompt construction in `app.py`), meaning it treats each question independently (stateless RAG).

**28. How update-to-date is the data?**
**A:** The knowledge is frozen at the time of ingestion. To update knowledge, the user must add new files to `data` and click "Ingest Documents" again.

**29. Why is `os.environ['TOKENIZERS_PARALLELISM'] = 'false'` set?**
**A:** This suppresses warnings from the HuggingFace tokenizers library when running inside Streamlit's multi-threaded environment.

**30. How does the application handle empty results?**
**A:** If the database returns no relevant chunks (or query fails), the context passed to the LLM will be empty. In Strict Mode, the LLM is instructed to say it cannot find information.
