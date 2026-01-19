"""
Hybrid Email Classifier

This module implements a hybrid classification system that combines
rule-based and zero-shot classification for optimal accuracy.
"""

import logging
import time
from typing import Dict, List, Tuple, Optional

from src.classification.rule_based_classifier import RuleBasedClassifier
from src.classification.zero_shot_classifier import ZeroShotClassifier

logger = logging.getLogger(__name__)


class HybridClassifier:
    """
    Hybrid email classifier combining rule-based and zero-shot methods.
    
    Uses rule-based classifier for fast, high-confidence matches,
    and falls back to zero-shot classifier for ambiguous cases.
    """
    
    def __init__(
        self,
        rule_classifier: Optional[RuleBasedClassifier] = None,
        zero_shot_classifier: Optional[ZeroShotClassifier] = None
    ):
        """
        Initialize hybrid classifier.
        
        Args:
            rule_classifier: RuleBasedClassifier instance (created if not provided)
            zero_shot_classifier: ZeroShotClassifier instance (created if not provided)
        """
        self.rule_classifier = rule_classifier or RuleBasedClassifier()
        self.zero_shot_classifier = zero_shot_classifier
        
        # Check if zero-shot is available
        if self.zero_shot_classifier is None:
            try:
                self.zero_shot_classifier = ZeroShotClassifier()
            except (ImportError, Exception) as e:
                logger.warning(f"Zero-shot classifier not available: {e}")
                self.zero_shot_classifier = None
    
    def classify(self, email: Dict) -> Tuple[str, float]:
        """
        Classify email using hybrid approach.
        
        Hybrid logic:
        1. Run rule-based classifier
        2. If rule-based confidence > 0.8: Use rule-based result
        3. If rule-based confidence ≤ 0.8: Run zero-shot classifier
        4. Compare results, use higher confidence
        5. If both low confidence (<0.5): Use zero-shot result (more flexible)
        
        Args:
            email: Email dictionary with keys:
                - subject: Email subject (str)
                - body_text: Email body text (str)
                - from_email: Sender email address (str)
                
        Returns:
            Tuple of (category, confidence_score)
        """
        start_time = time.time()
        classifier_used = "rule-based"
        
        try:
            # Step 1: Run rule-based classifier
            rule_category, rule_confidence = self.rule_classifier.classify(email)
            
            # Step 2: If high confidence, use rule-based result
            if rule_confidence > 0.8:
                elapsed = time.time() - start_time
                logger.debug(
                    f"High confidence rule-based classification: {rule_category} "
                    f"(confidence: {rule_confidence:.2f}, time: {elapsed:.3f}s)"
                )
                return (rule_category, rule_confidence)
            
            # Step 3: Run zero-shot classifier if available
            if self.zero_shot_classifier is None:
                # Fallback: Use rule-based result even if low confidence
                elapsed = time.time() - start_time
                logger.debug(
                    f"Zero-shot unavailable, using rule-based: {rule_category} "
                    f"(confidence: {rule_confidence:.2f}, time: {elapsed:.3f}s)"
                )
                return (rule_category, rule_confidence)
            
            try:
                zero_shot_category, zero_shot_confidence = self.zero_shot_classifier.classify(email)
                classifier_used = "hybrid"
            except Exception as e:
                logger.warning(f"Zero-shot classification failed: {e}, using rule-based")
                elapsed = time.time() - start_time
                return (rule_category, rule_confidence)
            
            # Step 4: Compare results, use higher confidence
            if zero_shot_confidence > rule_confidence:
                final_category = zero_shot_category
                final_confidence = zero_shot_confidence
            else:
                final_category = rule_category
                final_confidence = rule_confidence
            
            # Step 5: If both low confidence, prefer zero-shot (more flexible)
            if rule_confidence < 0.5 and zero_shot_confidence < 0.5:
                final_category = zero_shot_category
                final_confidence = zero_shot_confidence
            
            elapsed = time.time() - start_time
            logger.debug(
                f"Hybrid classification: {final_category} "
                f"(rule: {rule_category}@{rule_confidence:.2f}, "
                f"zero-shot: {zero_shot_category}@{zero_shot_confidence:.2f}, "
                f"final: {final_confidence:.2f}, time: {elapsed:.3f}s)"
            )
            
            return (final_category, final_confidence)
        
        except Exception as e:
            logger.error(f"Error in hybrid classification: {e}")
            # Fallback to general category
            return ("general", 0.3)
    
    def classify_batch(
        self,
        emails: List[Dict],
        batch_size: int = 100
    ) -> List[Tuple[str, float]]:
        """
        Classify multiple emails in batch.
        
        Args:
            emails: List of email dictionaries
            batch_size: Batch size for zero-shot classification
            
        Returns:
            List of tuples (category, confidence_score) for each email
        """
        results = []
        
        # Process emails
        for i, email in enumerate(emails):
            try:
                result = self.classify(email)
                results.append(result)
            except Exception as e:
                logger.warning(f"Error classifying email {i}: {e}")
                results.append(("general", 0.3))
        
        return results
