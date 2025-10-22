from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain.chains import RetrievalQA
from app.core.config import settings
from app.services.vector_store import vector_store

class RAGService:
    def __init__(self):
        # Initialize Ollama LLM
        self.llm = OllamaLLM(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.3
        )

        # Define prompt template
        self.prompt_template = PromptTemplate(
            template="""Based on the following context from PDF documents, answer the question accurately and concisely.

INSTRUCTIONS:
- First, determine if the question is related to QSS Technosoft, the company's services, products, or business
- If the question is NOT related to QSS Technosoft (e.g., general knowledge questions, unrelated topics), respond with: "This question is not related to QSS Technosoft. Please ask questions about our company, services, products, or business operations."
- If the question IS related to QSS Technosoft but the context doesn't have the answer, respond with: "I don't have specific information about this in the available documents. Please contact QSS Technosoft directly for more details."
- For valid company-related questions with available information:
  - Provide a direct, clear and concise answer based on the context provided
  - Format your answer using bullet points (using - or *) when listing multiple items or facts
  - For single fact answers, you can respond in a sentence without bullets
  - Do NOT mention sources, source numbers, or where the information came from
  - Do NOT use phrases like "according to", "mentioned in", "as stated in", "this document", or similar references
  - Answer naturally as if you are stating a fact
- Maintain a professional and helpful tone

Context:
{context}

Question: {question}

Answer:""",
            input_variables=["context", "question"]
        )

        # Create retriever
        self.retriever = vector_store.get_retriever(k=3)

        # Create RetrievalQA chain
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": self.prompt_template}
        )

    def get_answer(self, question: str):
        """Get answer using RAG chain"""
        try:
            result = self.qa_chain.invoke({"query": question})

            # Extract sources
            sources = list(set([
                doc.metadata.get("source", "Unknown")
                for doc in result["source_documents"]
            ]))

            return {
                "answer": result["result"],
                "sources": sources,
                "source_documents": result["source_documents"]
            }
        except Exception as e:
            raise Exception(f"Error generating answer: {str(e)}")

rag_service = RAGService()
