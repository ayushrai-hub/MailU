"""
Email Classification Module

This module provides email classification functionality using:
- Rule-based classification (keywords, domains, patterns)
- Zero-shot classification (BART-large-mnli)
- Hybrid classification (combines both methods)
"""

from src.classification.rule_based_classifier import RuleBasedClassifier

# Optional imports - may fail if torch/transformers not installed
try:
    from src.classification.zero_shot_classifier import ZeroShotClassifier
    from src.classification.hybrid_classifier import HybridClassifier
    __all__ = [
        "RuleBasedClassifier",
        "ZeroShotClassifier",
        "HybridClassifier"
    ]
except ImportError:
    # Zero-shot classifier not available (torch/transformers not installed)
    __all__ = [
        "RuleBasedClassifier"
    ]
