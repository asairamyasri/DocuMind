# DocuMind — Multi-PDF RAG Assistant

DocuMind is a multi-document question-answering and comparison application built using Retrieval-Augmented Generation (RAG). It was developed by extracting and generalizing the RAG component of [AuditLens](https://github.com/asairamyasri/AuditLens) into a standalone application.

Users can upload multiple PDF documents, ask questions across them, retrieve relevant information with source references, and compare information between two documents.

## Features

1. **Multi-Document Q&A:** Upload multiple PDF files and ask questions across all indexed documents.
2. **Source-Grounded Answers:** Generate answers using retrieved passages from uploaded PDFs, with source filenames and page-number references for verification.
3. **Document Comparison:** Select two uploaded PDFs and compare their relevant information, rules, and differences.
4. **Source Passage Display:** View the retrieved text passages used to generate answers.

## Tech Stack

- **Python** — Core application logic
- **Streamlit** — Interactive web interface
- **PyMuPDF** — PDF text extraction
- **Sentence Transformers** — Text embeddings using `all-MiniLM-L6-v2`
- **FAISS** — Vector storage and similarity search
- **Google Gemini API** — Answer generation using retrieved document context

## How It Works

DocuMind follows a Retrieval-Augmented Generation (RAG) pipeline.

```text
        PDF Upload
             |
             v
     Text Extraction
          (PyMuPDF)
             |
             v
       Text Chunking
     (Overlapping Chunks)
             |
             v
        Embeddings
   (Sentence Transformers)
             |
             v
      Vector Storage
          (FAISS)
             |
             v
       User Question
             |
             v
     Similarity Search
             |
             v
    Relevant Text Chunks
             |
             v
   Question + Retrieved Context
             |
             v
       Google Gemini
             |
             v
     Generated Answer
    + Source References
```

### Pipeline Explanation

1. **PDF Extraction:** PyMuPDF extracts text page by page from uploaded PDF documents.
2. **Text Chunking:** Extracted text is divided into smaller, overlapping chunks. Each chunk retains its source filename and page number.
3. **Embedding Generation:** Sentence Transformers converts each text chunk into a numerical vector representation.
4. **Vector Search:** FAISS stores the embeddings and retrieves relevant chunks based on similarity to the user's question.
5. **Answer Generation:** The retrieved passages and user question are passed to Google Gemini to generate a context-based answer.
6. **Source References:** The application displays retrieved passages along with their PDF filenames and page numbers for verification.

## Project Structure

```text
DocuMind/
│
├── app.py
├── requirements.txt
├── README.md
├── .env.example
│
└── rag/
    ├── __init__.py
    ├── pdf_loader.py
    ├── chunker.py
    ├── vector_store.py
    └── rag_engine.py
```

## Requirements

- Python 3.10 or newer
- Google Gemini API key
- Internet connection for the initial download of the embedding model

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/DocuMind.git
cd DocuMind
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Set your API key as an environment variable:

```bash
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

Optionally, specify the Gemini model:

```bash
export GEMINI_MODEL="gemini-3.5-flash-lite"
```

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## Usage

1. Launch the Streamlit application.
2. Upload one or more PDF documents using the sidebar.
3. Click **Index Documents** to extract, chunk, embed, and index the documents.
4. Open **Ask Documents** to ask questions across uploaded PDFs.
5. View generated answers and expand source passages for verification.
6. Open **Compare Documents**, select two PDFs, and ask a comparison question.

## Limitations

- OCR for scanned image-only PDFs is not currently supported.
- Answer quality depends on the relevance and quality of retrieved document passages.
- A Gemini API key and internet connection are required for answer generation.

## Future Improvements

- OCR support for scanned PDFs.
- Improved retrieval accuracy.
- Persistent storage for document embeddings.

---

**DocuMind — Ask questions. Find answers. Compare documents.**
