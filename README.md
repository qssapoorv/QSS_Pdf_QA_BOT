# PDF Chatbot

AI-powered chatbot that answers questions based on your PDF documents.

## Architecture

- **Backend**: FastAPI + ChromaDB + Sentence Transformers
- **Frontend**: React + Vite + TailwindCSS

## Setup

### Backend
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env  # Add your API keys
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Project Structure
```
pdf-chatbot/
├── backend/          # FastAPI backend
├── frontend/         # React frontend
├── data/pdfs/        # Uploaded PDFs
└── vectordb/         # Vector database
```
