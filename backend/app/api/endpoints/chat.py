from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse
from app.services.vector_store import vector_store
from app.services.llm_service import llm_service

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Answer questions based on uploaded PDFs"""

    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        # Search for relevant context
        results = vector_store.search(request.question, n_results=3)

        if not results['documents'][0]:
            raise HTTPException(
                status_code=404,
                detail="No PDF data found. Please add PDFs to the data/pdfs folder and restart the server."
            )

        # Check relevance using similarity score (distance)
        # Lower distance = more similar (cosine distance)
        min_distance = min(results['distances'][0]) if results['distances'][0] else 1.0

        # If all results have low similarity (high distance), question is not relevant
        if min_distance > 0.7:  # Threshold for relevance
            raise HTTPException(
                status_code=404,
                detail="This question is not related to QSS Technosoft. Please ask questions about our company, services, products, or business operations."
            )

        # Combine retrieved chunks as context
        context = "\n\n".join(results['documents'][0])
        sources = [meta['source'] for meta in results['metadatas'][0]]

        # Generate response using Ollama
        answer = llm_service.generate_response(request.question, context)

        return ChatResponse(
            answer=answer,
            sources=list(set(sources))
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")
