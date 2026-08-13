
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from auth.dependencies import get_current_user
from rag.rag_pipeline import RAGPipeline
from services.converstion_services import ConversationService
from rag.document_resolver import DocumentResolver
from rag.document_selector import DocumentSelector

from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

security = HTTPBearer()

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)

rag = RAGPipeline()


class ChatRequest(BaseModel):
    query: str


@router.post("")
async def chat(
    request: ChatRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    user=Depends(get_current_user)
):
    access_token = credentials.credentials
    document_resolver = DocumentResolver()
    document_selector = DocumentSelector()
    conversation_service = ConversationService(
        access_token
    )
    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty"
        )

    # Get user's existing conversations
    conversations = (
        conversation_service
        .get_user_conversations(user.id)
    )

    # Use latest conversation, or create one
    if conversations:
        conversation = conversations[0]
    else:
        conversation = (
            conversation_service
            .create_conversation(
                user_id=user.id
            )
        )

    conversation_id = conversation["id"]

    # Load persistent history
    messages = (
        conversation_service
        .get_messages(conversation_id)
    )

    history = [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in messages
    ]
    documents = document_resolver.get_user_documents(user.id)

    selected_document = document_selector.select(
        request.query,
        documents
    )

    if not selected_document:

        return {
            "query": request.query,
            "answer": (
                "You don't have any uploaded "
                "documents available."
            ),
            "sources": []
        }

    # RAG
    result = rag.answer(
        query=request.query,
        user_id=user.id,
        document_id=selected_document["document_id"],
        history=history,
        top_k=5
    )

    # Save user message
    conversation_service.add_message(
        conversation_id=conversation_id,
        role="user",
        content=request.query
    )

    # Save assistant message
    conversation_service.add_message(
        conversation_id=conversation_id,
        role="assistant",
        content=result["answer"]
    )

    return {
        "query": request.query,
        "answer": result["answer"],
        "sources": result["sources"],
        "conversation_id": conversation_id
    }