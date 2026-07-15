# Low-Level Design (LLD)
## Project: AI-Based Research Paper Summarization & QA System

---

## 1. Class & Service Designs

### 1.1 `PDFService`
Responsible for text extraction page-by-page from local files.
*   **Method**: `clean_text(text: str) -> str`
    *   **Logic**:
        *   Replaces tabs and consecutive spaces: `re.sub(r'[ \t]+', ' ', text)`
        *   Reconnects hyphenated word breaks: `re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)`
        *   Standardizes double newlines: `re.sub(r'\n{3,}', '\n\n', text)`
        *   Filters out non-printable ASCII/unicode control characters.
*   **Method**: `extract_text(filepath: str) -> Tuple[str, List[Dict[str, Any]]]`
    *   **Logic**: Opens file using `fitz.open(filepath)`. Loops through pages, gets text, runs `clean_text()`, and maps structure.
    *   **Fallback**: If `fitz` fails, initializes `pdfplumber.open(filepath)` and loops through `pdf.pages`.

---

### 1.2 `PreprocessingService`
Coordinates the NLP preprocessing pipeline using spaCy and NLTK.
*   **Method**: `_get_nlp() -> spacy.Language`
    *   **Logic**: Lazy-loads `en_core_web_sm`. If not installed, calls `spacy.cli.download("en_core_web_sm")`.
*   **Method**: `ensure_nltk_resources() -> None`
    *   **Logic**: Installs `stopwords` and `punkt` dynamically using NLTK downloads if they are missing in the local environment.
*   **Method**: `preprocess(text: str) -> Dict[str, Any]`
    *   **Logic**:
        *   Sentence segmentation: `[sent.text for sent in doc.sents]`
        *   Tokenization: filters out punctuation and whitespace tokens.
        *   Lemmatization: extracts lowercase lemma representation: `token.lemma_.lower()`.
        *   Stopword removal: compares tokens against NLTK stopwords.
        *   NER: extracts `(ent.text, ent.label_)` from `doc.ents`.
        *   Keyword extraction: runs `nltk.probability.FreqDist` over noun, proper noun, and adjective tokens with length > 2. Returns top 20 keywords.

---

### 1.3 `SectionDetector`
Segments the raw paper text into distinct sections based on heading pattern matching.
*   **Patterns (Regular Expressions)**:
    *   `abstract`: `^(?:abstract|summary)\b`
    *   `introduction`: `^(?:\d+\.?\s*)?introduction\b`
    *   `related_work`: `^(?:\d+\.?\s*)?(?:related\s+work|literature\s+review|background)\b`
    *   `methodology`: `^(?:\d+\.?\s*)?(?:methodology|methods|proposed\s+method|system\s+design|implementation|method)\b`
    *   `results`: `^(?:\d+\.?\s*)?(?:results|evaluation|experimental\s+results|experiments)\b`
    *   `discussion`: `^(?:\d+\.?\s*)?discussion\b`
    *   `conclusion`: `^(?:\d+\.?\s*)?(?:conclusion|conclusions|conclusion\s+and\s+future\s+work)\b`
    *   `references`: `^(?:references|bibliography)\b`
*   **Method**: `detect_sections(raw_text: str) -> Dict[str, str]`
    *   **Logic**: Scans text line-by-line. If a line is < 70 chars and matches a pattern, updates `current_section` and appends text.
    *   **Fallback**: If all sections are empty, slices `raw_text` into equal chunks and assigns them to the sections sequentially.

---

### 1.4 `GeminiService`
Handles standard text generation and structured outputs.
*   **Method**: `get_client() -> genai.Client`
    *   **Logic**: Singleton creator for `genai.Client(api_key=settings.GEMINI_API_KEY)`.
*   **Method**: `generate_text(prompt: str, system_instruction: str = None) -> str`
    *   **Logic**: Configures `GenerateContentConfig` with temperature and max tokens. Invokes `client.models.generate_content`.
*   **Method**: `generate_structured(prompt: str, response_schema: Type[T], system_instruction: str = None) -> T`
    *   **Logic**: Configures `GenerateContentConfig(response_mime_type="application/json", response_schema=response_schema)`. Invokes `client.models.generate_content` and validates the returned string using `response_schema.model_validate_json()`.

---

### 1.5 `QAService`
Implements the cited Question Answering (custom keyword RAG search).
*   **Algorithm details (Retrieval & Scoring)**:
    1.  **Keyword Extraction**: Receives the user question, cleans special characters, converts to lowercase, and filters out stopwords.
    2.  **Scoring**: For each page $P_i$ in the document's page array:
        $$Score(P_i) = \sum_{kw \in Keywords} count(kw \text{ in } P_i.text)$$
    3.  **Selection**: Sorts page records in descending order of score. Takes the top 3 page records.
    4.  **Citations resolution**: For each selected page, extracts the first 150 characters. Loops through `sections_json` to locate this exact substring. If found, adds the section name as a citation.
    5.  **LLM Call**: Compiles the context blocks with page numbers, builds the prompt, and queries Gemini.

---

### 1.6 `SummarizationService`
Orchestrates summary generations and latency metrics.
*   **Method**: `generate_summary(raw_text: str, strategy: str) -> Dict[str, Any]`
    *   **Logic**:
        *   Retrieves prompt template from `PromptService`.
        *   Saves `start_time = time.perf_counter()`.
        *   Queries `GeminiService.generate_text()`.
        *   Saves `end_time = time.perf_counter()`. Computes `latency = end_time - start_time`.
        *   Runs regex parser:
            *   Short: Match between `SHORT SUMMARY:` and `DETAILED SUMMARY:`
            *   Detailed: Match between `DETAILED SUMMARY:` and `BULLET POINT SUMMARY:`
            *   Bullet: Match after `BULLET POINT SUMMARY:`

---

## 2. API Schema Verification Models (Pydantic)

FastAPI endpoints enforce type checks using these models:

```python
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

class PaperResponse(BaseModel):
    id: int
    filename: str
    title: Optional[str]
    upload_date: datetime
    sections: Dict[str, str]

class SummaryRequest(BaseModel):
    paper_id: int
    prompt_strategy: str

class SummaryResponse(BaseModel):
    id: int
    paper_id: int
    short_summary: str
    detailed_summary: str
    bullet_summary: str
    prompt_strategy: str
    response_time: float

class ContributionResponse(BaseModel):
    problem_statement: str
    methodology: str
    contributions: List[str]
    dataset: str
    limitations: List[str]
    future_work: str

class QARequest(BaseModel):
    paper_id: int
    question: str

class QAResponse(BaseModel):
    answer: str
    relevant_sections: List[str]
    pages: List[int]
```
