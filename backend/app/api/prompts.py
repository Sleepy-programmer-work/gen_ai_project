from fastapi import APIRouter
from backend.app.services.prompt_service import PromptService

router = APIRouter(tags=["prompts"])

@router.get("/prompts")
def get_prompts():
    """
    Returns description and prompt templates for all four prompt strategies
    to help users compare prompt designs.
    """
    placeholder_text = "[Research Paper Extracted Text]"
    return {
        "zero_shot": {
            "name": "Zero Shot",
            "description": "Direct request for summarization using only instructions and the target paper text.",
            "prompt_template": PromptService.build_zero_shot_prompt(placeholder_text)
        },
        "few_shot": {
            "name": "Few Shot",
            "description": "Provides an examplar paper and summary pair in the context before the target paper text.",
            "prompt_template": PromptService.build_few_shot_prompt(placeholder_text)
        },
        "role_prompting": {
            "name": "Role Prompting",
            "description": "Assigns a specific professional persona (e.g. World-class peer reviewer) to guide tone and style.",
            "prompt_template": PromptService.build_role_prompting_prompt(placeholder_text)
        },
        "chain_of_thought": {
            "name": "Chain of Thought",
            "description": "Instructs the model to output its step-by-step reasoning before drawing the summary.",
            "prompt_template": PromptService.build_chain_of_thought_prompt(placeholder_text)
        }
    }
