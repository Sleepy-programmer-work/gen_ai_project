# Database Design
## Project: AI-Based Research Paper Summarization & QA System

---

## 1. Database Overview

The system uses **SQLite**, a lightweight, self-contained relational database management system. Access is handled in Python using **SQLAlchemy ORM (Object-Relational Mapping)**. The database schema features cascading deletes: deleting a paper will automatically delete all child summaries, questions, and chat history.

---

## 2. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    papers ||--o{ summaries : "1-to-N (Cascade Delete)"
    papers ||--o{ questions : "1-to-N (Cascade Delete)"
    papers ||--o{ chat_history : "1-to-N (Cascade Delete)"

    papers {
        INTEGER id PK "Auto-Increment"
        VARCHAR filename "NOT NULL"
        VARCHAR filepath "NOT NULL"
        VARCHAR title "NULL"
        DATETIME upload_date "DEFAULT utcnow"
        TEXT raw_text "NOT NULL"
        TEXT processed_text "NOT NULL (JSON string)"
        TEXT sections_json "NOT NULL (JSON string)"
        TEXT pages_json "NOT NULL (JSON string)"
    }

    summaries {
        INTEGER id PK "Auto-Increment"
        INTEGER paper_id FK "REFERENCES papers.id"
        TEXT short_summary "NOT NULL"
        TEXT detailed_summary "NOT NULL"
        TEXT bullet_summary "NOT NULL"
        VARCHAR prompt_strategy "NOT NULL"
        FLOAT response_time "NOT NULL"
    }

    questions {
        INTEGER id PK "Auto-Increment"
        INTEGER paper_id FK "REFERENCES papers.id"
        VARCHAR level "NOT NULL"
        TEXT question "NOT NULL"
        TEXT answer "NOT NULL"
    }

    chat_history {
        INTEGER id PK "Auto-Increment"
        INTEGER paper_id FK "REFERENCES papers.id"
        TEXT user_question "NOT NULL"
        TEXT ai_answer "NOT NULL"
        TEXT relevant_sections "NOT NULL (JSON list string)"
        VARCHAR pages "NOT NULL (Comma-separated list)"
        DATETIME created_at "DEFAULT utcnow"
    }
```

---

## 3. Data Dictionary

### 3.1 Table: `papers`
Stores metadata and parsed contents of the uploaded research paper PDF.

| Column Name | Data Type | Key / Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique identifier for each uploaded paper. |
| `filename` | VARCHAR | NOT NULL | Original filename of the uploaded PDF. |
| `filepath` | VARCHAR | NOT NULL | Local path where the PDF is stored in `uploads/`. |
| `title` | VARCHAR | NULLABLE | Paper title, extracted from metadata or falls back to filename. |
| `upload_date`| DATETIME | DEFAULT current_timestamp | Date and time the file was processed. |
| `raw_text` | TEXT | NOT NULL | Raw text content extracted page-by-page. |
| `processed_text`| TEXT | NOT NULL | JSON string containing spaCy/NLTK tokens, entities, keywords. |
| `sections_json`| TEXT | NOT NULL | JSON string mapping section names to text segments. |
| `pages_json` | TEXT | NOT NULL | JSON string storing list of page text mappings for Cited QA. |

### 3.2 Table: `summaries`
Stores generated summaries for different prompting strategies.

| Column Name | Data Type | Key / Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique identifier for the summary. |
| `paper_id` | INTEGER | FOREIGN KEY -> `papers.id` | Identifies the parent research paper. Cascade on delete. |
| `short_summary`| TEXT | NOT NULL | A 1-2 sentence high-level summary. |
| `detailed_summary`| TEXT | NOT NULL | A 2-3 paragraph detailed summary. |
| `bullet_summary`| TEXT | NOT NULL | Key takeaway bullet points. |
| `prompt_strategy`| VARCHAR | NOT NULL | Prompting strategy used (`zero_shot`, `few_shot`, etc). |
| `response_time`| FLOAT | NOT NULL | Latency tracking of the Gemini API call in seconds. |

### 3.3 Table: `questions`
Stores auto-generated sample questions and answers categorized by difficulty.

| Column Name | Data Type | Key / Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique identifier for the question item. |
| `paper_id` | INTEGER | FOREIGN KEY -> `papers.id` | Identifies the parent paper. Cascade on delete. |
| `level` | VARCHAR | NOT NULL | Question difficulty level (`beginner`, `intermediate`, `advanced`). |
| `question` | TEXT | NOT NULL | Auto-generated question string. |
| `answer` | TEXT | NOT NULL | Auto-generated answer string. |

### 3.4 Table: `chat_history`
Logs custom Q&A sessions initiated by the user for custom literature search.

| Column Name | Data Type | Key / Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique identifier for the QA chat record. |
| `paper_id` | INTEGER | FOREIGN KEY -> `papers.id` | Identifies the parent paper. Cascade on delete. |
| `user_question`| TEXT | NOT NULL | Question typed by the user. |
| `ai_answer` | TEXT | NOT NULL | Generated response text from Gemini. |
| `relevant_sections`| TEXT | NOT NULL | JSON string list representing cited sections (e.g. `["Methodology"]`). |
| `pages` | VARCHAR | NOT NULL | Comma-separated list of cited page numbers (e.g. `"2,3"`). |
| `created_at` | DATETIME | DEFAULT current_timestamp | Date and time of the interaction. |

---

## 4. Indexes & Performance Tuning

To optimize local database queries, the following indexes are generated automatically:
1.  **`ix_papers_id`**: Generated automatically on the primary key.
2.  **`ix_summaries_id`**: Generated on the summaries primary key.
3.  **`ix_questions_id`**: Generated on the questions primary key.
4.  **`ix_chat_history_id`**: Generated on the chat history primary key.
5.  **Foreign Key Indices**: In SQLite, queries searching child tables by `paper_id` benefit from lookup speeds due to the relational foreign key mappings.
