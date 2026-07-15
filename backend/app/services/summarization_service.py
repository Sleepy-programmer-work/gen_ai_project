import time
import re
from typing import Dict, Tuple
from backend.app.services.gemini_service import GeminiService
from backend.app.services.prompt_service import PromptService
from backend.app.utils.logging import logger

class SummarizationService:
    @staticmethod
    def _parse_summary(text: str) -> Tuple[str, str, str]:
        """
        Parses the raw generated text into short, detailed, and bulleted summaries.
        Uses regex and string searches to split headers cleanly.
        """
        short_summary = ""
        detailed_summary = ""
        bullet_summary = ""

        # Normalize newlines
        text = text.replace("\r\n", "\n")

        # Strip "THOUGHT PROCESS" segment if it exists (from Chain of Thought strategy)
        if "THOUGHT PROCESS" in text:
            idx = text.find("SHORT SUMMARY:")
            if idx != -1:
                text = text[idx:]

        # Find Short Summary
        short_match = re.search(r"SHORT SUMMARY:\s*(.*?)(?=DETAILED SUMMARY:|$)", text, re.IGNORECASE | re.DOTALL)
        if short_match:
            short_summary = short_match.group(1).strip()

        # Find Detailed Summary
        detailed_match = re.search(r"DETAILED SUMMARY:\s*(.*?)(?=BULLET POINT SUMMARY:|$)", text, re.IGNORECASE | re.DOTALL)
        if detailed_match:
            detailed_summary = detailed_match.group(1).strip()

        # Find Bullet Point Summary
        bullet_match = re.search(r"BULLET POINT SUMMARY:\s*(.*)", text, re.IGNORECASE | re.DOTALL)
        if bullet_match:
            bullet_summary = bullet_match.group(1).strip()

        # Clean up bullet list formatting
        if bullet_summary:
            lines = [line.strip() for line in bullet_summary.split("\n") if line.strip()]
            cleaned_lines = []
            for line in lines:
                if line.startswith(("-", "*")):
                    cleaned_lines.append(line)
                else:
                    cleaned_lines.append(f"- {line}")
            bullet_summary = "\n".join(cleaned_lines)

        # Fallbacks for parsing errors or unformatted Gemini outputs
        if not short_summary and not detailed_summary and not bullet_summary:
            logger.warning("Summary parsing failed to match standard headers. Implementing fallbacks.")
            sentences = [s.strip() for s in text.split(".") if s.strip()]
            short_summary = sentences[0] + "." if sentences else "Summary not generated."
            detailed_summary = text
            bullet_summary = "\n".join(f"- {s}." for s in sentences[:5]) if sentences else "- Summary not generated."
        else:
            if not short_summary and detailed_summary:
                sentences = [s.strip() for s in detailed_summary.split(".") if s.strip()]
                short_summary = sentences[0] + "." if sentences else "Summary not generated."
            if not detailed_summary:
                detailed_summary = text
            if not bullet_summary and detailed_summary:
                sentences = [s.strip() for s in detailed_summary.split(".") if s.strip()]
                bullet_summary = "\n".join(f"- {s}." for s in sentences[:5]) if sentences else "- Summary not generated."

        return short_summary, detailed_summary, bullet_summary

    @classmethod
    def generate_summary(cls, raw_text: str, strategy: str = "zero_shot") -> Dict[str, any]:
        """
        Builds the summary prompt according to the strategy, calls Gemini API,
        measures response time, and parses the output.
        """
        # Determine and build prompt
        if strategy == "few_shot":
            prompt = PromptService.build_few_shot_prompt(raw_text)
        elif strategy == "role_prompting":
            prompt = PromptService.build_role_prompting_prompt(raw_text)
        elif strategy == "chain_of_thought":
            prompt = PromptService.build_chain_of_thought_prompt(raw_text)
        else:
            prompt = PromptService.build_zero_shot_prompt(raw_text)

        # Measure API execution latency
        start_time = time.perf_counter()
        raw_response = GeminiService.generate_text(prompt)
        end_time = time.perf_counter()
        
        response_time = end_time - start_time
        logger.info(f"Summary generated successfully in {response_time:.4f} seconds using {strategy}.")

        short, detailed, bullet = cls._parse_summary(raw_response)

        return {
            "short_summary": short,
            "detailed_summary": detailed,
            "bullet_summary": bullet,
            "prompt_strategy": strategy,
            "response_time": response_time
        }
