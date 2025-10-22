from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.core.config import settings
from app.services.vector_store import vector_store

class PDFLoader:
    def __init__(self):
        self.pdf_dir = settings.UPLOAD_DIR
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
        )

    def load_all_pdfs(self):
        """Load all PDFs from data folder using LangChain"""
        pdf_files = list(Path(self.pdf_dir).glob("*.pdf"))

        if not pdf_files:
            print(f"WARNING: No PDFs found in {self.pdf_dir}")
            return

        print(f"Loading {len(pdf_files)} PDFs with LangChain...")

        for pdf_path in pdf_files:
            try:
                filename = pdf_path.name

                # Check if already loaded
                if vector_store.has_documents(filename):
                    print(f"  [OK] {filename} already loaded")
                    continue

                # Load PDF using LangChain PyPDFLoader
                loader = PyPDFLoader(str(pdf_path))
                documents = loader.load()

                # Split documents into chunks
                chunks = self.text_splitter.split_documents(documents)

                # Add metadata
                for chunk in chunks:
                    chunk.metadata["source"] = filename

                # Add to vector store
                vector_store.add_documents(chunks, filename)
                print(f"  [OK] {filename} loaded ({len(chunks)} chunks)")

            except Exception as e:
                print(f"  [ERROR] Error loading {pdf_path.name}: {str(e)}")

        print("PDF loading complete")

pdf_loader = PDFLoader()
