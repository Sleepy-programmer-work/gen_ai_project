# User Manual
## Project: AI-Based Research Paper Summarization & QA System

This manual explains how to interact with the web application and utilize its features to analyze scientific literature.

---

## 1. Landing Dashboard

When you open the application at `http://localhost:5173`, you will see the **Dashboard Page**:

1.  **Metric Cards**: At the top, three metrics show:
    *   **Papers Uploaded**: Total count of papers parsed in your local database.
    *   **Detected Sections**: The sum of all segmented sections across your documents.
    *   **Format Supported**: Always displays "PDF Documents".
2.  **Papers Catalog**: Lists all uploaded papers with their title (extracted from metadata) and filename, along with the date of upload.
3.  **Actions**:
    *   Click **Analyze** to enter the workspace for that paper.
    *   Click the **Trash Icon** to delete the paper and wipe its files and database records.

---

## 2. Uploading a Research Paper

To upload a new research paper:
1.  Click **Upload Paper** on the top navigation bar.
2.  **Drag and Drop** your PDF file onto the dashed box, or click the box to browse your folders.
3.  **Validation**:
    *   If you select a non-PDF file or a file larger than 15MB, a warning will block submission.
4.  Click **Upload and Parse Paper**.
5.  A loading animation will spin while:
    *   PyMuPDF extracts the raw text.
    *   spaCy and NLTK run tokenization, entity recognition, and keywords extraction.
    *   Section Detector tags the pages.
6.  Once done, you are automatically redirected to the **Paper Workspace**.

---

## 3. Paper Workspace (Details Page)

The Paper Workspace features a tabbed dashboard split into four scientific utilities:

### 3.1 Summaries & Prompt Comparison
This tab lets you evaluate prompt engineering and summary content:

1.  **Select Strategy**: Use the dropdown to choose from:
    *   **Zero Shot**: Straightforward request without examples.
    *   **Few Shot**: Introduces an exemplar paper/summary to the model context.
    *   **Role Prompting**: Tells the model to adopt an expert peer-reviewer persona.
    *   **Chain of Thought**: Forces the model to write out a step-by-step thought draft before writing the summary.
2.  **Generate Summary**: Click the button to send the prompt to Gemini.
3.  **Metrics (Response Time)**: Once generated, the app displays the summary and the exact API execution latency in seconds.
4.  **Compare Strategies**: Once you have generated summaries for 2 or more strategies, a **Compare Strategies** button appears. Click it to view the summaries side-by-side in columns, letting you directly compare response text styles and latency times!

---

### 3.2 Key Contributions
This tab displays structured findings extracted from the paper text:

1.  Click **Extract Contributions** to run the structured JSON parser.
2.  A 6-card grid will display:
    *   **Problem Statement**: What core issue is being researched.
    *   **Methodology**: What mathematical, theoretical, or code techniques are used.
    *   **Main Contributions**: The core novelties introduced.
    *   **Dataset Used**: The corpus or database evaluated in the experiments.
    *   **Limitations**: Weaknesses, parameters, or assumptions made.
    *   **Future Work**: Where the authors recommend taking this project next.

---

### 3.3 Sample Q&A (Comprehension Questions)
This tab generates a study guide directly from the text:

1.  Click **Generate Questions** to build the question list.
2.  Use the selector buttons to filter questions by difficulty:
    *   **Beginner**: Concept definitions and core motivations.
    *   **Intermediate**: Structural models, architectures, and experiment logs.
    *   **Advanced**: Mathematical tradeoffs, theoretical questions, and limitation analyses.
3.  Clicking a difficulty shows 5 Q&A sets mapped to that level.

---

### 3.4 Ask AI (Cited Chat Console)
This tab lets you query the document dynamically:

1.  Type a question in the chat bar (e.g., *"What is the learning rate warmup steps count?"* or *"What baseline did they compare with?"*) and click **Send**.
2.  The backend custom search engine tokenizes your query, removes stopwords, and ranks page text using Term Frequency matching.
3.  The top 3 relevant page chunks are passed as context to Gemini.
4.  Gemini returns a factual answer based *only* on that context.
5.  **Citations**: The chat message displays:
    *   The overlapping sections (e.g. *Methodology*, *Results*).
    *   The exact **Page Numbers** where the context was retrieved!
