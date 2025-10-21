import ollama
from app.core.config import settings

class OllamaService:
    def __init__(self):
        self.model = settings.OLLAMA_MODEL
        self.base_url = settings.OLLAMA_BASE_URL

    def generate_response(self, query: str, context: str) -> str:
        """Generate response using Ollama with retrieved context"""

        prompt = f"""Based on the following context from PDF documents, answer the question accurately and concisely.

INSTRUCTIONS:
- If the answer contains multiple points, use bullet points format
- Provide clear, structured answers
- Be direct and concise
- Do not mention sources or PDFs in your answer

Context:
{context}

Question: {query}

Answer:"""

        try:
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
            )
            return response['response']
        except Exception as e:
            return f"Error generating response: {str(e)}"

    def check_model_availability(self) -> bool:
        """Check if Ollama model is available"""
        try:
            ollama.list()
            return True
        except:
            return False

llm_service = OllamaService()
