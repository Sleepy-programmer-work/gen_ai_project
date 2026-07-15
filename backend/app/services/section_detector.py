import re
from typing import Dict
from backend.app.utils.logging import logger

class SectionDetector:
    # Compile regex patterns matching standard academic paper section headings
    PATTERNS = {
        "abstract": re.compile(r"^(?:abstract|summary)\b", re.IGNORECASE),
        "introduction": re.compile(r"^(?:\d+\.?\s*)?introduction\b", re.IGNORECASE),
        "related_work": re.compile(r"^(?:\d+\.?\s*)?(?:related\s+work|literature\s+review|background)\b", re.IGNORECASE),
        "methodology": re.compile(r"^(?:\d+\.?\s*)?(?:methodology|methods|proposed\s+method|system\s+design|implementation|method)\b", re.IGNORECASE),
        "results": re.compile(r"^(?:\d+\.?\s*)?(?:results|evaluation|experimental\s+results|experiments)\b", re.IGNORECASE),
        "discussion": re.compile(r"^(?:\d+\.?\s*)?discussion\b", re.IGNORECASE),
        "conclusion": re.compile(r"^(?:\d+\.?\s*)?(?:conclusion|conclusions|conclusion\s+and\s+future\s+work)\b", re.IGNORECASE),
        "references": re.compile(r"^(?:references|bibliography)\b", re.IGNORECASE)
    }

    @classmethod
    def detect_sections(cls, raw_text: str) -> Dict[str, str]:
        """
        Segments paper text into sections based on heading patterns.
        
        Returns:
            Dict mapping section keys to section text content.
        """
        lines = raw_text.split("\n")
        sections = {key: [] for key in cls.PATTERNS.keys()}
        sections["full_content"] = []  # Fallback container for unmatched text
        
        current_section = None
        
        for line in lines:
            trimmed = line.strip()
            if not trimmed:
                continue
                
            # If line is short enough, check if it matches a header pattern
            if len(trimmed) < 70:
                matched_section = None
                for section_key, pattern in cls.PATTERNS.items():
                    if pattern.match(trimmed):
                        matched_section = section_key
                        break
                
                if matched_section:
                    current_section = matched_section
                    sections[current_section].append(trimmed)
                    continue

            if current_section:
                sections[current_section].append(line)
            else:
                sections["full_content"].append(line)

        # Join lines for each section
        cleaned_sections = {}
        for key, text_lines in sections.items():
            if key == "full_content":
                # Join lines not assigned to a section
                cleaned_sections[key] = "\n".join(text_lines).strip()
            else:
                cleaned_sections[key] = "\n".join(text_lines).strip()

        # Fallback: if all key sections are empty, partition text proportionally
        empty_key_sections = sum(1 for k, v in cleaned_sections.items() if not v and k != "full_content")
        if empty_key_sections == len(cls.PATTERNS):
            logger.info("No sections detected via header pattern matching. Partitioning text proportionally.")
            full_txt = cleaned_sections["full_content"] or raw_text
            text_len = len(full_txt)
            chunk_size = text_len // len(cls.PATTERNS)
            
            for idx, key in enumerate(cls.PATTERNS.keys()):
                start_idx = idx * chunk_size
                end_idx = (idx + 1) * chunk_size if idx < len(cls.PATTERNS) - 1 else text_len
                cleaned_sections[key] = full_txt[start_idx:end_idx].strip()
        
        # Ensure full_content always equals the entire raw text
        cleaned_sections["full_content"] = raw_text
        return cleaned_sections
