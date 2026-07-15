from backend.app.services.gemini_service import GeminiService
from backend.app.schemas.paper import QuestionsResponse
from backend.app.utils.logging import logger

class QuestionService:
    @classmethod
    def generate_questions(cls, raw_text: str) -> QuestionsResponse:
        """
        Generates 15 questions (5 beginner, 5 intermediate, 5 advanced) with answers
        based on the research paper text.
        
        Returns:
            An instance of the QuestionsResponse schema.
        """
        logger.info("Automatically generating questions and answers from paper text.")
        prompt = f"""
You are a professor evaluating a student's reading of this research paper.
Based on the text below, generate exactly:
- 5 Beginner Questions (High-level concepts, goals, main accomplishments, vocabulary)
- 5 Intermediate Questions (Methodology, specific algorithms, architecture, dataset descriptions, and experiment outcomes)
- 5 Advanced Questions (Theoretical underpinnings, tradeoffs, critical analysis of limitations, future work applicability)

For each question, provide a detailed and accurate answer drawn from the text of the paper.
Make sure the returned JSON matches the requested schema and has exactly 5 items in each list.

---
RESEARCH PAPER TEXT:
{raw_text}
"""
        return GeminiService.generate_structured(prompt, QuestionsResponse)
