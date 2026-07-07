from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.calculator import router as calculator_router
from app.api.chat import router as chat_router
from app.core.config import settings
from app.db.session import init_db
from app.rag.retriever import get_chunks


app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(calculator_router)


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    get_chunks()


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "knowledge_chunks": len(get_chunks()),
    }
