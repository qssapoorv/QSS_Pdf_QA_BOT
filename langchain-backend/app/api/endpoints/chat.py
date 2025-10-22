from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse
from app.services.rag_service import rag_service
from app.services.vector_store import vector_store

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Answer questions using LangChain RAG"""

    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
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

        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"]
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")
