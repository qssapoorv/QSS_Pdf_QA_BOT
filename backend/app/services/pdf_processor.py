from PyPDF2 import PdfReader
from typing import List
from app.core.config import settings

class PDFProcessor:
    def __init__(self):
        self.chunk_size = settings.CHUNK_SIZE
        self.chunk_overlap = settings.CHUNK_OVERLAP

    def extract_text(self, pdf_path: str) -> str:
        """Extract text from PDF"""
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text

    def chunk_text(self, text: str) -> List[str]:
        """Split text into chunks with overlap"""
        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + self.chunk_size
            chunk = text[start:end]

            if chunk.strip():
                chunks.append(chunk)

            start += self.chunk_size - self.chunk_overlap

        return chunks

    def process_pdf(self, pdf_path: str) -> List[str]:
        """Extract and chunk PDF text"""
        text = self.extract_text(pdf_path)
        chunks = self.chunk_text(text)
        return chunks

pdf_processor = PDFProcessor()
