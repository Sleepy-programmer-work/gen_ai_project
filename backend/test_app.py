import json
from app.services.pdf_service import PDFService
from app.services.preprocessing_service import PreprocessingService
from app.services.section_detector import SectionDetector
from app.services.qa_service import QAService

def test_pdf_cleaning():
    print("Testing PDF cleaning logic...")
    raw = "This is a pre-\nprocessing step.  Multiple   spaces here."
    cleaned = PDFService.clean_text(raw)
    assert "preprocessing" in cleaned
    assert "  " not in cleaned
    print("[OK] PDF cleaning logic passed.")

def test_section_detector():
    print("Testing Section Detector pattern matching...")
    sample_paper = """
Abstract
This paper proposes a new method...

Introduction
Deep neural networks have revolutionized...

Methodology
Our proposed method consists of...

Results
We evaluated our system...

References
1. Attention Is All You Need.
    """
    sections = SectionDetector.detect_sections(sample_paper)
    assert sections["abstract"] != ""
    assert "proposal" in sections["abstract"].lower() or "method" in sections["abstract"].lower()
    assert "Deep neural networks" in sections["introduction"]
    assert "proposed method" in sections["methodology"]
    assert "Attention" in sections["references"]
    print("[OK] Section detector headings division passed.")

def test_preprocessing():
    print("Testing NLP Preprocessing pipeline...")
    sample_text = "The Transformer is a novel neural network architecture. It uses self-attention. DeepMind is located in London."
    processed = PreprocessingService.preprocess(sample_text)
    
    # Check key elements
    assert processed["num_tokens"] > 0
    assert "transformer" in processed["keywords"] or "neural" in processed["keywords"] or "architecture" in processed["keywords"]
    
    # Check NER
    entities = [ent["text"] for ent in processed["entities"]]
    assert any("DeepMind" in ent or "London" in ent for ent in entities)
    print("[OK] NLP Preprocessing (sentences, tokens, lemmas, NER, keywords) passed.")

def test_qa_retrieval():
    print("Testing Cited Q&A custom Keyword RAG retrieval...")
    pages_data = [
        {"page": 1, "text": "Abstract. This paper presents a new model for sequence transduction. The model uses self-attention."},
        {"page": 2, "text": "Methodology. We train the network using the Adam optimizer. The batch size is set to 256 and learning rate is 0.001."},
        {"page": 3, "text": "Results. The model achieves a BLEU score of 28.4 on English-German translation."}
    ]
    sections = {
        "abstract": "Abstract. This paper presents a new model for sequence transduction. The model uses self-attention.",
        "methodology": "Methodology. We train the network using the Adam optimizer. The batch size is set to 256 and learning rate is 0.001.",
        "results": "Results. The model achieves a BLEU score of 28.4 on English-German translation."
    }

    # Ask a question related to page 2 (Methodology)
    question = "What is the batch size and optimizer?"
    chunks, relevant_sections, pages = QAService.retrieve_chunks(question, pages_data, sections)
    
    assert 2 in pages
    assert "Methodology" in relevant_sections
    print("[OK] Custom Keyword RAG Retrieval (TF ranking, page resolving, section matching) passed.")

if __name__ == "__main__":
    print("=== STARTING BACKEND PIPELINE VERIFICATION ===")
    test_pdf_cleaning()
    test_section_detector()
    test_preprocessing()
    test_qa_retrieval()
    print("=== ALL BACKEND PIPELINES SUCCESSFULLY VERIFIED ===")
