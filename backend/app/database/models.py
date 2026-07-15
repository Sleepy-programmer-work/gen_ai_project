import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from backend.app.database.connection import Base

class UploadedPaper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    filepath = Column(String, nullable=False)
    title = Column(String, nullable=True)
    upload_date = Column(DateTime, default=datetime.datetime.utcnow)
    raw_text = Column(Text, nullable=False)
    processed_text = Column(Text, nullable=False)
    sections_json = Column(Text, nullable=False)  # JSON string mapping section names to text
    pages_json = Column(Text, nullable=False)  # JSON string storing page text list for QA mapping

    summaries = relationship("Summary", back_populates="paper", cascade="all, delete-orphan")
    questions = relationship("GeneratedQuestions", back_populates="paper", cascade="all, delete-orphan")
    chat_history = relationship("ChatHistory", back_populates="paper", cascade="all, delete-orphan")

class Summary(Base):
    __tablename__ = "summaries"

    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=False)
    short_summary = Column(Text, nullable=False)
    detailed_summary = Column(Text, nullable=False)
    bullet_summary = Column(Text, nullable=False)
    prompt_strategy = Column(String, nullable=False)
    response_time = Column(Float, nullable=False)

    paper = relationship("UploadedPaper", back_populates="summaries")

class GeneratedQuestions(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=False)
    level = Column(String, nullable=False)  # "beginner", "intermediate", "advanced"
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)

    paper = relationship("UploadedPaper", back_populates="questions")

class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=False)
    user_question = Column(Text, nullable=False)
    ai_answer = Column(Text, nullable=False)
    relevant_sections = Column(Text, nullable=False)  # JSON string or comma separated
    pages = Column(String, nullable=False)  # Comma separated string of pages, e.g. "1, 2"
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    paper = relationship("UploadedPaper", back_populates="chat_history")
