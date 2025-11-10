from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.services.rag_service import rag_service
from app.services.vector_store import vector_store
from app.services.chat_service import chat_service

router = APIRouter()

class ChatRequest(BaseModel):
    question: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
    session_id: str

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Answer questions using LangChain RAG with conversation history"""

    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        # Create or use existing session
        session_id = request.session_id
        if not session_id:
            session_id = chat_service.create_session(title="New Chat")
            if not session_id:
                # Fallback to generating UUID if DB fails
                import uuid
                session_id = str(uuid.uuid4())
                print("[WARNING] Database unavailable, using temporary session")

        # Use similarity search to check relevance (LangChain/RAG)
        results = vector_store.similarity_search(request.question, k=3)

        if not results:
            raise HTTPException(
                status_code=404,
                detail="No PDF data found. Please add PDFs to the data/pdfs folder and restart the server."
            )

        # Check relevance using distance score
        min_score = min([score for _, score in results])

        # If similarity is too low, question is not relevant
        if min_score > 1.5:  # Threshold for relevance
            raise HTTPException(
                status_code=404,
                detail="[ERROR] This question is not related to QSS Technosoft. Please ask questions about our company, services, products, or business operations."
            )

        # Save user message to database
        if session_id:
            chat_service.add_message(
                session_id=session_id,
                role="user",
                content=request.question
            )

        # Get answer using RAG chain with conversation history (LangChain/RAG)
        result = rag_service.get_answer(request.question, session_id=session_id)

        # Save assistant response to database
        if session_id:
            chat_service.add_message(
                session_id=session_id,
                role="assistant",
                content=result["answer"],
                sources=result["sources"]
            )

        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"],
            session_id=session_id
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")
