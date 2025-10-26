from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.schemas import ChatRequest, ChatResponse
from app.services.rag_service import rag_service
from app.services.vector_store import vector_store
from app.db.database import get_db
from app.db.models import ChatSession, Message
import json

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    """Answer questions using LangChain RAG"""

    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        # Create or get session
        session_id = request.session_id
        if not session_id:
            # Create new session with first question as title (truncated to 100 chars for better context)
            title = request.question[:100] + "..." if len(request.question) > 100 else request.question
            new_session = ChatSession(title=title)
            db.add(new_session)
            await db.flush()
            session_id = new_session.id
        else:
            # Verify session exists
            result = await db.execute(
                select(ChatSession).where(ChatSession.id == session_id)
            )
            session = result.scalar_one_or_none()
            if not session:
                raise HTTPException(status_code=404, detail="Session not found")

        # Save user message
        user_message = Message(
            session_id=session_id,
            content=request.question,
            is_user=True
        )
        db.add(user_message)

        # Use similarity search to check relevance
        results = vector_store.similarity_search(request.question, k=3)

        if not results:
            raise HTTPException(
                status_code=404,
                detail="No PDF data found. Please add PDFs to the data/pdfs folder and restart the server."
            )

        # Check relevance using distance score
        # Lower score = more similar (distance metric)
        min_score = min([score for _, score in results])

        # If similarity is too low, question is not relevant
        if min_score > 1.5:  # Threshold for relevance
            raise HTTPException(
                status_code=404,
                detail="❌ This question is not related to QSS Technosoft. Please ask questions about our company, services, products, or business operations."
            )

        # Get answer using RAG chain
        result = rag_service.get_answer(request.question)

        # Save assistant response
        assistant_message = Message(
            session_id=session_id,
            content=result["answer"],
            is_user=False,
            sources=json.dumps(result["sources"])
        )
        db.add(assistant_message)

        await db.commit()

        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"],
            session_id=session_id
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")
