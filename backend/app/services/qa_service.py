import json
import re
from typing import List, Dict, Any, Tuple
from nltk.corpus import stopwords
from backend.app.services.gemini_service import GeminiService
from backend.app.utils.logging import logger

class QAService:
    @staticmethod
    def _extract_query_keywords(question: str) -> List[str]:
        """Tokenizes the question and filters out punctuation and stopwords."""
        # Clean question
        cleaned = re.sub(r"[^\w\s]", " ", question.lower())
        words = cleaned.split()
        
        # Stopwords list
        try:
            stop_words = set(stopwords.words("english"))
        except Exception:
            # Fallback stopword list if NLTK stopwords aren't loaded
            stop_words = {
                "what", "is", "the", "a", "an", "of", "and", "in", "to", "for", "with",
                "on", "at", "by", "from", "how", "why", "where", "which", "who", "whom",
                "this", "that", "these", "those", "are", "was", "were", "be", "been", "being",
                "have", "has", "had", "do", "does", "did", "can", "could", "should", "would"
            }
            
        keywords = [word for word in words if word not in stop_words and len(word) > 1]
        # If no keywords left, fallback to all words
        return keywords if keywords else words

    @classmethod
    def retrieve_chunks(
        cls, question: str, pages_data: List[Dict[str, Any]], sections: Dict[str, str], top_n: int = 3
    ) -> Tuple[List[Dict[str, Any]], List[str], List[int]]:
        """
        Retrieves the top N page chunks most relevant to the question using Term Frequency matching.
        Also resolves the relevant sections and page numbers.
        """
        keywords = cls._extract_query_keywords(question)
        logger.info(f"QA Retrieval - Extract keywords: {keywords}")
        
        scored_pages = []
        for page in pages_data:
            text_lower = page["text"].lower()
            # Calculate Term Frequency score: how many times keywords appear in this page
            score = sum(text_lower.count(kw) for kw in keywords)
            scored_pages.append((score, page))
            
        # Sort by score in descending order
        scored_pages.sort(key=lambda x: x[0], reverse=True)
        
        # Select top N pages
        top_entries = scored_pages[:top_n]
        retrieved_chunks = [entry[1] for entry in top_entries if entry[0] > 0]
        
        # Fallback: if no pages match, retrieve the first page (usually contains abstract/intro)
        if not retrieved_chunks and pages_data:
            logger.info("No pages matched the query keywords. Falling back to page 1.")
            retrieved_chunks = [pages_data[0]]

        # Extract page numbers
        pages = sorted(list({chunk["page"] for chunk in retrieved_chunks}))

        # Resolve which sections the retrieved chunks belong to
        relevant_sections = set()
        for chunk in retrieved_chunks:
            chunk_sample = chunk["text"][:150].strip()
            matched = False
            for sec_name, sec_text in sections.items():
                if sec_name in ("full_content", "references"):
                    continue
                if chunk_sample and chunk_sample in sec_text:
                    relevant_sections.add(sec_name.capitalize())
                    matched = True
            if not matched:
                # Fallback check: look for section headers inside the chunk text itself
                for sec_name in sections.keys():
                    if sec_name in ("full_content", "references"):
                        continue
                    if sec_name.lower() in chunk["text"].lower()[:200]:
                        relevant_sections.add(sec_name.capitalize())
                        matched = True
                        
        # If still no section matched, label as General Text
        if not relevant_sections:
            relevant_sections.add("General Text")

        return retrieved_chunks, sorted(list(relevant_sections)), pages

    @classmethod
    def answer_question(
        cls, question: str, pages_data_json: str, sections_json: str
    ) -> Dict[str, Any]:
        """
        Retrieves relevant context, passes it with the question to Gemini,
        and returns the answer with page and section references.
        """
        pages_data = json.loads(pages_data_json)
        sections = json.loads(sections_json)
        
        # Retrieve relevant chunks
        chunks, relevant_sections, pages = cls.retrieve_chunks(question, pages_data, sections)
        
        # Format context text
        context_parts = []
        for chunk in chunks:
            context_parts.append(f"--- [PAGE {chunk['page']}] ---\n{chunk['text']}")
        context_text = "\n\n".join(context_parts)

        # Build prompt
        prompt = f"""
You are an expert Q&A system. Answer the user's question based strictly and only on the provided context of a research paper.
If the answer cannot be found in the provided context, state: "I cannot find the answer to this question in the provided context." but try to construct a partial answer if relevant clues exist.

Context text:
{context_text}

Question:
{question}

Answer:
"""
        logger.info(f"Generating QA answer from Gemini for question: '{question}'")
        answer = GeminiService.generate_text(prompt)

        return {
            "answer": answer.strip(),
            "relevant_sections": relevant_sections,
            "pages": pages
        }
