from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import RetrievalQA
from app.core.config import settings
from app.services.vector_store import vector_store

class RAGService:
    def __init__(self):
        # Initialize Ollama LLM
        self.llm = OllamaLLM(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.1
        )

        # Define prompt template
        self.prompt_template = PromptTemplate(
            template="""Based on the following context from PDF documents, answer the question accurately and concisely.

INSTRUCTIONS:
- If the answer contains multiple points, use bullet points format
- Provide clear, structured answers
- Be direct and concise
- Do not mention sources or PDFs in your answer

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
