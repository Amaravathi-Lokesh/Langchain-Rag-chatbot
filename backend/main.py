from fastapi import FastAPI,Depends

from routes.document_routes import router as document_router
from routes.chat_route import router as chat_router
from auth.dependencies import get_current_user
app = FastAPI(
    title="RAG Chatbot API",
    version="1.0.0"
)

app.include_router(chat_router)


app.include_router(
    document_router
)
@app.get("/auth/me")
async def get_me(
    user=Depends(get_current_user)
):

    return {
        "id": user.id,
        "email": user.email
    }

@app.get("/")
def root():

    return {
        "message": "RAG Chatbot API is running"
    }