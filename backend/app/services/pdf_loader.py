"""
PDF Loader Service - Handles PDF document processing for RAG
Uses LangChain for document loading and text chunking
"""

from pathlib import Path
# LangChain imports for RAG document processing
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.core.config import settings
from app.services.vector_store import vector_store


class PDFLoader:
    """
    Service for loading and processing PDF documents for RAG

    NOTE: Uses LangChain components for document processing
    - PyPDFLoader: Extracts text from PDFs
    - RecursiveCharacterTextSplitter: Splits text into chunks for embeddings
    """

    def __init__(self):
        """
        Initialize PDF loader with text splitter

        LangChain/RAG Configuration:
        - chunk_size: Size of each text chunk (1000 chars)
        - chunk_overlap: Overlap between chunks (200 chars) to preserve context
        """
        self.pdf_dir = settings.UPLOAD_DIR

        # Initialize LangChain text splitter for chunking documents
        # Chunking is necessary because:
        # 1. LLMs have token limits
        # 2. Smaller chunks = more precise semantic search
        # 3. Overlap prevents losing context at boundaries
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,  # 1000 characters per chunk
            chunk_overlap=settings.CHUNK_OVERLAP,  # 200 chars overlap for context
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

    def load_pdf(self, pdf_path: str):
        """
        Load and process a single PDF file for RAG

        LangChain/RAG Processing Steps:
        1. Load PDF using PyPDFLoader (extracts text)
        2. Split into chunks using RecursiveCharacterTextSplitter
        3. Add metadata (source filename)
        4. Convert to embeddings and store in vector DB

        Args:
            pdf_path: Path to PDF file

        Returns:
            bool: True if successful

        Raises:
            Exception: If PDF loading or processing fails
        """
        try:
            pdf_path = Path(pdf_path)
            filename = pdf_path.name

            # Check if already loaded
            if vector_store.has_documents(filename):
                print(f"  [WARNING]  [PDFLoader] {filename} already exists in vector store")
                # Reload it anyway

            # Step 1: Load PDF using LangChain PyPDFLoader
            # Extracts text from PDF pages
            loader = PyPDFLoader(str(pdf_path))
            documents = loader.load()

            # Step 2: Split documents into chunks for RAG
            # Chunking allows for more precise semantic search
            chunks = self.text_splitter.split_documents(documents)

            # Step 3: Add metadata for source tracking
            # Metadata helps identify which PDF a chunk came from
            for chunk in chunks:
                chunk.metadata["source"] = filename

            # Step 4: Add to vector store (creates embeddings automatically)
            # This is the RAG indexing step
            vector_store.add_documents(chunks, filename)
            print(f"  [OK] [PDFLoader] {filename} loaded ({len(chunks)} chunks)")

            return True

        except Exception as e:
            print(f"  [ERROR] [PDFLoader] Error loading {filename}: {str(e)}")
            raise

pdf_loader = PDFLoader()
