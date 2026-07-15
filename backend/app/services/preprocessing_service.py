import spacy
import nltk
from nltk.corpus import stopwords
from nltk.probability import FreqDist
from typing import Dict, List, Any
from backend.app.utils.logging import logger

class PreprocessingService:
    _nlp = None

    @classmethod
    def _get_nlp(cls):
        """Loads and caches the spaCy language model."""
        if cls._nlp is None:
            try:
                # Try loading the small model
                cls._nlp = spacy.load("en_core_web_sm")
            except OSError:
                logger.info("spaCy model 'en_core_web_sm' not found. Installing dynamically...")
                from spacy.cli import download
                download("en_core_web_sm")
                cls._nlp = spacy.load("en_core_web_sm")
        return cls._nlp

    @classmethod
    def ensure_nltk_resources(cls):
        """Ensures that required NLTK resource packages are downloaded."""
        for resource in ["corpora/stopwords", "tokenizers/punkt"]:
            try:
                nltk.data.find(resource)
            except LookupError:
                name = resource.split("/")[-1]
                logger.info(f"NLTK resource '{name}' not found. Downloading dynamically...")
                nltk.download(name, quiet=True)

    @classmethod
    def preprocess(cls, text: str) -> Dict[str, Any]:
        """
        Executes complete NLP preprocessing pipeline: sentence segmentation,
        tokenization, stopword removal, lemmatization, NER, and keyword extraction.
        
        Returns:
            Dict containing preprocessed results and basic statistics.
        """
        cls.ensure_nltk_resources()
        nlp = cls._get_nlp()

        # Prevent spaCy token limit issues (max 1,000,000 chars) by segmenting if too large
        max_chars = 900000
        doc = nlp(text[:max_chars])

        # 1. Sentence Segmentation
        sentences = [sent.text.strip() for sent in doc.sents if sent.text.strip()]

        # 2. Tokenization & Stopword Filtering & Lemmatization
        nltk_stopwords = set(stopwords.words("english"))
        
        tokens = []
        clean_lemmas = []
        for token in doc:
            if not token.is_punct and not token.is_space:
                tokens.append(token.text)
                is_stop = token.is_stop or token.text.lower() in nltk_stopwords
                if not is_stop:
                    clean_lemmas.append(token.lemma_.lower())

        # 3. Named Entity Recognition (NER)
        entities = []
        seen_entities = set()
        for ent in doc.ents:
            ent_key = (ent.text.strip(), ent.label_)
            if ent_key not in seen_entities:
                seen_entities.add(ent_key)
                entities.append({"text": ent.text.strip(), "label": ent.label_})

        # 4. Keyword Extraction (Using spaCy Part-of-Speech tags and NLTK FreqDist)
        # Select Nouns, Proper Nouns, and Adjectives with length > 2
        filtered_words = [
            token.lemma_.lower()
            for token in doc
            if not token.is_stop
            and token.text.lower() not in nltk_stopwords
            and token.pos_ in ("NOUN", "PROPN", "ADJ")
            and len(token.text) > 2
        ]
        
        freq_dist = FreqDist(filtered_words)
        # Take the top 20 most frequent words as keywords
        keywords = [word for word, freq in freq_dist.most_common(20)]

        return {
            "num_sentences": len(sentences),
            "num_tokens": len(tokens),
            "sentences": sentences[:100],  # Store first 100 sentences for UI preview/storage saving
            "entities": entities[:50],     # Store first 50 unique entities
            "keywords": keywords,
            "stats": {
                "character_count": len(text),
                "word_count": len(text.split()),
                "sentence_count": len(sentences)
            }
        }
