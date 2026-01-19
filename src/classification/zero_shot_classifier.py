"""
Zero-Shot Email Classifier

This module implements a zero-shot classification system using BART-large-mnli
for categorizing emails without training data.
"""

import logging
from typing import Dict, List, Tuple, Optional

# Optional imports - handle gracefully if not available
try:
    import torch
    from transformers import pipeline
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    torch = None
    pipeline = None

logger = logging.getLogger(__name__)


class ZeroShotClassifier:
    """
    Zero-shot email classifier using BART-large-mnli model.
    
    Uses natural language inference to classify emails into categories
    without requiring training data.
    """
    
    # Default categories for classification
    DEFAULT_CATEGORIES = [
        "authentication",
        "academic",
        "promotional",
        "newsletter",
        "meeting",
        "certification",
        "transactional",
        "spam",
        "general"
    ]
    
    def __init__(self, model_name: str = "facebook/bart-large-mnli", device: Optional[str] = None):
        """
        Initialize zero-shot classifier.
        
        Args:
            model_name: HuggingFace model name (default: facebook/bart-large-mnli)
            device: Device to run model on ('cpu', 'cuda', or None for auto-detect)
        """
        if not TORCH_AVAILABLE:
            raise ImportError(
                "torch and transformers are required for ZeroShotClassifier. "
                "Install with: pip install torch transformers"
            )
        
        self.model_name = model_name
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.pipeline = None
        self._load_model()
    
    def _load_model(self) -> None:
        """Load the zero-shot classification pipeline."""
        try:
            logger.info(f"Loading zero-shot classification model: {self.model_name}")
            logger.info(f"Using device: {self.device}")
            
            self.pipeline = pipeline(
                "zero-shot-classification",
                model=self.model_name,
                device=0 if self.device == "cuda" else -1
            )
            
            logger.info("Zero-shot classification model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading zero-shot classification model: {e}")
            logger.warning("Zero-shot classification will not be available")
            self.pipeline = None
    
    def _extract_email_text(self, email: Dict, max_length: int = 500) -> str:
        """
        Extract and combine email text for classification.
        
        Args:
            email: Email dictionary with subject and body_text
            max_length: Maximum text length (truncate if longer)
            
        Returns:
            Combined text string
        """
        subject = email.get("subject", "") or ""
        body_text = email.get("body_text", "") or ""
        
        # Combine subject and body
        combined = f"{subject} {body_text}".strip()
        
        # Truncate if too long (model has token limits)
        if len(combined) > max_length:
            combined = combined[:max_length] + "..."
        
        return combined
    
    def classify(
        self,
        email: Dict,
        categories: Optional[List[str]] = None
    ) -> Tuple[str, float]:
        """
        Classify a single email.
        
        Args:
            email: Email dictionary with keys:
                - subject: Email subject (str)
                - body_text: Email body text (str)
            categories: List of category labels (default: DEFAULT_CATEGORIES)
            
        Returns:
            Tuple of (category, confidence_score)
            category: Best matching category
            confidence_score: Float between 0.0 and 1.0
            
        Raises:
            RuntimeError: If model is not loaded
        """
        if self.pipeline is None:
            raise RuntimeError("Zero-shot classification model not loaded")
        
        categories = categories or self.DEFAULT_CATEGORIES
        
        # Extract email text
        email_text = self._extract_email_text(email)
        
        if not email_text or len(email_text.strip()) < 5:
            return ("general", 0.3)
        
        try:
            # Run classification
            result = self.pipeline(email_text, categories)
            
            # Extract top category and score
            if result and "labels" in result and "scores" in result:
                top_label = result["labels"][0]
                top_score = result["scores"][0]
                return (top_label, float(top_score))
            else:
                logger.warning("Unexpected classification result format")
                return ("general", 0.3)
        
        except Exception as e:
            logger.error(f"Error in zero-shot classification: {e}")
            return ("general", 0.3)
    
    def classify_batch(
        self,
        emails: List[Dict],
        categories: Optional[List[str]] = None,
        batch_size: int = 32
    ) -> List[Tuple[str, float]]:
        """
        Classify multiple emails in batch.
        
        Args:
            emails: List of email dictionaries
            categories: List of category labels (default: DEFAULT_CATEGORIES)
            batch_size: Number of emails to process at once (for memory management)
            
        Returns:
            List of tuples (category, confidence_score) for each email
            
        Raises:
            RuntimeError: If model is not loaded
        """
        if self.pipeline is None:
            raise RuntimeError("Zero-shot classification model not loaded")
        
        categories = categories or self.DEFAULT_CATEGORIES
        results = []
        
        # Process in batches to manage memory
        for i in range(0, len(emails), batch_size):
            batch = emails[i:i + batch_size]
            
            try:
                # Extract texts for batch
                texts = [self._extract_email_text(email) for email in batch]
                
                # Filter out empty texts
                valid_indices = [j for j, text in enumerate(texts) if text and len(text.strip()) >= 5]
                valid_texts = [texts[j] for j in valid_indices]
                
                if not valid_texts:
                    # All empty, return general for all
                    results.extend([("general", 0.3)] * len(batch))
                    continue
                
                # Run batch classification
                # Pipeline may return single result or list depending on input
                if len(valid_texts) == 1:
                    batch_results = [self.pipeline(valid_texts[0], categories)]
                else:
                    batch_results = self.pipeline(valid_texts, categories)
                
                # Ensure batch_results is a list
                if not isinstance(batch_results, list):
                    batch_results = [batch_results]
                
                # Process results
                batch_output = []
                valid_idx = 0
                for j in range(len(batch)):
                    if j in valid_indices:
                        result = batch_results[valid_idx]
                        
                        if result and "labels" in result and "scores" in result:
                            top_label = result["labels"][0]
                            top_score = result["scores"][0]
                            batch_output.append((top_label, float(top_score)))
                        else:
                            batch_output.append(("general", 0.3))
                        valid_idx += 1
                    else:
                        # Empty email
                        batch_output.append(("general", 0.3))
                
                results.extend(batch_output)
                
            except Exception as e:
                logger.error(f"Error in batch classification (batch {i//batch_size + 1}): {e}")
                # Fallback: classify individually
                for email in batch:
                    try:
                        result = self.classify(email, categories)
                        results.append(result)
                    except Exception as e2:
                        logger.warning(f"Error classifying individual email: {e2}")
                        results.append(("general", 0.3))
        
        return results
