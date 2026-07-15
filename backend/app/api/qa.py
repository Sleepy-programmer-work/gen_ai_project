import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.database.connection import get_db
from backend.app.database.models import UploadedPaper, ChatHistory as DBChatHistory
from backend.app.schemas.paper import QAResponse, QARequest
from backend.app.services.qa_service import QAService
from backend.app.utils.logging import logger

router = APIRouter(tags=["qa"])

@router.post("/ask", response_model=QAResponse)
def ask_question(request: QARequest, db: Session = Depends(get_db)):
    """
    Answers a custom user question based on the paper's text using custom keyword RAG.
    Returns the answer along with relevant pages and sections, and logs the Q&A in ChatHistory.
    """
    # 1. Fetch paper from DB
    paper = db.query(UploadedPaper).filter(UploadedPaper.id == request.paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    # 2. Call QA service to retrieve chunks and answer
    try:
        qa_result = QAService.answer_question(
            question=request.question,
            pages_data_json=paper.pages_json,
            sections_json=paper.sections_json
        )
    except Exception as e:
        logger.error(f"Question Answering failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to answer question: {str(e)}")

    # 3. Save to ChatHistory
    db_chat = DBChatHistory(
        paper_id=request.paper_id,
        user_question=request.question,
        ai_answer=qa_result["answer"],
        relevant_sections=json.dumps(qa_result["relevant_sections"]),
        pages=",".join(map(str, qa_result["pages"]))
    )
    db.add(db_chat)
    db.commit()

    return QAResponse(
        answer=qa_result["answer"],
        relevant_sections=qa_result["relevant_sections"],
        pages=qa_result["pages"]
    )
