from pydantic import BaseModel
from datetime import datetime
from typing import List, Dict, Optional

class PaperBase(BaseModel):
    filename: str
    title: Optional[str] = None

class PaperCreate(PaperBase):
    filepath: str
    raw_text: str
    processed_text: str
    sections_json: str

class PaperResponse(BaseModel):
    id: int
    filename: str
    title: Optional[str]
    upload_date: datetime
    sections: Dict[str, str]

    class Config:
        from_attributes = True

class SummaryRequest(BaseModel):
    paper_id: int
    prompt_strategy: str = "zero_shot"  # zero_shot, few_shot, role_prompting, chain_of_thought

class SummaryResponse(BaseModel):
    id: int
    paper_id: int
    short_summary: str
    detailed_summary: str
    bullet_summary: str
    prompt_strategy: str
    response_time: float

    class Config:
        from_attributes = True

class QuestionRequest(BaseModel):
    paper_id: int

class QuestionAnswerSchema(BaseModel):
    question: str
    answer: str

class QuestionsResponse(BaseModel):
    beginner: List[QuestionAnswerSchema]
    intermediate: List[QuestionAnswerSchema]
    advanced: List[QuestionAnswerSchema]

class QARequest(BaseModel):
    paper_id: int
    question: str

class QAResponse(BaseModel):
    answer: str
    relevant_sections: List[str]
    pages: List[int]

class ChatHistorySchema(BaseModel):
    id: int
    paper_id: int
    user_question: str
    ai_answer: str
    relevant_sections: List[str]
    pages: List[int]
    created_at: datetime

    class Config:
        from_attributes = True

class ContributionRequest(BaseModel):
    paper_id: int

class ContributionResponse(BaseModel):
    problem_statement: str
    methodology: str
    contributions: List[str]
    dataset: str
    limitations: List[str]
    future_work: str
