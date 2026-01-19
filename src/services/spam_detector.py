"""
Spam and Promotional Email Detection Service

Provides pattern-based and AI-powered spam detection for emails.
"""

import logging
import re
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class SpamDetector:
    """Pattern-based spam detection service."""
    
    # Promotional keywords that indicate spam/promotional content
    PROMOTIONAL_KEYWORDS = [
        "limited time", "act now", "special offer", "don't miss out",
        "exclusive deal", "save now", "limited supply", "urgent sale",
        "click here", "buy now", "order now", "shop now",
        "discount", "promo code", "coupon", "voucher",
        "free shipping", "sale ends soon", "last chance",
        "clearance", "flash sale", "huge discount",
    ]
    
    # Generic sender patterns
    GENERIC_SENDER_PATTERNS = [
        r'noreply@', r'no-reply@', r'marketing@', r'newsletter@',
        r'notifications@', r'alerts@', r'news@', r'updates@',
        r'info@', r'support@', r'service@', r'automated@',
    ]
    
    # Spam subject patterns
    SPAM_SUBJECT_PATTERNS = [
        r'!!!', r'\b(URGENT|FREE|WIN|CLICK|DEAL|SALE)\b',
        r'[💰🎁🎉🔥]',  # Common promotional emojis
    ]
    
    def __init__(self, ollama_service: Optional[Any] = None):
        """
        Initialize spam detector.
        
        Args:
            ollama_service: Optional OllamaService for AI-powered detection
        """
        self.ollama_service = ollama_service
    
    def detect_spam_patterns(self, email: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect spam using pattern matching.
        
        Args:
            email: Email dictionary with fields like subject, from_email, body_text, body_html, labels
            
        Returns:
            Dictionary with spam_score, is_spam, indicators
        """
        score = 0
        indicators = []
        
        subject = email.get('subject', '').lower()
        from_email = email.get('from_email', '').lower()
        body_text = email.get('body_text', '').lower()
        body_html = email.get('body_html', '')
        labels = email.get('labels', [])
        
        # Check subject for promotional keywords
        subject_matches = sum(1 for keyword in self.PROMOTIONAL_KEYWORDS if keyword in subject)
        if subject_matches > 0:
            score += min(subject_matches * 10, 30)
            indicators.append(f"Promotional keywords in subject ({subject_matches})")
        
        # Check subject for spam patterns
        for pattern in self.SPAM_SUBJECT_PATTERNS:
            if re.search(pattern, email.get('subject', ''), re.IGNORECASE):
                score += 15
                indicators.append(f"Spam pattern in subject: {pattern}")
                break
        
        # Check sender for generic patterns
        for pattern in self.GENERIC_SENDER_PATTERNS:
            if re.search(pattern, from_email):
                score += 20
                indicators.append(f"Generic sender: {from_email}")
                break
        
        # Check for unsubscribe links
        body_combined = (body_text or '') + (body_html.lower() if body_html else '')
        if 'unsubscribe' in body_combined:
            score += 25
            indicators.append("Unsubscribe link present")
        
        if 'manage preferences' in body_combined or 'update subscription' in body_combined:
            score += 20
            indicators.append("Subscription management link present")
        
        # Check HTML/image ratio (heavy HTML = marketing)
        if body_html:
            html_len = len(body_html)
            text_len = len(body_text or '')
            if text_len > 0 and html_len > text_len * 3:
                score += 15
                indicators.append("HTML-heavy content (marketing template)")
            elif html_len > 10000:  # Very large HTML
                score += 10
                indicators.append("Large HTML content")
        
        # Check for multiple links (promotional emails often have many)
        links = email.get('extracted_links', [])
        if len(links) > 5:
            score += min(len(links) * 2, 20)
            indicators.append(f"Multiple links ({len(links)})")
        
        # Check Gmail promotional label
        if isinstance(labels, list):
            if 'CATEGORY_PROMOTIONS' in labels:
                score += 40
                indicators.append("Gmail promotional label")
            if 'SPAM' in labels:
                score += 50  # Gmail already marked as spam
                indicators.append("Gmail spam label")
        elif isinstance(labels, str):
            if 'CATEGORY_PROMOTIONS' in labels or 'SPAM' in labels:
                score += 45
                indicators.append("Gmail spam/promotional label")
        
        # Check for typical promotional content
        promotional_phrases = [
            "unsubscribe", "manage preferences", "view in browser",
            "special offer", "limited time", "act now",
        ]
        phrase_count = sum(1 for phrase in promotional_phrases if phrase in body_combined)
        if phrase_count >= 2:
            score += min(phrase_count * 5, 20)
            indicators.append(f"Multiple promotional phrases ({phrase_count})")
        
        # Check sender domain reputation (simple heuristic)
        if from_email:
            domain = from_email.split('@')[-1] if '@' in from_email else ''
            suspicious_domains = ['mailchimp.com', 'constantcontact.com', 'sendgrid.com']
            if any(sus_domain in domain for sus_domain in suspicious_domains):
                score += 10
                indicators.append(f"Suspicious sender domain: {domain}")
        
        # Normalize score to 0-100
        final_score = min(score, 100)
        
        return {
            'spam_score': final_score,
            'is_spam': final_score >= 60,
            'is_promotional': 40 <= final_score < 60,
            'indicators': indicators,
            'method': 'pattern_based'
        }
    
    def detect_spam_ai(self, email: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Detect spam using AI (Ollama).
        
        Args:
            email: Email dictionary
            
        Returns:
            Dictionary with spam analysis or None if AI service unavailable
        """
        if not self.ollama_service:
            return None
        
        try:
            from src.rag.email_intelligence_prompts import EmailIntelligencePrompts
            
            # Build spam detection prompt
            prompt = EmailIntelligencePrompts.SPAM_DETECTION_PROMPT
            
            # Add email content
            email_content = f"""
Subject: {email.get('subject', 'No Subject')}
From: {email.get('from_email', 'Unknown')}
Body: {email.get('body_text', '')[:1000]}
"""
            prompt += "\n\n" + email_content
            
            # Get AI response
            response = self.ollama_service.generate(
                prompt=prompt,
                temperature=0.3,
                max_tokens=500
            )
            
            # Parse response (simple extraction)
            # In production, you'd want more sophisticated parsing
            spam_probability = self._extract_spam_probability(response)
            
            return {
                'spam_probability': spam_probability,
                'is_spam': spam_probability >= 70,
                'ai_reasoning': response[:200],  # First 200 chars
                'method': 'ai_based'
            }
            
        except Exception as e:
            logger.error(f"AI spam detection failed: {e}")
            return None
    
    def _extract_spam_probability(self, text: str) -> int:
        """Extract spam probability from AI response text."""
        # Try to find percentage or score in response
        # Look for patterns like "70%", "probability: 70", "score: 70"
        patterns = [
            r'(\d+)%',  # Percentage
            r'probability[:\s]+(\d+)',
            r'score[:\s]+(\d+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return int(match.group(1))
                except ValueError:
                    continue
        
        # Default if not found
        return 50
    
    def detect_spam_combined(self, email: Dict[str, Any]) -> Dict[str, Any]:
        """
        Combine pattern-based and AI-based spam detection.
        
        Args:
            email: Email dictionary
            
        Returns:
            Combined spam detection result
        """
        # Pattern-based (fast, reliable)
        pattern_result = self.detect_spam_patterns(email)
        
        # AI-based (slower, more nuanced)
        ai_result = self.detect_spam_ai(email)
        
        if ai_result:
            # Weighted average: pattern 40%, AI 60%
            pattern_score = pattern_result['spam_score']
            ai_score = ai_result['spam_probability']
            final_score = int(pattern_score * 0.4 + ai_score * 0.6)
            
            # Combine indicators
            all_indicators = pattern_result['indicators'].copy()
            if ai_result.get('ai_reasoning'):
                all_indicators.append(f"AI: {ai_result['ai_reasoning'][:50]}")
            
            return {
                'spam_score': final_score,
                'is_spam': final_score >= 65,
                'is_promotional': 40 <= final_score < 65,
                'indicators': all_indicators,
                'method': 'combined',
                'pattern_score': pattern_score,
                'ai_score': ai_score
            }
        else:
            # Fallback to pattern-based only
            return pattern_result
    
    def analyze_email(self, email: Dict[str, Any], use_ai: bool = False) -> Dict[str, Any]:
        """
        Main method to analyze email for spam.
        
        Args:
            email: Email dictionary
            use_ai: Whether to use AI detection (default: False for speed)
            
        Returns:
            Spam analysis result
        """
        if use_ai and self.ollama_service:
            return self.detect_spam_combined(email)
        else:
            return self.detect_spam_patterns(email)
