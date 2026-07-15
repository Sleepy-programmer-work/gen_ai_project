from backend.app.services.gemini_service import GeminiService
from backend.app.schemas.paper import ContributionResponse
from backend.app.utils.logging import logger

class ContributionService:
    @classmethod
    def extract_contributions(cls, raw_text: str) -> ContributionResponse:
        """
        Calls Gemini using structured JSON output to extract key research paper contributions.
        
        Returns:
            An instance of the ContributionResponse schema.
        """
        logger.info("Extracting research contributions from paper text.")
        prompt = f"""
You are an expert academic reviewer. Analyze the following research paper and extract its core findings and project parameters.
Fill out the required JSON schema fields carefully:
1. "problem_statement": What is the core problem and why is it important?
2. "methodology": How did the authors solve the problem? What algorithms, models, or configurations were used?
3. "contributions": A list of the main scientific contributions of this work.
4. "dataset": What dataset was used? (Name, size, description, or specify if it was synthetically generated/none).
5. "limitations": A list of weaknesses, constraints, or assumptions mentioned in the paper.
6. "future_work": Suggestions for future improvement or research expansion.

---
RESEARCH PAPER TEXT:
{raw_text}
"""
        return GeminiService.generate_structured(prompt, ContributionResponse)
