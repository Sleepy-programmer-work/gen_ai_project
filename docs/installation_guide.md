# Installation and Setup Guide
## Project: AI-Based Research Paper Summarization & QA System

This guide outlines the step-by-step instructions to set up and run the system locally on your computer.

---

## 1. Prerequisites

Ensure you have the following software installed:
1.  **Python 3.12 or 3.13**: Download from [python.org](https://www.python.org/downloads/).
2.  **Node.js (v18 or higher)**: Download from [nodejs.org](https://nodejs.org/).
3.  **Google Gemini API Key**: Obtain a free API key from [Google AI Studio](https://aistudio.google.com/).

---

## 2. Directory Structure Setup

Make sure your directory structure matches the following setup:
```
research-paper-ai/
├── backend/
│   └── app/
├── frontend/
└── .env (workspace root)
```

---

## 3. Backend Setup

### 3.1 Create and Activate Virtual Environment
Open PowerShell or Command Prompt at the project root directory and run:

```powershell
# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows)
.venv\Scripts\activate

# Activate virtual environment (macOS/Linux)
source .venv/bin/activate
```

### 3.2 Install Dependencies
Install the required packages listed in `requirements.txt`:

```bash
pip install -r backend/requirements.txt
```

### 3.3 Download NLP Preprocessing Models
To download the spaCy English vocabulary model and the NLTK punctuation/stopword tokenizers, run:

```bash
# Download spaCy model
python -m spacy download en_core_web_sm

# Download NLTK corpora
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt')"
```

---

## 4. Frontend Setup

Navigate into the `frontend` folder and install the node dependencies:

```bash
# Navigate to frontend folder
cd frontend

# Install package dependencies
npm install
```

This installs React, Vite, TypeScript, Tailwind CSS, Lucide Icons, and Axios.

---

## 5. Configuration (`.env`)

Create a file named `.env` at the root of the project (`research-paper-ai/.env`) and add the following variables:

```env
# REQUIRED: Insert your Google Gemini API Key here
GEMINI_API_KEY="AIzaSyYourKeyHere..."

# Optional Configuration Defaults
MODEL_NAME="gemini-2.5-flash"
TEMPERATURE="0.2"
MAX_TOKENS="4000"
DATABASE_URL="sqlite:///./papers.db"
UPLOAD_DIR="uploads"
```

> [!IMPORTANT]
> Keep the `.env` file secure. Do not check it into git or public repositories.

---

## 6. Running the Application

### 6.1 Run the Backend
With the virtual environment activated, start the FastAPI development server from the project root:

```bash
python -m uvicorn backend.app.main:app --reload
```

*   **API Address**: `http://localhost:8000`
*   **Swagger API Docs**: `http://localhost:8000/docs` (Use this interactive page to test endpoints directly).

### 6.2 Run the Frontend
In a separate terminal tab, navigate to the `frontend` directory and start the Vite dev server:

```bash
cd frontend
npm run dev
```

*   **App Address**: `http://localhost:5173`

---

## 7. Troubleshooting

*   **Gemini API Key Authentication Failure**:
    *   *Error*: `APIKeyNotValid` or similar error from google-genai.
    *   *Fix*: Ensure your key is pasted correctly inside `.env` without surrounding quotes if there are duplicate quotes, and make sure the server was restarted after changing the `.env` file.
*   **Unicode/PyMuPDF Parsing Issues**:
    *   *Error*: Empty text extracted.
    *   *Explanation*: Scanned PDFs (which are images rather than selectable text) are not supported. Only digital, text-based PDF documents are readable.
*   **CORS Connection Errors**:
    *   *Error*: Axios network error on frontend console.
    *   *Fix*: Verify that the FastAPI backend is online on port 8000 and that no other local application is running on port 8000.
