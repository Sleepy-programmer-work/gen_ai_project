# AI-Based Research Paper Summarization and Question Answering System

This is a clean, modular, production-style Web Application designed to solve the challenge of extracting, analyzing, summarizing, and querying scientific literature. Built for a final-year engineering project, the application demonstrates the direct integration of Python, NLP, and the official Google GenAI SDK without relying on heavy abstract AI orchestration frameworks.

---

## 🚀 Key Features

1.  **PDF Extraction**: Page-by-page text parsing using PyMuPDF (fitz) with automatic fallbacks and unicode cleaning.
2.  **NLP Preprocessing**: Sentence tokenization, stopword cleaning, lemmatization, Named Entity Recognition (NER), and keyword extraction using spaCy and NLTK.
3.  **Section Segmentation**: Pattern matching algorithms to separate papers into Abstract, Introduction, Methodology, Results, and Conclusions.
4.  **Multi-Strategy Summarization**: Generates short, detailed, and bulleted summaries, offering side-by-side comparison of prompt strategies (Zero Shot, Few Shot, Role Prompting, and Chain of Thought) along with latency tracking.
5.  **Key Contribution Extraction**: Structured JSON extraction (problem statement, contributions, datasets, limitations, future work) using Gemini schema parameters.
6.  **Auto Question Bank**: Automatic generation of 15 reading comprehension questions categorized into Beginner, Intermediate, and Advanced difficulty levels.
7.  **Cited Q&A Console**: A custom-built keyword RAG pipeline (without vector databases) that finds relevant source pages, matches terms, queries Gemini, and presents cited answers.

---

## 🛠️ Technology Stack

*   **Backend**: Python 3.12+, FastAPI, SQLAlchemy, SQLite, Pydantic, PyMuPDF, spaCy, NLTK
*   **AI Engine**: Official Google GenAI SDK (`google-genai` calling `gemini-2.5-flash`)
*   **Frontend**: React (Vite, TypeScript, Tailwind CSS, Lucide Icons, Axios)

---

## 📂 Project Structure

```
research-paper-ai/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI Route Controllers
│   │   ├── database/     # DB models & SQLAlchemy connections
│   │   ├── schemas/      # Pydantic input/output validators
│   │   ├── services/     # NLP & Gemini logic layers
│   │   ├── utils/        # Loggers & Helpers
│   │   ├── config.py     # Configuration Loader
│   │   └── main.py       # API Bootstrapper
│   └── requirements.txt  # Python requirements
├── frontend/
│   ├── src/
│   │   ├── components/   # Shared UI elements
│   │   ├── pages/        # Dashboard, Upload, Details workspace
│   │   ├── services/     # API Axios client
│   │   ├── App.tsx       # View router controller
│   │   └── index.css     # Tailwind and main CSS styles
│   └── package.json      # NPM dependencies
├── uploads/              # Local storage for uploaded PDF files
├── docs/                 # Detailed Academic Documentation Suite
└── .env                  # Configuration variables (API keys, etc.)
```

---

## 📖 System Documentation Suite

To meet final-year engineering thesis and presentation requirements, comprehensive documentation is provided inside the [docs/](file:///c:/Users/tusha/Documents/vscode/gen_ai_project/docs) directory:

1.  **[Software Requirements Specification (SRS)](file:///c:/Users/tusha/Documents/vscode/gen_ai_project/docs/srs.md)**: Product scope, user requirements, system boundaries, and constraints.
2.  **[High-Level Design (HLD)](file:///c:/Users/tusha/Documents/vscode/gen_ai_project/docs/hld.md)**: Conceptual architecture, deployment setup, and Mermaid sequence diagrams.
3.  **[Low-Level Design (LLD)](file:///c:/Users/tusha/Documents/vscode/gen_ai_project/docs/lld.md)**: Class breakdowns, PyMuPDF parsing heuristics, spaCy/NLTK custom pipeline logic, and Keyword RAG formulas.
4.  **[Database Design](file:///c:/Users/tusha/Documents/vscode/gen_ai_project/docs/database_design.md)**: Relational tables schema, column descriptions, and Entity Relationship Diagram.
5.  **[API Documentation](file:///c:/Users/tusha/Documents/vscode/gen_ai_project/docs/api_docs.md)**: Direct REST endpoints, parameters, JSON payload templates, and response statuses.
6.  **[Installation & Setup Guide](file:///c:/Users/tusha/Documents/vscode/gen_ai_project/docs/installation_guide.md)**: Step-by-step instructions for virtualenvs, NPM installations, and downloading models.
7.  **[User Manual](file:///c:/Users/tusha/Documents/vscode/gen_ai_project/docs/user_manual.md)**: User guide explaining how to navigate pages, interpret latency metrics, extract findings, and view Q&A citations.

---

## ⚡ Quick Start

### 1. Setup Environment
Configure a `.env` file at the root level:
```env
GEMINI_API_KEY="your-google-api-key"
MODEL_NAME="gemini-2.5-flash"
TEMPERATURE="0.2"
MAX_TOKENS="4000"
DATABASE_URL="sqlite:///./papers.db"
UPLOAD_DIR="uploads"
```

### 2. Start Backend API
```bash
# Navigate to project root, activate your environment
.venv\Scripts\activate
# Start Uvicorn server
python -m uvicorn backend.app.main:app --reload
```
Backend API will boot at `http://localhost:8000`. You can inspect the interactive Swagger API documentation at `http://localhost:8000/docs`.

### 3. Start Frontend App
```bash
cd frontend
npm run dev
```
Frontend development server will launch at `http://localhost:5173`. Open it in your browser and upload a paper to begin!
