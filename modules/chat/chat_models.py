from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ChatSession(Base):
    """Represents a multi-turn AI chat conversation."""

    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key = True, index = True, autoincrement = True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete = "CASCADE"), nullable = True, index = True)
    title = Column(String(255), nullable = True)
    model = Column(String(64), nullable = False, default = "openai")
    created_at = Column(DateTime(timezone=True), nullable = False, default = _utcnow)

    messages = relationship(
        "ChatMessage",
        back_populates = "session",
        cascade = "all, delete-orphan",
        order_by = "ChatMessage.created_at",
    )


class ChatMessage(Base):
    """Represents a single message (user, assistant, or system) in a chat session."""

    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key = True, index = True, autoincrement = True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id", ondelete = "CASCADE"), nullable = False, index = True)
    role = Column(String(32), nullable = False)
    content = Column(Text, nullable = False)
    model = Column(String(64), nullable = False)
    created_at = Column(DateTime(timezone=True), nullable = False, default = _utcnow)

    session = relationship("ChatSession", back_populates = "messages")
