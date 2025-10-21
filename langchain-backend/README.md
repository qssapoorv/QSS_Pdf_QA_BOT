# LangChain PDF Chatbot Backend

Complete rewrite using **LangChain** framework for RAG implementation.

## Features

- **LangChain Components:**
  - `PyPDFLoader` - PDF loading
  - `RecursiveCharacterTextSplitter` - Text chunking
  - `HuggingFaceEmbeddings` - Vector embeddings
  - `Chroma` - Vector store
  - `OllamaLLM` - LLM integration
  - `RetrievalQA` - RAG chain

## Setup

```bash
cd langchain-backend
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8001
```

## API

- **Endpoint:** http://localhost:8001/api/chat
- **Docs:** http://localhost:8001/docs

## Key Differences from Direct Implementation

| Feature | Direct | LangChain |
|---------|--------|-----------|
| PDF Loading | PyPDF2 manual | PyPDFLoader |
| Text Splitting | Manual chunking | RecursiveCharacterTextSplitter |
| Embeddings | sentence-transformers | HuggingFaceEmbeddings wrapper |
| Vector Store | ChromaDB direct | Chroma (LangChain wrapper) |
| RAG Pattern | Manual retrieval + prompt | RetrievalQA chain |
| Code Lines | ~200 | ~150 (more abstraction) |

## Usage

Same frontend works with both backends. Just change API port in vite.config.js proxy.
