# REST API Documentation
## Project: AI-Based Research Paper Summarization & QA System

---

## 1. Base Configurations

*   **Development Base URL**: `http://localhost:8000`
*   **Response Format**: `application/json`
*   **Interactive UI**: Swagger docs are auto-generated on `/docs`

---

## 2. Endpoint Catalog

### 2.1 Upload Paper
*   **HTTP Method**: `POST`
*   **Route**: `/upload`
*   **Description**: Uploads a research paper PDF, parses text page-by-page, pre-processes it, and saves metadata.
*   **Request Content Type**: `multipart/form-data`
*   **Parameters**:
    *   `file` (binary): PDF document (Max 15MB).
*   **Response Status**: `200 OK`
*   **Sample Response**:
```json
{
  "id": 1,
  "filename": "attention_is_all_you_need.pdf",
  "title": "Attention Is All You Need",
  "upload_date": "2026-07-15T12:00:00Z",
  "sections": {
    "abstract": "The dominant sequence transduction models...",
    "introduction": "Recurrent neural networks, long short-term memory...",
    "methodology": "The Transformer model architecture..."
  }
}
```

---

### 2.2 List All Papers
*   **HTTP Method**: `GET`
*   **Route**: `/papers`
*   **Description**: Retrieves a list of all processed papers.
*   **Response Status**: `200 OK`
*   **Sample Response**:
```json
[
  {
    "id": 1,
    "filename": "attention_is_all_you_need.pdf",
    "title": "Attention Is All You Need",
    "upload_date": "2026-07-15T12:00:00Z",
    "sections": {
      "abstract": "The dominant sequence transduction models..."
    }
  }
]
```

---

### 2.3 Get Paper Details
*   **HTTP Method**: `GET`
*   **Route**: `/paper/{id}`
*   **Description**: Retrieves full metadata and segmented section content of a specific paper.
*   **Response Status**: `200 OK` / `404 Not Found`
*   **Sample Response**:
```json
{
  "id": 1,
  "filename": "attention_is_all_you_need.pdf",
  "title": "Attention Is All You Need",
  "upload_date": "2026-07-15T12:00:00Z",
  "sections": {
    "abstract": "The dominant sequence transduction models...",
    "introduction": "Recurrent neural networks...",
    "methodology": "The Transformer model architecture..."
  }
}
```

---

### 2.4 Delete Paper
*   **HTTP Method**: `DELETE`
*   **Route**: `/paper/{id}`
*   **Description**: Deletes paper file and wipes all cascading summaries, questions, and chats from the database.
*   **Response Status**: `200 OK` / `404 Not Found`
*   **Sample Response**:
```json
{
  "detail": "Paper deleted successfully"
}
```

---

### 2.5 Generate Summary
*   **HTTP Method**: `POST`
*   **Route**: `/summarize`
*   **Description**: Generates short, detailed, and bullet summaries using the selected prompting strategy. Returns cached output if available.
*   **Request Body (`application/json`)**:
```json
{
  "paper_id": 1,
  "prompt_strategy": "zero_shot"
}
```
*   **Response Status**: `200 OK` / `404 Not Found`
*   **Sample Response**:
```json
{
  "id": 1,
  "paper_id": 1,
  "short_summary": "This paper presents the Transformer architecture...",
  "detailed_summary": "The authors propose the Transformer, a novel sequence transduction model...",
  "bullet_summary": "- Replaces recurrent LSTM/GRU layers with Self-Attention.\n- Speeds up training times.\n- Achieves BLEU scores of 28.4 on WMT Translation task.",
  "prompt_strategy": "zero_shot",
  "response_time": 4.12
}
```

---

### 2.6 Extract Key Contributions
*   **HTTP Method**: `POST`
*   **Route**: `/extract-contributions`
*   **Description**: Extracts problem statements, methodology parameters, contributions list, dataset, limitations, and future work.
*   **Request Body (`application/json`)**:
```json
{
  "paper_id": 1
}
```
*   **Response Status**: `200 OK` / `404 Not Found`
*   **Sample Response**:
```json
{
  "problem_statement": "Sequence transduction models rely on recurrent neural networks, creating sequence bottlenecks.",
  "methodology": "Introduces self-attention mechanism (Transformer) bypassing recurrent layers.",
  "contributions": [
    "First sequence transduction model relying entirely on self-attention.",
    "Significant reduction in training times.",
    "State-of-the-art results on translation benchmarks."
  ],
  "dataset": "WMT 2014 English-German and English-French datasets.",
  "limitations": [
    "High memory requirements for long sequence inputs.",
    "Quadratic complexity relative to sequence lengths."
  ],
  "future_work": "Extend attention models to modalities other than text like images, video, and audio."
}
```

---

### 2.7 Generate Questions
*   **HTTP Method**: `POST`
*   **Route**: `/generate-questions`
*   **Description**: Automatically compiles 15 questions and answers mapped by beginner, intermediate, and advanced levels.
*   **Request Body (`application/json`)**:
```json
{
  "paper_id": 1
}
```
*   **Response Status**: `200 OK` / `404 Not Found`
*   **Sample Response**:
```json
{
  "beginner": [
    {
      "question": "What is the main goal of the Transformer model?",
      "answer": "To perform sequence transduction tasks like translation without using recurrent neural networks."
    }
  ],
  "intermediate": [],
  "advanced": []
}
```

---

### 2.8 Custom Q&A (Cited Search)
*   **HTTP Method**: `POST`
*   **Route**: `/ask`
*   **Description**: Custom search QA. Leverages keyword retrieval to find top chunks and queries Gemini.
*   **Request Body (`application/json`)**:
```json
{
  "paper_id": 1,
  "question": "What optimizer was used and what was its learning rate?"
}
```
*   **Response Status**: `200 OK` / `404 Not Found`
*   **Sample Response**:
```json
{
  "answer": "The authors used the Adam optimizer with beta1=0.9, beta2=0.98, and epsilon=1e-9. The learning rate was varied dynamically using a warmup schedule.",
  "relevant_sections": [
    "Methodology",
    "Results"
  ],
  "pages": [
    7,
    8
  ]
}
```

---

### 2.9 Get Prompt Strategies
*   **HTTP Method**: `GET`
*   **Route**: `/prompts`
*   **Description**: Exposes system prompts and strategy descriptions for learning comparison.
*   **Response Status**: `200 OK`
*   **Sample Response**:
```json
{
  "zero_shot": {
    "name": "Zero Shot",
    "description": "Direct request for summarization using only instructions...",
    "prompt_template": "You are given the text of a research paper..."
  }
}
```
