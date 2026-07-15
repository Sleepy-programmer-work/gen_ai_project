class PromptService:
    @staticmethod
    def build_zero_shot_prompt(text: str) -> str:
        """Constructs a basic zero-shot summarization prompt."""
        return f"""
You are given the text of a research paper. Generate a comprehensive summary of this research paper based ONLY on the provided text.

Provide the response in the following format:
SHORT SUMMARY:
[A 1-2 sentence high-level summary of the paper's goal and results]

DETAILED SUMMARY:
[A comprehensive 2-3 paragraph summary of the paper including context, methodology, findings, and conclusion]

BULLET POINT SUMMARY:
- [Key point 1]
- [Key point 2]
- [Key point 3]
- [Key point 4]
- [Key point 5]

---
RESEARCH PAPER TEXT:
{text}
"""

    @staticmethod
    def build_few_shot_prompt(text: str) -> str:
        """Constructs a few-shot summarization prompt with an exemplar paper and summary."""
        return f"""
You are an AI assistant. You will be given a research paper text and you must generate a summary.
Here is an example:
---
EXAMPLE RESEARCH PAPER TEXT:
Title: Deep Residual Learning for Image Recognition
Abstract: Deeper neural networks are more difficult to train. We present a residual learning framework to ease the training of networks that are substantially deeper than those previously used. We explicitly reformulate the layers as learning residual functions with reference to the layer inputs, instead of learning unreferenced functions. We provide comprehensive empirical evidence showing that these residual networks are easier to optimize, and can gain accuracy from considerably increased depth. On the ImageNet dataset we evaluate residual nets with a depth of up to 152 layers—8x deeper than VGG nets but still having lower complexity. An ensemble of these residual nets achieves 3.57% error on the ImageNet test set. This result won the 1st place on the ILSVRC 2015 classification task.

EXAMPLE SUMMARY:
SHORT SUMMARY:
This paper introduces residual learning (ResNet) to simplify the training of deep neural networks by reformulating layers as learning residual functions.

DETAILED SUMMARY:
The authors address the degradation problem in deep networks, where training accuracy saturates and then degrades. They propose a residual learning framework where layers fit a residual mapping (F(x) = H(x) - x) instead of the desired mapping H(x). This is implemented via shortcut connections that perform identity mapping, adding no extra parameters or computational complexity. Empirical evaluations on ImageNet show that residual networks are easy to optimize, reduce training error, and achieve superior accuracy with depths up to 152 layers.

BULLET POINT SUMMARY:
- Introduces residual learning framework to train extremely deep neural networks (up to 152 layers).
- Solves the degradation problem where deeper networks exhibit higher training error.
- Uses identity shortcut connections to bypass layers without adding parameters or complexity.
- Achieves state-of-the-art results on ImageNet classification (3.57% test error) and wins ILSVRC 2015.
- Demonstrates strong generalization across image recognition, detection, and localization tasks.
---

Now, summarize the following research paper text using the exact same format (SHORT SUMMARY, DETAILED SUMMARY, BULLET POINT SUMMARY).

RESEARCH PAPER TEXT:
{text}
"""

    @staticmethod
    def build_role_prompting_prompt(text: str) -> str:
        """Constructs a role-prompting summarization prompt setting Gemini as a peer reviewer."""
        return f"""
You are a world-class Research Scientist, Academic Peer Reviewer, and Subject Matter Expert. 
Your task is to review the following research paper and generate a precise, high-fidelity academic summary that captures the scientific essence of the work.

Analyze the paper deeply and organize your output using the following format:
SHORT SUMMARY:
[A high-level summary of the scientific contribution in 1-2 sentences]

DETAILED SUMMARY:
[A highly professional, peer-review style analysis of the research context, methodology, experimental results, and theoretical claims]

BULLET POINT SUMMARY:
- [Core scientific contribution 1]
- [Core scientific contribution 2]
- [Core scientific contribution 3]
- [Core scientific contribution 4]
- [Core scientific contribution 5]

---
RESEARCH PAPER TEXT:
{text}
"""

    @staticmethod
    def build_chain_of_thought_prompt(text: str) -> str:
        """Constructs a chain-of-thought summarization prompt encouraging step-by-step reasoning first."""
        return f"""
To summarize the following research paper, think step-by-step.
First, draft your internal reasoning in a section labeled "THOUGHT PROCESS", addressing:
1. What is the core problem the authors want to solve?
2. What is the proposed solution or methodology?
3. What are the key experiments and findings?
4. What are the limitations and future directions?

After your step-by-step analysis, output the final summary sections in the exact format:
SHORT SUMMARY:
[1-2 sentences summary]

DETAILED SUMMARY:
[2-3 paragraphs comprehensive summary]

BULLET POINT SUMMARY:
- [Key point 1]
- [Key point 2]
- [Key point 3]
- [Key point 4]
- [Key point 5]

---
RESEARCH PAPER TEXT:
{text}
"""
