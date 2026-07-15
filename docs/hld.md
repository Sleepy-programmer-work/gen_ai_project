# High-Level Design (HLD)
## Project: AI-Based Research Paper Summarization & QA System

---

## 1. System Architecture

The application uses a decoupled service-oriented architecture, consisting of a Single Page Application (SPA) React frontend and a FastAPI backend REST service, storing data in a local SQLite file.

```
+--------------------------------------------------------+
|                      React UI                          |
|  (Dashboard, Upload, Prompt Compare, Citations QA)      |
+---------------------------+----------------------------+
                            | HTTP REST
                            ▼
+--------------------------------------------------------+
|                   FastAPI Endpoints                    |
|   (/upload, /summarize, /extract-contributions, /ask)  |
+---------------------------+----------------------------+
                            | Method Invocation
                            ▼
+--------------------------------------------------------+
|                     Service Layer                      |
| (PDF, Preprocessing, Section, Gemini, Summarization,    |
|       Contribution, Questions, QA, Prompts Services)   |
+-----+---------------------+---------------------+------+
      |                     |                     |
      ▼ File I/O            ▼ Process             ▼ HTTPS
+------------+       +-------------+       +-------------+
|  /uploads/ |       | spaCy/NLTK  |       | Google      |
|  Directory |       | NLP Engines |       | Gemini API  |
+------------+       +-------------+       +-------------+
```

---

## 2. Component Diagram

The following diagram shows the logical components of the system and their interactions:

```mermaid
classDiagram
    class ReactApp {
        +DashboardPage
        +UploadPage
        +PaperDetailsPage
    }
    class AxiosClient {
        +uploadPaper()
        +generateSummary()
        +extractContributions()
        +generateQuestions()
        +askQuestion()
    }
    class FastAPIRouter {
        +POST /upload
        +POST /summarize
        +POST /extract-contributions
        +POST /generate-questions
        +POST /ask
    }
    class ServiceLayer {
        +PDFService
        +PreprocessingService
        +SectionDetector
        +GeminiService
        +SummarizationService
        +ContributionService
        +QuestionService
        +QAService
    }
    class Database {
        +UploadedPaper
        +Summary
        +GeneratedQuestions
        +ChatHistory
    }

    ReactApp --> AxiosClient : triggers actions
    AxiosClient --> FastAPIRouter : HTTP Requests
    FastAPIRouter --> ServiceLayer : invokes services
    ServiceLayer --> Database : saves/reads records
```

---

## 3. Sequence Diagrams

### 3.1 Upload → NLP Preprocessing → Section Detection → DB Save
This sequence maps out the complete execution flow from PDF upload to local processing and saving:

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant FE as React Frontend
    participant BE as FastAPI Endpoints
    participant PDF as PDFService
    participant NLP as PreprocessingService
    participant SD as SectionDetector
    participant DB as SQLite / SQLAlchemy

    User->>FE: Selects and drops PDF file
    FE->>BE: POST /upload (file multipart)
    BE->>BE: Validate file (type PDF, size < 15MB)
    BE->>PDF: extract_text(filepath)
    PDF-->>BE: raw_text, pages_data list
    BE->>NLP: preprocess(raw_text)
    NLP-->>BE: sentences, keywords, entities, statistics
    BE->>SD: detect_sections(raw_text)
    SD-->>BE: sections_json structure
    BE->>DB: Write UploadedPaper (filename, title, raw, processed, sections, pages)
    DB-->>BE: Saved record details (ID, metadata)
    BE-->>FE: Return Paper Response (ID, Title, Metadata)
```

### 3.2 Summarization & Prompt Comparison
This sequence illustrates how prompt strategies are chosen, executed, and compared:

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant FE as React Frontend
    participant BE as FastAPI Endpoints
    participant DB as SQLite DB
    participant Prompts as PromptService
    participant Gemini as GeminiService

    User->>FE: Selects prompt strategy & clicks Generate
    FE->>BE: POST /summarize (paper_id, strategy)
    BE->>DB: Check DB for cached Summary record
    alt Summary Cached
        DB-->>BE: Return cached Summary object
    else Not Cached
        BE->>DB: Get raw paper text
        DB-->>BE: raw_text
        BE->>Prompts: build_prompt(strategy, raw_text)
        Prompts-->>BE: prompt_string
        BE->>Gemini: generate_text(prompt_string) (Track response time)
        Gemini-->>BE: raw_summary_text
        BE->>BE: Parse raw summary (short, detailed, bullet)
        BE->>DB: Save Summary (short, detailed, bullet, strategy, latency)
    end
    BE-->>FE: Return SummaryResponse (short, detailed, bullet, latency)
```

### 3.3 Custom cited Q&A (Keyword RAG)
This sequence displays the execution flow of the custom keyword RAG search:

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant FE as React Frontend
    participant BE as FastAPI Endpoints
    participant DB as SQLite DB
    participant QA as QAService
    participant Gemini as GeminiService

    User->>FE: Types question & clicks Send
    FE->>BE: POST /ask (paper_id, question)
    BE->>DB: Retrieve pages_json & sections_json
    DB-->>BE: pages_data, sections_data
    BE->>QA: answer_question(question, pages_data, sections_data)
    QA->>QA: Extract query keywords
    QA->>QA: Score page text chunks using Term Frequency
    QA->>QA: Pick top 3 page chunks
    QA->>QA: Resolve pages & sections citations
    QA->>Gemini: generate_text(prompt with context blocks & question)
    Gemini-->>QA: generated_answer
    QA-->>BE: answer, relevant_sections, page_numbers
    BE->>DB: Log Q&A in ChatHistory
    BE-->>FE: Return QAResponse (answer, sections, pages)
```

---

## 4. Deployment View

The system is deployed locally as two separate runtime environments sharing the local system filesystem.

```mermaid
graph TD
    subgraph Client Browser
        A[React App localhost:5173]
    end
    
    subgraph Local Server Environment
        B[FastAPI / Uvicorn Server localhost:8000]
        C[(SQLite DB papers.db)]
        D[uploads/ Folder]
    end
    
    subgraph Google GCP Cloud
        E[Gemini 2.5 Flash API]
    end

    A -->|HTTP REST Requests| B
    B -->|SQLAlchemy connection| C
    B -->|File read/write| D
    B -->|HTTPS SDK calls| E
```
