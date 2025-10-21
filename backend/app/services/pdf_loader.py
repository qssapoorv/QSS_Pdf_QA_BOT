import os
from pathlib import Path
from app.core.config import settings
from app.services.pdf_processor import pdf_processor
from app.services.vector_store import vector_store

class PDFLoader:
    def __init__(self):
        self.pdf_dir = settings.UPLOAD_DIR

    def load_all_pdfs(self):
        """Load all PDFs from data folder on startup"""
        pdf_files = list(Path(self.pdf_dir).glob("*.pdf"))

        if not pdf_files:
            print(f"⚠ No PDFs found in {self.pdf_dir}")
            return

        print(f"📚 Loading {len(pdf_files)} PDFs...")

        for pdf_path in pdf_files:
            try:
                filename = pdf_path.name

                # Check if already loaded
                existing_sources = vector_store.get_all_sources()
                if filename in existing_sources:
                    print(f"  ✓ {filename} already loaded")
                    continue

                # Process and load
                chunks = pdf_processor.process_pdf(str(pdf_path))
                chunks_created = vector_store.add_documents(chunks, filename)
                print(f"  ✓ {filename} loaded ({chunks_created} chunks)")

            except Exception as e:
                print(f"  ✗ Error loading {pdf_path.name}: {str(e)}")

        print("✅ PDF loading complete")

pdf_loader = PDFLoader()
