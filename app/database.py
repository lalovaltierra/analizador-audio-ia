import os
import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://app_user:secure_password_2026@db:5432/conversation_analytics")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ConversationSession(Base):
    __tablename__ = "conversation_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), default="Nueva Sesión de Audio")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    transcripts = relationship("TranscriptLine", back_populates="session", cascade="all, delete-orphan")

class TranscriptLine(Base):
    __tablename__ = "transcript_lines"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("conversation_sessions.id"))
    timestamp = Column(String(50), nullable=False)
    speaker = Column(String(100), nullable=False)
    text = Column(Text, nullable=False)
    sentiment = Column(String(50), nullable=False)
    sentiment_score = Column(Float, nullable=False)
    
    # --- NUEVAS COLUMNAS DE ANÁLISIS AVANZADO ---
    emotion = Column(String(50), nullable=True, default="Neutral")
    is_ironic = Column(String(50), nullable=True, default="No Irónico")
    # --------------------------------------------
    
    audio_path = Column(String(512), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    session = relationship("ConversationSession", back_populates="transcripts")

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db_session():
    db = SessionLocal()
    try:
        return db
    except Exception as e:
        db.close()
        raise e