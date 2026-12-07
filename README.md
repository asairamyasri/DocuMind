# DocuMind — Multi-PDF RAG Assistant

DocuMind is a small document question-answering application built by extracting and generalizing the RAG portion of AuditLens.

## Features

1. **Multi-document Q&A:** Upload multiple PDFs and ask questions across them.
2. **Source references:** Answers can cite the source PDF and page number; the app also shows the retrieved passages.
3. **Document comparison:** Select two uploaded PDFs and ask the assistant to compare their relevant information.

The app uses PDF text extraction, overlapping text chunks, Sentence Transformers embeddings, FAISS similarity search, and Gemini for answer generation.

## Requirements

- Python 3.10 or newer
- A Gemini API key
- Internet access the first time the embedding model is downloaded

## Setup on Ubuntu

```bash
cd DocuMind
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Set your Gemini API key:

```bash
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

Optional model selection:

```bash
export GEMINI_MODEL="gemini-2.5-flash"
```

Run the application:

```bash
streamlit run app.py
```

## How it works

1. PyMuPDF extracts text page by page from uploaded PDFs.
2. The chunker splits page text into overlapping pieces and retains filename/page metadata.
3. Sentence Transformers converts each chunk into an embedding.
4. FAISS stores the embeddings and retrieves the closest passages for a question.
5. Gemini generates an answer using the retrieved passages.
6. The app displays the retrieved source passages and page numbers.

## Important limitations

- This version extracts selectable PDF text; it does not perform OCR on scanned image-only PDFs.
- Answers depend on the quality of the uploaded documents and retrieved passages.
- Page references point to the original PDF page numbers.
- Do not upload confidential documents to an external LLM unless you are authorized to do so.
- Similarity scores are retrieval scores, not proof that a passage answers a question.

## Project structure

```text
DocuMind/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
└── rag/
    ├── __init__.py
    ├── pdf_loader.py
    ├── chunker.py
    ├── vector_store.py
    └── rag_engine.py
```
