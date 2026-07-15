from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.database.connection import get_db
from backend.app.database.models import UploadedPaper
from backend.app.schemas.paper import ContributionResponse, ContributionRequest
from backend.app.services.contribution_service import ContributionService
from backend.app.utils.logging import logger

router = APIRouter(tags=["contributions"])

@router.post("/extract-contributions", response_model=ContributionResponse)
def extract_contributions(request: ContributionRequest, db: Session = Depends(get_db)):
    """
    Analyzes the research paper text and extracts key contributions (problem statement,
    methodology, main contributions, dataset, limitations, future work) as structured JSON.
    """
    # 1. Fetch paper from DB
    paper = db.query(UploadedPaper).filter(UploadedPaper.id == request.paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    # 2. Call contribution extraction service
    try:
        contributions = ContributionService.extract_contributions(paper.raw_text)
        return contributions
    except Exception as e:
        logger.error(f"Contribution extraction failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to extract contributions: {str(e)}")
