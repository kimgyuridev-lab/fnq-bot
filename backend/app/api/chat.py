import json
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.chat import CalculatorLog, ChatMessage, ChatSession, User
from app.rag.retriever import retrieve
from app.schemas.chat import (
    ChatMessageRequest,
    ChatMessageResponse,
    SessionCreateRequest,
    SessionCreateResponse,
    Source,
)
from app.services.gemini import generate_answer


router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/session", response_model=SessionCreateResponse)
def create_session(payload: SessionCreateRequest, db: Session = Depends(get_db)) -> ChatSession:
    user = User(user_id=str(uuid4()), user_type=payload.user_type)
    session = ChatSession(
        session_id=str(uuid4()),
        user_id=user.user_id,
        session_title="새 대화",
    )
    db.add(user)
    db.add(session)
    db.commit()
    db.refresh(session)
    return SessionCreateResponse(
        session_id=session.session_id,
        user_id=user.user_id,
        created_at=session.created_at,
    )


@router.get("/sessions")
def list_sessions(db: Session = Depends(get_db)) -> list[dict]:
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.messages.any())
        .order_by(ChatSession.created_at.desc())
        .limit(20)
        .all()
    )
    return [
        {
            "session_id": session.session_id,
            "user_id": session.user_id,
            "session_title": session.session_title,
            "created_at": session.created_at,
        }
        for session in sessions
    ]


@router.get("/sessions/{session_id}/messages")
def list_messages(session_id: str, db: Session = Depends(get_db)) -> list[dict]:
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc(), ChatMessage.message_id.asc())
        .all()
    )
    return [
        {
            "message_id": message.message_id,
            "role": message.role,
            "content": message.content,
            "used_sources": json.loads(message.used_sources or "[]"),
            "created_at": message.created_at,
        }
        for message in messages
    ]


@router.delete("/sessions/{session_id}")
def delete_session(session_id: str, db: Session = Depends(get_db)) -> dict:
    session = db.get(ChatSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")

    user_id = session.user_id
    db.query(ChatMessage).filter(ChatMessage.session_id == session_id).delete()
    db.delete(session)

    remaining_sessions = (
        db.query(ChatSession).filter(ChatSession.user_id == user_id).count()
    )
    if remaining_sessions == 0:
        db.query(CalculatorLog).filter(CalculatorLog.user_id == user_id).delete()
        user = db.get(User, user_id)
        if user:
            db.delete(user)

    db.commit()
    return {"deleted": True, "session_id": session_id}


@router.post("/message", response_model=ChatMessageResponse)
def send_message(payload: ChatMessageRequest, db: Session = Depends(get_db)) -> ChatMessageResponse:
    session = db.get(ChatSession, payload.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")

    if session.session_title == "새 대화":
        session.session_title = payload.message[:40]

    user_message = ChatMessage(
        session_id=payload.session_id,
        role="user",
        content=payload.message,
    )
    db.add(user_message)

    recent_messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == payload.session_id)
        .order_by(ChatMessage.created_at.desc(), ChatMessage.message_id.desc())
        .limit(6)
        .all()
    )
    recent_history = [f"{message.role}: {message.content}" for message in reversed(recent_messages)]

    retrieved = retrieve(payload.message, top_k=3)
    chunks = [chunk for chunk, _score in retrieved]
    answer = generate_answer(payload.message, chunks, recent_history)
    sources = [
        Source(chunk_id=chunk.chunk_id, title=chunk.title, score=score)
        for chunk, score in retrieved
    ]

    model_message = ChatMessage(
        session_id=payload.session_id,
        role="model",
        content=answer,
        used_sources=json.dumps([source.model_dump() for source in sources], ensure_ascii=False),
    )
    db.add(model_message)
    db.commit()

    return ChatMessageResponse(response=answer, sources=sources)
