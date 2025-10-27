from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from app.core.config import settings
from app.services.vector_store import vector_store

class RAGService:
    def __init__(self):
        # Initialize Ollama LLM
        self.llm = OllamaLLM(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.2
        )

        # Define prompt template
        self.prompt = ChatPromptTemplate.from_template("""Based on the following context from PDF documents, answer the question accurately and concisely.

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

Answer:""")

        # Create retriever
        self.retriever = vector_store.get_retriever(k=3)

        # Create RAG chain using LCEL
        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)

        self.rag_chain = (
            {"context": self.retriever | format_docs, "question": RunnablePassthrough()}
            | self.prompt
            | self.llm
            | StrOutputParser()
        )

    def get_answer(self, question: str):
        """Get answer using RAG chain"""
        try:
            # Get documents for sources
            docs = self.retriever.invoke(question)

            # Generate answer
            answer = self.rag_chain.invoke(question)

            # Extract sources
            sources = list(set([
                doc.metadata.get("source", "Unknown")
                for doc in docs
            ]))

            return {
                "answer": answer,
                "sources": sources,
                "source_documents": docs
            }
        except Exception as e:
            raise Exception(f"Error generating answer: {str(e)}")

rag_service = RAGService()
