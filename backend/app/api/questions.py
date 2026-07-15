from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.database.connection import get_db
from backend.app.database.models import UploadedPaper, GeneratedQuestions as DBQuestion
from backend.app.schemas.paper import QuestionsResponse, QuestionRequest, QuestionAnswerSchema
from backend.app.services.question_service import QuestionService
from backend.app.utils.logging import logger

router = APIRouter(tags=["questions"])

@router.post("/generate-questions", response_model=QuestionsResponse)
def generate_questions(request: QuestionRequest, db: Session = Depends(get_db)):
    """
    Generates or retrieves 15 sample questions and answers (5 beginner, 5 intermediate,
    5 advanced) based on the research paper.
    """
    # 1. Fetch paper from DB
    paper = db.query(UploadedPaper).filter(UploadedPaper.id == request.paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    # 2. Check if questions are already generated in DB
    db_questions = db.query(DBQuestion).filter(DBQuestion.paper_id == request.paper_id).all()
    if db_questions:
        logger.info(f"Returning cached questions for paper {request.paper_id}.")
        
        beginner = [
            QuestionAnswerSchema(question=q.question, answer=q.answer)
            for q in db_questions if q.level == "beginner"
        ]
        intermediate = [
            QuestionAnswerSchema(question=q.question, answer=q.answer)
            for q in db_questions if q.level == "intermediate"
        ]
        advanced = [
            QuestionAnswerSchema(question=q.question, answer=q.answer)
            for q in db_questions if q.level == "advanced"
        ]
        
        return QuestionsResponse(
            beginner=beginner,
            intermediate=intermediate,
            advanced=advanced
        )

    # 3. Generate questions via service
    try:
        questions_data = QuestionService.generate_questions(paper.raw_text)
    except Exception as e:
        logger.error(f"Question generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate questions: {str(e)}")

    # 4. Save generated questions to DB
    for q in questions_data.beginner:
        db.add(DBQuestion(paper_id=request.paper_id, level="beginner", question=q.question, answer=q.answer))
    for q in questions_data.intermediate:
        db.add(DBQuestion(paper_id=request.paper_id, level="intermediate", question=q.question, answer=q.answer))
    for q in questions_data.advanced:
        db.add(DBQuestion(paper_id=request.paper_id, level="advanced", question=q.question, answer=q.answer))
        
    db.commit()

    return questions_data
