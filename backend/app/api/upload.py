import os
import json
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from backend.app.database.connection import get_db
from backend.app.database.models import UploadedPaper
from backend.app.services.pdf_service import PDFService
from backend.app.services.preprocessing_service import PreprocessingService
from backend.app.services.section_detector import SectionDetector
from backend.app.config import settings
from backend.app.utils.logging import logger
from backend.app.schemas.paper import PaperResponse

router = APIRouter(tags=["papers"])

@router.post("/upload", response_model=PaperResponse)
def upload_paper(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Uploads a PDF research paper, extracts text, performs NLP preprocessing,
    runs section detection, and stores the metadata and contents in the database.
    """
    # 1. Validate file extension
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # Create uploads directory if it doesn't exist
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    filepath = os.path.join(settings.UPLOAD_DIR, file.filename)

    # 2. Store locally and validate size (Max 15MB)
    max_size = 15 * 1024 * 1024
    size = 0
    try:
        with open(filepath, "wb") as buffer:
            while chunk := file.file.read(8192):
                size += len(chunk)
                if size > max_size:
                    buffer.close()
                    os.remove(filepath)
                    raise HTTPException(status_code=400, detail="File size exceeds maximum limit of 15MB.")
                buffer.write(chunk)
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Failed to save uploaded file: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to store file: {str(e)}")

    # 3. Extract text from PDF
    try:
        raw_text, pages_data = PDFService.extract_text(filepath)
    except Exception as e:
        if os.path.exists(filepath):
            os.remove(filepath)
        raise HTTPException(status_code=400, detail=f"Failed text extraction: {str(e)}")

    if not raw_text.strip():
        if os.path.exists(filepath):
            os.remove(filepath)
        raise HTTPException(status_code=400, detail="PDF has no extractable text. Scanned PDFs are not supported.")

    # 4. Infer or extract Title
    title = file.filename
    try:
        import fitz
        doc = fitz.open(filepath)
        meta_title = doc.metadata.get("title")
        if meta_title and meta_title.strip() and len(meta_title.strip()) > 3:
            title = meta_title.strip()
        doc.close()
    except Exception:
        pass

    # 5. NLP Preprocessing
    try:
        processed_data = PreprocessingService.preprocess(raw_text)
    except Exception as e:
        logger.error(f"NLP preprocessing failed: {e}")
        processed_data = {
            "num_sentences": 0,
            "num_tokens": 0,
            "sentences": [],
            "entities": [],
            "keywords": [],
            "stats": {"character_count": len(raw_text), "word_count": len(raw_text.split()), "sentence_count": 0}
        }

    # 6. Section Detection
    try:
        sections = SectionDetector.detect_sections(raw_text)
    except Exception as e:
        logger.error(f"Section detection failed: {e}")
        sections = {"full_content": raw_text}

    # 7. Save to Database
    db_paper = UploadedPaper(
        filename=file.filename,
        filepath=filepath,
        title=title,
        raw_text=raw_text,
        processed_text=json.dumps(processed_data),
        sections_json=json.dumps(sections),
        pages_json=json.dumps(pages_data)
    )

    db.add(db_paper)
    db.commit()
    db.refresh(db_paper)

    return PaperResponse(
        id=db_paper.id,
        filename=db_paper.filename,
        title=db_paper.title,
        upload_date=db_paper.upload_date,
        sections=sections
    )

@router.get("/papers", response_model=List[PaperResponse])
def list_papers(db: Session = Depends(get_db)):
    """Retrieves all uploaded papers metadata."""
    papers = db.query(UploadedPaper).all()
    response = []
    for paper in papers:
        try:
            sections = json.loads(paper.sections_json)
        except Exception:
            sections = {"full_content": paper.raw_text}
            
        response.append(
            PaperResponse(
                id=paper.id,
                filename=paper.filename,
                title=paper.title,
                upload_date=paper.upload_date,
                sections=sections
            )
        )
    return response

@router.get("/paper/{id}", response_model=PaperResponse)
def get_paper(id: int, db: Session = Depends(get_db)):
    """Retrieves a single paper's details by ID."""
    paper = db.query(UploadedPaper).filter(UploadedPaper.id == id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
        
    try:
        sections = json.loads(paper.sections_json)
    except Exception:
        sections = {"full_content": paper.raw_text}

    return PaperResponse(
        id=paper.id,
        filename=paper.filename,
        title=paper.title,
        upload_date=paper.upload_date,
        sections=sections
    )

@router.delete("/paper/{id}")
def delete_paper(id: int, db: Session = Depends(get_db)):
    """Deletes a paper, its local PDF file, and all cascading database relations."""
    paper = db.query(UploadedPaper).filter(UploadedPaper.id == id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    # Remove the local file if it exists
    if os.path.exists(paper.filepath):
        try:
            os.remove(paper.filepath)
        except Exception as e:
            logger.error(f"Failed to delete local file {paper.filepath}: {e}")

    # Delete from DB (cascades summaries, questions, chat history)
    db.delete(paper)
    db.commit()
    return {"detail": "Paper deleted successfully"}
