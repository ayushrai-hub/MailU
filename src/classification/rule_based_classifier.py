"""
Rule-Based Email Classifier

This module implements a keyword, domain, and pattern-based classifier
for categorizing emails into predefined categories.
"""

import re
import logging
from typing import Dict, List, Tuple, Optional

logger = logging.getLogger(__name__)


class RuleBasedClassifier:
    """
    Rule-based email classifier using keywords, domains, and regex patterns.
    
    Classifies emails into categories based on:
    - Keyword matching in subject and body
    - Sender domain patterns
    - Regex pattern matching
    """
    
    def __init__(self):
        """Initialize the rule-based classifier with keyword dictionaries and patterns."""
        # Category keyword dictionaries
        self.category_keywords = {
            "authentication": [
                "verification code", "otp", "two-factor", "login code",
                "security code", "verify your", "confirm your", "authentication",
                "verify account", "confirm account", "login verification"
            ],
            "academic": [
                "assignment", "homework", "due date", "course", "professor",
                "lecture", "exam", "syllabus", "grades", "semester", "university",
                "college", "student", "academic", "scholarship"
            ],
            "promotional": [
                "sale", "discount", "offer", "limited time", "buy now",
                "unsubscribe", "special offer", "deal", "promotion", "save",
                "percent off", "coupon", "flash sale"
            ],
            "newsletter": [
                "newsletter", "subscribe", "weekly digest", "monthly update",
                "news roundup", "weekly newsletter", "monthly newsletter"
            ],
            "meeting": [
                "meeting", "calendar", "schedule", "appointment", "zoom",
                "teams", "google meet", "conference call", "video call",
                "calendar invite", "meeting invite", "rsvp"
            ],
            "certification": [
                "certificate", "certification", "course completion", "diploma",
                "certificate of completion", "certified", "awarded"
            ],
            "transactional": [
                "receipt", "order", "invoice", "payment", "confirmation",
                "transaction", "purchase", "order confirmation", "payment receipt",
                "invoice number", "order number"
            ],
            "spam": [
                "click here", "act now", "limited offer", "winner", "prize",
                "congratulations you won", "urgent", "free money", "guaranteed"
            ]
        }
        
        # Domain patterns
        self.domain_patterns = {
            "academic": [".edu"],
            "government": [".gov"],
            "transactional": ["noreply@", "no-reply@", "donotreply@", "donot-reply@"]
        }
        
        # Regex patterns
        self.regex_patterns = {
            "authentication": [
                r"\b\d{4,8}\b",  # OTP codes (4-8 digits)
                r"verification\s+code[:\s]+\d+",
                r"code[:\s]+\d{4,8}"
            ],
            "transactional": [
                r"ORDER\s*#?\s*\d+",
                r"Order\s*ID[:\s]+\d+",
                r"Invoice\s*#?\s*\d+",
                r"Receipt\s*#?\s*\d+"
            ],
            "academic": [
                r"due\s+(?:on|by|before)\s+\d{1,2}[/-]\d{1,2}",
                r"assignment\s+due",
                r"deadline[:\s]+\d{1,2}[/-]\d{1,2}"
            ]
        }
    
    def _check_keywords(self, text: str, keywords: List[str]) -> float:
        """
        Check keyword matches in text.
        
        Args:
            text: Text to search in (subject + body)
            keywords: List of keywords to search for
            
        Returns:
            Confidence score (0.0-1.0) based on number of matches
        """
        if not text:
            return 0.0
        
        text_lower = text.lower()
        matches = 0
        
        for keyword in keywords:
            if keyword.lower() in text_lower:
                matches += 1
        
        # Improved confidence scoring
        # Base confidence on matches, not ratio
        if matches == 0:
            confidence = 0.0
        elif matches == 1:
            confidence = 0.5  # Single match = medium confidence
        elif matches == 2:
            confidence = 0.75  # Two matches = high confidence
        elif matches >= 3:
            confidence = 0.9  # Three+ matches = very high confidence
        else:
            confidence = 0.0
        
        return confidence
    
    def _check_domain(self, email: str, domains: List[str]) -> bool:
        """
        Check if email address matches domain patterns.
        
        Args:
            email: Email address to check
            domains: List of domain patterns to match
            
        Returns:
            True if any pattern matches, False otherwise
        """
        if not email:
            return False
        
        email_lower = email.lower()
        
        for domain_pattern in domains:
            if domain_pattern.lower() in email_lower:
                return True
        
        return False
    
    def _check_regex(self, text: str, patterns: List[str]) -> bool:
        """
        Check if text matches any regex pattern.
        
        Args:
            text: Text to search in
            patterns: List of regex patterns
            
        Returns:
            True if any pattern matches, False otherwise
        """
        if not text:
            return False
        
        for pattern in patterns:
            try:
                if re.search(pattern, text, re.IGNORECASE):
                    return True
            except re.error as e:
                logger.warning(f"Invalid regex pattern '{pattern}': {e}")
                continue
        
        return False
    
    def classify(self, email: Dict) -> Tuple[str, float]:
        """
        Classify email using rule-based methods.
        
        Args:
            email: Email dictionary with keys:
                - subject: Email subject (str)
                - body_text: Email body text (str)
                - from_email: Sender email address (str)
                
        Returns:
            Tuple of (category, confidence_score)
            category: One of the predefined categories or "general"
            confidence_score: Float between 0.0 and 1.0
        """
        # Extract email fields
        subject = email.get("subject", "") or ""
        body_text = email.get("body_text", "") or ""
        from_email = email.get("from_email", "") or ""
        
        # Combine subject and body for text analysis
        combined_text = f"{subject} {body_text}".strip()
        
        # Handle edge cases
        if not combined_text and not from_email:
            return ("general", 0.3)
        
        # Very short emails
        if len(combined_text) < 10:
            return ("general", 0.3)
        
        # Track best category and confidence
        best_category = "general"
        best_confidence = 0.3
        
        # Check each category
        for category, keywords in self.category_keywords.items():
            confidence = 0.0
            
            # Keyword matching (primary signal)
            keyword_confidence = self._check_keywords(combined_text, keywords)
            if keyword_confidence > 0:
                confidence = keyword_confidence  # Use keyword confidence as base
            
            # Domain matching (boost)
            domain_match = False
            if category == "academic":
                domain_match = self._check_domain(from_email, self.domain_patterns.get("academic", []))
            elif category == "transactional":
                domain_match = self._check_domain(from_email, self.domain_patterns.get("transactional", []))
            
            if domain_match:
                # Boost confidence by 0.2 if domain matches
                confidence = min(confidence + 0.2, 1.0)
            
            # Regex pattern matching (boost, but check for conflicts)
            regex_match = False
            if category in self.regex_patterns:
                regex_match = self._check_regex(combined_text, self.regex_patterns[category])
            
            if regex_match:
                # Boost confidence by 0.15 for regex match
                # But only if we already have keyword confidence or it's a strong pattern
                if confidence > 0 or category in ["authentication", "transactional"]:
                    confidence = min(confidence + 0.15, 1.0)
            
            # Update best category if this one is better
            if confidence > best_confidence:
                best_confidence = confidence
                best_category = category
        
        # Confidence scoring tiers
        # If confidence is too low, default to general
        if best_confidence < 0.4:
            best_category = "general"
            best_confidence = 0.3
        
        return (best_category, best_confidence)
