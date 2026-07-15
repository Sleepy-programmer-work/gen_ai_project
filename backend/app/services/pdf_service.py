import fitz  # PyMuPDF
import pdfplumber
import re
from typing import Dict, List, Tuple
from backend.app.utils.logging import logger

class PDFService:
    @staticmethod
    def clean_text(text: str) -> str:
        """Cleans and standardizes raw text from PDF."""
        # Replace multiple spaces with a single space
        text = re.sub(r"[ \t]+", " ", text)
        # Normalize newlines
        text = re.sub(r"\r\n", "\n", text)
        # Reconnect hyphenated words broken at line ends (e.g. "pre-\nprocessing" -> "preprocessing")
        text = re.sub(r"(\w+)-\n(\w+)", r"\1\2", text)
        # Replace multiple consecutive newlines with at most double newlines
        text = re.sub(r"\n{3,}", "\n\n", text)
        # Clean unicode and keep only printable characters + basic whitespace
        text = "".join(ch for ch in text if ch.isprintable() or ch in "\n\r\t")
        return text.strip()

    @classmethod
    def extract_text(cls, filepath: str) -> Tuple[str, List[Dict[str, any]]]:
        """
        Extracts text page-by-page from a PDF file.
        
        Returns:
            Tuple[full_text, list of page dictionaries containing page numbers and text]
        """
        full_text_parts = []
        pages_data = []

        try:
            logger.info(f"Extracting text using PyMuPDF (fitz) from: {filepath}")
            doc = fitz.open(filepath)
            for page_idx, page in enumerate(doc):
                page_num = page_idx + 1
                page_text = page.get_text("text") or ""
                cleaned_page_text = cls.clean_text(page_text)
                
                # Exclude empty pages
                if cleaned_page_text:
                    full_text_parts.append(cleaned_page_text)
                    pages_data.append({
                        "page": page_num,
                        "text": cleaned_page_text
                    })
            doc.close()
        except Exception as e:
            logger.warning(f"PyMuPDF failed with error: {e}. Falling back to pdfplumber...")
            try:
                with pdfplumber.open(filepath) as pdf:
                    for page in pdf.pages:
                        page_num = page.page_number
                        page_text = page.extract_text() or ""
                        cleaned_page_text = cls.clean_text(page_text)
                        if cleaned_page_text:
                            full_text_parts.append(cleaned_page_text)
                            pages_data.append({
                                "page": page_num,
                                "text": cleaned_page_text
                            })
            except Exception as ex:
                logger.error(f"Fallback pdfplumber failed: {ex}")
                raise RuntimeError(f"Failed to extract text from PDF: {ex}")

        full_text = "\n\n".join(full_text_parts)
        return full_text, pages_data
