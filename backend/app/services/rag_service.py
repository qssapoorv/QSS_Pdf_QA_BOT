from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from app.core.config import settings
from app.services.vector_store import vector_store
from typing import Optional, List

class RAGService:
    def __init__(self):
        # Initialize Ollama LLM
        self.llm = OllamaLLM(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.3
        )

        # Define prompt template WITHOUT conversation history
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

        # Define prompt template WITH conversation history
        self.prompt_template_with_history = PromptTemplate(
            template="""Based on the following context from PDF documents and the conversation history, answer the question accurately and concisely.

PREVIOUS CONVERSATION:
{chat_history}

INSTRUCTIONS:
- Use the conversation history to understand context and follow-up questions
- If the user refers to "it", "that", "this", etc., use the conversation history to understand what they're referring to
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
  - Reference previous conversation when relevant (e.g., "As I mentioned earlier...")
- Maintain a professional and helpful tone

Context:
{context}

Current Question: {question}

Answer:""",
            input_variables=["context", "question", "chat_history"]
        )

        # Create retriever
        self.retriever = vector_store.get_retriever(k=3)

        # Helper function to format documents
        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)

        self.format_docs = format_docs

        # Create RAG chain WITHOUT history using LCEL
        self.qa_chain = (
            {"context": self.retriever | self.format_docs, "question": RunnablePassthrough()}
            | self.prompt_template
            | self.llm
            | StrOutputParser()
        )

    def _format_chat_history(self, history: List[tuple]) -> str:
        """Format conversation history for prompt"""
        if not history:
            return "No previous conversation."

        formatted = []
        for i, (question, answer) in enumerate(history[-5:], 1):  # Last 5 exchanges
            formatted.append(f"Q{i}: {question}")
            formatted.append(f"A{i}: {answer[:200]}{'...' if len(answer) > 200 else ''}")  # Truncate long answers

        return "\n".join(formatted)

    def get_answer(self, question: str, session_id: Optional[str] = None):
        """
        Get answer using RAG chain with optional conversation history

        Args:
            question: User's question
            session_id: Optional session ID to load conversation history

        Returns:
            dict with answer, sources, and source_documents
        """
        try:
            # Get relevant documents for context
            source_documents = self.retriever.invoke(question)
            formatted_context = self.format_docs(source_documents)

            # Check if we should use conversation history
            if session_id:
                # Import here to avoid circular dependency
                try:
                    from app.services.chat_service import chat_service
                    # Get conversation history from database
                    history = chat_service.get_conversation_history(session_id, last_n=5)

                    if history:
                        # Use prompt with history
                        formatted_history = self._format_chat_history(history)

                        # Create chain with history
                        qa_chain_with_history = (
                            self.prompt_template_with_history
                            | self.llm
                            | StrOutputParser()
                        )

                        # Generate answer with history
                        answer = qa_chain_with_history.invoke({
                            "context": formatted_context,
                            "question": question,
                            "chat_history": formatted_history
                        })
                    else:
                        # No history yet, use regular chain
                        answer = self.qa_chain.invoke(question)
                except ImportError:
                    # Database service not available, use regular chain
                    print("[WARNING] Database service not available, proceeding without conversation history")
                    answer = self.qa_chain.invoke(question)
                except Exception as e:
                    # Database error, fallback to regular chain
                    print(f"[WARNING] Error loading conversation history: {e}")
                    answer = self.qa_chain.invoke(question)
            else:
                # No session ID provided, use regular chain
                answer = self.qa_chain.invoke(question)

            # Extract sources
            sources = list(set([
                doc.metadata.get("source", "Unknown")
                for doc in source_documents
            ]))

            return {
                "answer": answer,
                "sources": sources,
                "source_documents": source_documents
            }
        except Exception as e:
            raise Exception(f"Error generating answer: {str(e)}")

rag_service = RAGService()
