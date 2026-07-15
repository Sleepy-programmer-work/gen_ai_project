# Software Requirements Specification (SRS)
## Project: AI-Based Research Paper Summarization & QA System

---

## 1. Introduction

### 1.1 Purpose
This document details the software requirements for the "AI-Based Research Paper Summarization and Question Answering System." It outlines the functional and non-functional specifications required for local execution, text processing, database persistence, and Google Gemini LLM API orchestration.

### 1.2 Scope
This system is an academic research workspace. It enables users to:
*   Upload and parse PDF-based research papers.
*   Examine NLP preprocessed statistics (tokens, lemmas, named entities, and keywords).
*   Detect structural sections (Abstract, Introduction, Methodology, Results, Discussion, Conclusion, References).
*   Interact with Google's Gemini API via customized prompting strategies to draw short, detailed, and bulleted summaries, alongside key contributions and automatic Q&A.
*   Conduct cited custom question-answering over retrieved page blocks.
*   Perform side-by-side prompt engineering comparison and execution latency tracking.

---

## 2. Overall Description

### 2.1 Product Perspective
The system operates as a self-contained local web application. It uses a decoupled architectural pattern: a FastAPI backend communicating with an SQLite database and spaCy/NLTK engines, and a React TypeScript frontend. The backend is the single interface connecting to external APIs (Google Gemini).

```
+------------------+       REST API       +-----------------+
|  React Frontend  | <==================> | FastAPI Backend |
| (Vite, TS, CSS)  |                      |  (Python 3.12)  |
+------------------+                      +--------+--------+
                                                   |
                             +---------------------+---------------------+
                             |                     |                     |
                             ▼                     ▼                     ▼
                     +---------------+     +---------------+     +---------------+
                     |  SQLite / DB  |     | NLP Engines   |     |  Google API   |
                     | (SQLAlchemy)  |     | (spaCy/NLTK)  |     | (gemini-2.5)  |
                     +---------------+     +---------------+     +---------------+
```

### 2.2 System Features
*   **PDF Upload & Validation**: Accepts local PDF uploads up to 15MB, validating file types and contents.
*   **Multi-Engine Text Extraction**: Extracts text page-by-page using PyMuPDF (primary) and pdfplumber (secondary/fallback).
*   **NLP Preprocessing Pipeline**: Tokenizes text, segments sentences, removes stopwords, performs lemmatization, resolves named entities, and runs noun/adjective keyword frequencies.
*   **Section Segmentation**: Pattern matches header strings to segment paper text.
*   **Comparative Summarization**: Interacts with the Gemini API using Zero-Shot, Few-Shot, Role Prompting, and Chain-of-Thought prompts, returning response time comparisons.
*   **JSON Contribution Parsing**: Structures scientific data (problem, methodology, contributions, datasets, limitations, future work) using schema verification.
*   **Automated Question Builder**: Prepares 15 level-based reading comprehension Q&As.
*   **Cited Custom Q&A**: Uses custom keyword term-frequency retrieval to find relevant text chunks, requests Gemini for responses, and cites source pages and sections.

### 2.3 User Classes and Characteristics
*   **Researchers/Students**: Users who need to quickly evaluate research papers, compare scientific outputs, extract core methodology parameters, and perform interactive QA.

### 2.4 Operating Environment
*   **Operating System**: Windows, Linux, or macOS.
*   **Execution Runtime**: Python 3.12+ (Backend) and Node.js v18+ (Frontend).
*   **Database**: SQLite (embedded).
*   **External Service**: Google Gemini API connection (requires internet access).

### 2.5 Design and Implementation Constraints
*   **No Heavy Orchestration Frameworks**: No use of LangChain, LlamaIndex, CrewAI, AutoGen, or similar.
*   **No Vector Databases**: All retrieval for Q&A must be implemented manually via custom keyword/frequency-matching algorithms on the extracted page chunks.
*   **API Limits**: Subject to Google Gemini's rate-limiting restrictions (requests per minute / tokens per minute).

---

## 3. System Features & Functional Requirements

### 3.1 PDF Upload
*   **Requirement ID**: FR-01
*   **Description**: The user must be able to drag-and-drop or browse for a PDF file to upload.
*   **Inputs**: PDF file.
*   **Outputs**: Database record of UploadedPaper containing raw text, metadata, NLP statistical analysis, and section segmentation.
*   **Validation**:
    *   File must end with `.pdf`.
    *   File size must not exceed 15MB.
    *   File must contain extractable text (non-scanned).

### 3.2 Summarization & Prompt Comparison
*   **Requirement ID**: FR-02
*   **Description**: The user must be able to generate summaries using four different prompting strategies.
*   **Inputs**: Paper ID and chosen prompting strategy (`zero_shot`, `few_shot`, `role_prompting`, `chain_of_thought`).
*   **Outputs**: Short Summary, Detailed Summary, Bullet Point Summary, and response latency (seconds).
*   **Caching**: If a summary has already been generated with the exact same strategy, retrieve it from the database to save API usage.

### 3.3 Contribution Extraction
*   **Requirement ID**: FR-03
*   **Description**: The user can request to parse key parameters of the paper into a structured JSON grid.
*   **Inputs**: Paper ID.
*   **Outputs**: Problem statement, methodology summary, contributions list, datasets used, limitations list, and future work.

### 3.4 Automated Questions
*   **Requirement ID**: FR-04
*   **Description**: The user can view an auto-generated list of 15 questions and answers.
*   **Inputs**: Paper ID.
*   **Outputs**: 5 Beginner Q&As, 5 Intermediate Q&As, and 5 Advanced Q&As.

### 3.5 Custom cited Q&A
*   **Requirement ID**: FR-05
*   **Description**: The user can input custom questions about the paper and receive answers citing exact page numbers and sections.
*   **Inputs**: Paper ID and question text.
*   **Outputs**: Generated answer text, list of matching page numbers, and list of overlapping sections.
*   **Retrieval Heuristic**: Term-frequency keyword matches on page chunks.

---

## 4. Non-Functional Requirements

### 4.1 Performance & Latency
*   Local text processing and NLP preprocessing must execute within 5 seconds for a standard 10-page paper.
*   External API call latency metrics must be calculated and displayed to compare prompt strategies.

### 4.2 Security
*   **API Key Management**: Gemini API keys must be loaded from local environment files (`.env`) and never hardcoded in source code or sent to the client browser.
*   **Local Storage**: Uploaded files and database records must remain on the user's local filesystem (`uploads/` folder and `papers.db` file).

### 4.3 Usability & UI design
*   The application must feature a responsive web layout styled with modern CSS/Tailwind (vibrant icons, clean borders, spacing, micro-animations, loading loaders, error boundaries).
