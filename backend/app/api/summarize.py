from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.database.connection import get_db
from backend.app.database.models import UploadedPaper, Summary as DBSummary
from backend.app.schemas.paper import SummaryResponse, SummaryRequest
from backend.app.services.summarization_service import SummarizationService
from backend.app.utils.logging import logger

router = APIRouter(tags=["summarize"])

@router.post("/summarize", response_model=SummaryResponse)
def summarize_paper(request: SummaryRequest, db: Session = Depends(get_db)):
    """
    Generates a summary (short, detailed, and bulleted) for a research paper
    using the chosen prompt strategy (zero_shot, few_shot, role_prompting, chain_of_thought).
    Returns cached results if available for the same strategy.
    """
    # 1. Fetch paper from DB
    paper = db.query(UploadedPaper).filter(UploadedPaper.id == request.paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    # 2. Check for cached summary with exact same strategy
    cached_summary = db.query(DBSummary).filter(
        DBSummary.paper_id == request.paper_id,
        DBSummary.prompt_strategy == request.prompt_strategy
    ).first()

    if cached_summary:
        logger.info(f"Returning cached summary for paper {request.paper_id} using {request.prompt_strategy}.")
        return cached_summary

    # 3. Call summarization service
    try:
        summary_data = SummarizationService.generate_summary(
            raw_text=paper.raw_text,
            strategy=request.prompt_strategy
        )
    except Exception as e:
        logger.error(f"Summarization failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate summary: {str(e)}")

    # 4. Save summary to DB
    db_summary = DBSummary(
        paper_id=request.paper_id,
        short_summary=summary_data["short_summary"],
        detailed_summary=summary_data["detailed_summary"],
        bullet_summary=summary_data["bullet_summary"],
        prompt_strategy=summary_data["prompt_strategy"],
        response_time=summary_data["response_time"]
    )
    
    db.add(db_summary)
    db.commit()
    db.refresh(db_summary)

    return db_summary
