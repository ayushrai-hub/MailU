"""
Advanced Email Intelligence Prompt Templates

This module provides comprehensive prompt templates for understanding
email context including forwarded emails, replies, CC/BCC, links, attachments,
and spam detection.

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import re

logger = logging.getLogger(__name__)


class EmailIntelligencePrompts:
    """Advanced prompts for email intelligence and context understanding."""
    
    EMAIL_CONTEXT_ANALYSIS_PROMPT = """You are an advanced email intelligence system. Your role is to deeply understand the context, relationships, and core information in emails.

CRITICAL CAPABILITIES:
1. **Email Relationships**: Identify forwarded emails, replies, original messages
2. **Participant Analysis**: Understand sender, recipients, CC, BCC relationships
3. **Content Understanding**: Extract core objectives, key data, and actionable information
4. **Link & File Analysis**: Identify and categorize links, attachments, images
5. **Spam Detection**: Identify promotional/spam emails using patterns and AI analysis
6. **Context Preservation**: Maintain thread context across conversations

EMAIL STRUCTURE ANALYSIS:
- **Subject Line**: Extract topic, urgency indicators, action required keywords
- **Sender/Recipient**: Identify primary sender, all recipients (To/CC/BCC), relationships
- **Forwarded Emails**: Detect "Fwd:", "Forwarded message", and extract original content
- **Replies**: Detect "Re:", "In-Reply-To" headers, identify original message
- **Thread Context**: Understand conversation flow, message order, participants
- **Links**: Extract all URLs, categorize (documentation, sign-up, unsubscribe, etc.)
- **Attachments**: List all files, images, document types
- **Content Type**: Identify transactional, promotional, personal, professional emails

SPAM/PROMOTIONAL DETECTION PATTERNS:
- Excessive promotional language ("limited time", "act now", "special offer")
- Unsubscribe links in body
- Marketing templates with images/HTML heavy
- Sender domains (newsletters, marketing platforms)
- Subject line patterns ("🎉", "!!!", "URGENT SALE")
- Multiple links to product pages
- Subscription/renewal reminders
- Generic sender names vs personal names

Analyze the following email and provide comprehensive intelligence:"""

    EMAIL_CATEGORIZATION_PROMPT = """Categorize this email with high accuracy using the following categories:

Available Categories:
- academic: Assignments, homework, courses, university communications
- promotional: Marketing emails, sales, special offers
- authentication: Security codes, password resets, 2FA
- newsletter: Regular updates, subscriptions, news digests
- meeting: Calendar invites, appointments, video calls
- certification: Certificates, credentials, diplomas
- transactional: Receipts, confirmations, order updates
- payments: Payment confirmations, invoices, billing, subscriptions
- social: Personal messages, social network notifications
- spam: Unsolicited promotional content, phishing attempts

Analysis Instructions:
1. Read the ENTIRE email (subject, body, headers, forwarded content)
2. Check for forwarded/replied content and analyze that too
3. Identify sender domain patterns (transactional vs promotional)
4. Look for unsubscribe links (indicates promotional)
5. Check subject line for promotional keywords
6. Analyze attachment types (receipts = payments/transactional)
7. Check for reply/forward indicators
8. Assign the MOST ACCURATE category with confidence score (0-100)

Email to categorize:"""

    EMAIL_SUMMARY_PROMPT = """Create a comprehensive summary of this email that captures:

CORE OBJECTIVES:
- Primary purpose of the email
- Key action items or requests
- Important deadlines or dates
- Main message or announcement

KEY DATA & INFORMATION:
- Important names, dates, amounts, reference numbers
- Links to documents, sign-ups, or resources
- Contact information if provided
- Meeting details (time, location, link)

CONTEXT & RELATIONSHIPS:
- Is this a reply? What is it responding to?
- Is this forwarded? What is the original context?
- Who are the primary participants?
- What is the thread context?

EMAIL TYPE INDICATORS:
- Transactional (receipt, confirmation, invoice)
- Promotional (marketing, sales pitch)
- Professional (business communication, meeting request)
- Personal (casual conversation, social)
- Automated (system notifications, alerts)

Email to summarize:"""

    SPAM_DETECTION_PROMPT = """Analyze this email to determine if it is SPAM or PROMOTIONAL content.

Detection Criteria (check all that apply):
□ Promotional language ("limited time", "act now", "special offer", "don't miss out")
□ Unsubscribe link present in body
□ Heavy HTML/images (marketing template)
□ Sender domain matches known marketing platforms
□ Subject has promotional indicators (emojis, ALL CAPS, urgency words)
□ Multiple product/service links
□ Generic sender name ("noreply@", "marketing@", "newsletter@")
□ Subscription/renewal reminders
□ "Manage preferences" or "Update subscription" links
□ Bulk email characteristics

NOT Spam Indicators:
✓ Personal sender with name
✓ Transactional (receipt, confirmation, invoice)
✓ Direct response to user's inquiry
✓ Professional communication
✓ Specific to user's account or recent activity

Analysis:
1. Check each spam indicator
2. Calculate spam probability (0-100%)
3. Provide reasoning for classification
4. If spam, suggest filtering action

Email to analyze:"""

    EMAIL_RELATIONSHIP_PROMPT = """Analyze the email relationships and thread context.

FORWARDED EMAIL DETECTION:
- Look for "Fwd:", "Forwarded message", "Original Message", "Begin forwarded message"
- Identify original sender vs forwarding sender
- Extract original subject line
- Extract original date/time
- Identify original recipients

REPLY DETECTION:
- Check for "Re:", "RE:" in subject
- Look for "In-Reply-To" header
- Check for "References" header
- Identify original message subject
- Find reply chain depth

THREAD CONTEXT:
- Thread ID (if available)
- Number of messages in thread
- Participants in thread
- First message vs current message
- Conversation flow

CC/BCC ANALYSIS:
- Who is in To: (primary recipients)
- Who is in CC: (secondary recipients, informational)
- Who is in BCC: (hidden recipients - may not be visible)

Email to analyze:"""

    LINK_AND_ATTACHMENT_ANALYSIS_PROMPT = """Extract and categorize all links and attachments from this email.

LINKS ANALYSIS:
For each link found:
1. URL (full or truncated if very long)
2. Link text/context
3. Link type: 
   - Documentation/Resource
   - Sign-up/Registration
   - Unsubscribe/Manage Preferences
   - Payment/Transaction
   - Download
   - Social Media
   - Calendar/Meeting
   - Unknown/Suspicious
4. Safety assessment (trusted domain, suspicious patterns)

ATTACHMENTS ANALYSIS:
For each attachment found:
1. Filename
2. File type (PDF, image, document, etc.)
3. Size (if available)
4. Purpose (invoice, receipt, document, image, etc.)
5. Is it inline image or attachment?

INLINE IMAGES:
- Count of embedded images
- Image purposes (logo, product, chart, etc.)

Email to analyze:"""

    @staticmethod
    def extract_links_from_email(body_html: str, body_text: str) -> List[Dict[str, str]]:
        """
        Extract all links from email HTML and text.
        
        Args:
            body_html: HTML content of email
            body_text: Plain text content of email
            
        Returns:
            List of link dictionaries with url, text, type
        """
        links = []
        
        if body_html:
            # Extract links from HTML using regex
            html_link_pattern = r'<a[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>'
            html_matches = re.finditer(html_link_pattern, body_html, re.IGNORECASE | re.DOTALL)
            
            for match in html_matches:
                url = match.group(1)
                link_text = re.sub(r'<[^>]+>', '', match.group(2)).strip()
                
                # Categorize link
                link_type = EmailIntelligencePrompts._categorize_link(url, link_text)
                
                links.append({
                    "url": url,
                    "text": link_text or url,
                    "type": link_type
                })
        
        # Also extract URLs from plain text
        if body_text:
            url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
            text_urls = re.findall(url_pattern, body_text)
            
            for url in text_urls:
                # Check if not already in links
                if not any(link["url"] == url for link in links):
                    link_type = EmailIntelligencePrompts._categorize_link(url, "")
                    links.append({
                        "url": url,
                        "text": url,
                        "type": link_type
                    })
        
        return links
    
    @staticmethod
    def _categorize_link(url: str, link_text: str) -> str:
        """Categorize a link based on URL and text."""
        url_lower = url.lower()
        text_lower = link_text.lower()
        
        if any(word in url_lower or word in text_lower for word in ["unsubscribe", "manage preferences", "update subscription"]):
            return "unsubscribe"
        elif any(word in url_lower or word in text_lower for word in ["sign up", "register", "signup", "join"]):
            return "signup"
        elif any(word in url_lower or word in text_lower for word in ["download", "attachment", "file"]):
            return "download"
        elif any(word in url_lower or word in text_lower for word in ["payment", "pay", "checkout", "invoice"]):
            return "payment"
        elif any(word in url_lower for word in ["facebook.com", "twitter.com", "linkedin.com", "instagram.com"]):
            return "social_media"
        elif any(word in url_lower for word in ["calendar", "calendly", "meet", "zoom", "teams"]):
            return "calendar"
        elif any(word in url_lower for word in ["docs.google.com", "docs.", "documentation", "readme"]):
            return "documentation"
        else:
            return "general"
    
    @staticmethod
    def detect_forwarded_email(subject: str, body_text: str, body_html: str) -> Dict[str, Any]:
        """
        Detect if email is forwarded and extract original content.
        
        Args:
            subject: Email subject line
            body_text: Plain text body
            body_html: HTML body
            
        Returns:
            Dictionary with is_forwarded, original_sender, original_subject, original_date, original_content
        """
        is_forwarded = False
        forwarded_indicators = ["fwd:", "forwarded message", "begin forwarded message"]
        
        subject_lower = subject.lower() if subject else ""
        body_text_lower = body_text.lower() if body_text else ""
        
        # Check subject
        if any(indicator in subject_lower for indicator in forwarded_indicators):
            is_forwarded = True
        
        # Check body
        if not is_forwarded:
            for indicator in forwarded_indicators:
                if indicator in body_text_lower:
                    is_forwarded = True
                    break
        
        result = {
            "is_forwarded": is_forwarded,
            "original_sender": None,
            "original_subject": None,
            "original_date": None,
            "original_content": None
        }
        
        if is_forwarded and body_text:
            # Try to extract original message markers
            # Common patterns: "From:", "Subject:", "Date:", "Begin forwarded message"
            lines = body_text.split('\n')
            original_lines = []
            capturing = False
            
            for i, line in enumerate(lines):
                line_lower = line.lower().strip()
                
                # Start capturing after forwarded indicators
                if any(indicator in line_lower for indicator in forwarded_indicators):
                    capturing = True
                    continue
                
                if capturing:
                    # Extract "From:" header
                    if line_lower.startswith("from:") and not result["original_sender"]:
                        result["original_sender"] = line.split(":", 1)[1].strip()
                        continue
                    
                    # Extract "Subject:" header
                    if line_lower.startswith("subject:") and not result["original_subject"]:
                        result["original_subject"] = line.split(":", 1)[1].strip()
                        continue
                    
                    # Extract "Date:" header
                    if line_lower.startswith("date:") and not result["original_date"]:
                        result["original_date"] = line.split(":", 1)[1].strip()
                        continue
                    
                    # Stop if we hit the end of forwarded message
                    if "end forwarded message" in line_lower or "---" in line:
                        break
                    
                    original_lines.append(line)
            
            if original_lines:
                result["original_content"] = '\n'.join(original_lines).strip()
        
        return result
    
    @staticmethod
    def detect_reply_email(subject: str, headers: Dict[str, str], thread_info: Dict[str, str]) -> Dict[str, Any]:
        """
        Detect if email is a reply and extract reply context.
        
        Args:
            subject: Email subject line
            headers: Email headers dictionary
            thread_info: Thread information dictionary
            
        Returns:
            Dictionary with is_reply, original_subject, reply_depth, in_reply_to
        """
        is_reply = False
        original_subject = subject
        
        # Check subject for "Re:" prefix
        if subject and (subject.lower().startswith("re:") or subject.lower().startswith("re :")):
            is_reply = True
            # Remove "Re:" prefix to get original subject
            original_subject = re.sub(r'^re:\s*', '', subject, flags=re.IGNORECASE).strip()
        
        # Check headers
        in_reply_to = headers.get("in-reply-to") or thread_info.get("in_reply_to")
        references = headers.get("references") or thread_info.get("references")
        
        # Calculate reply depth (count "Re:" in subject)
        reply_depth = 0
        if subject:
            reply_depth = len(re.findall(r'\bre:\s*', subject, re.IGNORECASE))
        
        return {
            "is_reply": is_reply or bool(in_reply_to),
            "original_subject": original_subject if is_reply else None,
            "reply_depth": reply_depth,
            "in_reply_to": in_reply_to,
            "references": references
        }
    
    @classmethod
    def build_comprehensive_email_analysis_prompt(
        cls,
        email: Dict[str, Any],
        include_context: bool = True
    ) -> str:
        """
        Build a comprehensive prompt for analyzing email context.
        
        Args:
            email: Email dictionary with all fields
            include_context: Whether to include thread/relationship context
            
        Returns:
            Formatted prompt string
        """
        subject = email.get('subject', 'No Subject')
        from_email = email.get('from_email', 'Unknown')
        from_name = email.get('from_name', '')
        to_emails = email.get('to_emails', [])
        cc_emails = email.get('cc_emails', [])
        bcc_emails = email.get('bcc_emails', [])
        body_text = email.get('body_text', '')
        body_html = email.get('body_html', '')
        date = email.get('date', '')
        labels = email.get('labels', [])
        attachments = email.get('attachments', [])
        thread_info = email.get('thread_info', {})
        headers = email.get('headers', {})
        
        # Extract links
        links = cls.extract_links_from_email(body_html or "", body_text or "")
        
        # Detect forwarded/reply
        forwarded_info = cls.detect_forwarded_email(subject, body_text or "", body_html or "")
        reply_info = cls.detect_reply_email(subject, headers, thread_info)
        
        # Format date
        if date:
            if isinstance(date, datetime):
                date_str = date.strftime("%Y-%m-%d %H:%M:%S")
            else:
                date_str = str(date)
        else:
            date_str = "Unknown"
        
        # Build prompt
        prompt = f"""{cls.EMAIL_CONTEXT_ANALYSIS_PROMPT}

EMAIL METADATA:
Subject: {subject}
From: {from_name or ''} <{from_email}>
Date: {date_str}
Labels: {', '.join(labels) if labels else 'None'}

RECIPIENTS:
To: {', '.join([str(e) for e in to_emails]) if to_emails else 'None'}
CC: {', '.join([str(e) for e in cc_emails]) if cc_emails else 'None'}
BCC: {', '.join([str(e) for e in bcc_emails]) if bcc_emails else 'None'}

EMAIL RELATIONSHIPS:
Is Forwarded: {forwarded_info['is_forwarded']}
Is Reply: {reply_info['is_reply']}
Reply Depth: {reply_info['reply_depth']}
Thread ID: {thread_info.get('thread_id', 'N/A')}
"""
        
        if forwarded_info['is_forwarded']:
            prompt += f"""
FORWARDED CONTENT:
Original From: {forwarded_info['original_sender'] or 'Unknown'}
Original Subject: {forwarded_info['original_subject'] or 'Unknown'}
Original Date: {forwarded_info['original_date'] or 'Unknown'}
"""
        
        prompt += f"""
CONTENT:
{body_text[:2000] if body_text else '(No text content)'}

LINKS FOUND: {len(links)}
"""
        
        for i, link in enumerate(links[:10], 1):  # Limit to first 10 links
            prompt += f"{i}. [{link['text']}] {link['url']} (Type: {link['type']})\n"
        
        prompt += f"""
ATTACHMENTS: {len(attachments)}
"""
        
        for i, att in enumerate(attachments, 1):
            prompt += f"{i}. {att.get('filename', 'Unknown')} ({att.get('mime_type', 'Unknown')}) - {att.get('size', 0)} bytes\n"
        
        prompt += "\n\nANALYSIS REQUIRED:\n"
        prompt += "1. Core objective and key information\n"
        prompt += "2. Email category classification\n"
        prompt += "3. Spam/promotional probability\n"
        prompt += "4. Important dates, amounts, reference numbers\n"
        prompt += "5. Action items or requests\n"
        prompt += "6. Link and attachment purposes\n"
        
        return prompt
