# Email Intelligence System - Comprehensive Implementation Guide

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

This document provides a detailed implementation guide for enhancing the MailU email intelligence system with advanced email understanding capabilities, Gmail label support, spam detection, and comprehensive context analysis.

## Table of Contents

1. [Email Category Enhancement](#email-category-enhancement)
2. [Gmail Label Support](#gmail-label-support)
3. [Email Context Understanding](#email-context-understanding)
4. [Spam/Promotional Detection](#spampromotional-detection)
5. [Link and Attachment Analysis](#link-and-attachment-analysis)
6. [Implementation Steps](#implementation-steps)
7. [API Enhancements](#api-enhancements)

---

## 1. Email Category Enhancement

### 1.1 Added "Payments" Category

**Status**: ✅ Completed

**Changes Made**:
- Added "payments" category to `src/db/migrations/create_tables.py`
- Keywords: payment, paid, invoice, billing, charge, transaction, purchase, receipt, refund, subscription, renewal, autopay
- Icon: 💰
- Color: #9C27B0

**Category Differentiation**:
- **transactional**: General receipts, confirmations, order updates
- **payments**: Payment confirmations, invoices, billing statements, subscription renewals

---

## 2. Gmail Label Support

### 2.1 Gmail Labels Overview

Gmail labels provide organization and filtering capabilities. Our system must support:

| Label | Description | Implementation |
|-------|-------------|----------------|
| **INBOX** | Primary inbox | Default label, filter for inbox view |
| **STARRED** | Important emails | Already supported (`starred` boolean) |
| **SENT** | Sent emails | Filter by sender = user's email |
| **DRAFTS** | Draft emails | Filter `DRAFT` label |
| **SPAM** | Spam emails | Filter `SPAM` label, use AI detection |
| **TRASH** | Deleted emails | Filter `TRASH` label |
| **IMPORTANT** | Important emails | Filter `IMPORTANT` label |
| **CATEGORY_PROMOTIONS** | Promotional emails | Already mapped to category |
| **CATEGORY_PURCHASES** | Purchase-related emails | Filter + AI categorization |
| **SNOOZED** | Snoozed emails | Filter `SNOOZED` label, extract snooze date |
| **SCHEDULED** | Scheduled emails | Filter `SCHEDULED` label |

### 2.2 Implementation Approach

#### 2.2.1 Database Model Enhancement

```python
# In src/models/email_models.py
# Email model already has:
labels = Column(JSON)  # Gmail labels
starred = Column(Boolean, default=False)
read = Column(Boolean, default=False)
```

**Additional fields to add**:
```python
is_sent = Column(Boolean, default=False)  # Email sent by user
is_draft = Column(Boolean, default=False)  # Draft email
is_spam = Column(Boolean, default=False)  # Spam email
is_trash = Column(Boolean, default=False)  # Trashed email
is_important = Column(Boolean, default=False)  # Important email
is_snoozed = Column(Boolean, default=False)  # Snoozed email
snooze_date = Column(DateTime)  # When email was snoozed until
is_scheduled = Column(Boolean, default=False)  # Scheduled email
```

#### 2.2.2 Label Detection Logic

```python
# In src/services/email_sync_service.py

def _extract_label_status(self, email_data: Dict, user_email: str) -> Dict[str, Any]:
    """Extract status from Gmail labels."""
    labels = email_data.get('labels', [])
    
    return {
        'is_sent': 'SENT' in labels or email_data.get('from_email') == user_email,
        'is_draft': 'DRAFT' in labels,
        'is_spam': 'SPAM' in labels,
        'is_trash': 'TRASH' in labels,
        'is_important': 'IMPORTANT' in labels,
        'is_snoozed': 'SNOOZED' in labels,
        'is_scheduled': 'SCHEDULED' in labels,
        'read': 'UNREAD' not in labels,
        'starred': 'STARRED' in labels,
    }
```

#### 2.2.3 Label-based Filtering

Create a service for label-based queries:

```python
# In src/services/label_service.py (NEW FILE)

class LabelService:
    """Service for Gmail label-based filtering and organization."""
    
    LABEL_QUERIES = {
        'inbox': lambda session: session.query(Email).filter(
            ~Email.is_trash,
            ~Email.is_spam,
            ~Email.is_draft
        ),
        'starred': lambda session: session.query(Email).filter(Email.starred == True),
        'sent': lambda session: session.query(Email).filter(Email.is_sent == True),
        'drafts': lambda session: session.query(Email).filter(Email.is_draft == True),
        'spam': lambda session: session.query(Email).filter(Email.is_spam == True),
        'trash': lambda session: session.query(Email).filter(Email.is_trash == True),
        'important': lambda session: session.query(Email).filter(Email.is_important == True),
        'purchases': lambda session: session.query(Email).filter(
            or_(
                Email.category.in_(['payments', 'transactional']),
                'CATEGORY_PURCHASES' in Email.labels
            )
        ),
        'snoozed': lambda session: session.query(Email).filter(Email.is_snoozed == True),
        'scheduled': lambda session: session.query(Email).filter(Email.is_scheduled == True),
    }
```

---

## 3. Email Context Understanding

### 3.1 Forwarded Email Detection

**Implementation Location**: `src/rag/email_intelligence_prompts.py`

**Method**: `detect_forwarded_email()`

**Detection Logic**:
- Check subject for "Fwd:", "Forwarded message"
- Check body for "Begin forwarded message", "Original Message"
- Extract original sender from "From:" header
- Extract original subject from "Subject:" header
- Extract original date from "Date:" header
- Extract original content between markers

**Storage**:
```python
# Add to Email model (or use JSON field)
forwarded_metadata = Column(JSON)  # Store original sender, subject, date, content
```

### 3.2 Reply Detection

**Implementation Location**: `src/rag/email_intelligence_prompts.py`

**Method**: `detect_reply_email()`

**Detection Logic**:
- Check subject for "Re:" prefix
- Check headers for "In-Reply-To"
- Check headers for "References"
- Calculate reply depth (count "Re:" in subject)
- Extract original subject (remove "Re:" prefix)

**Storage**:
```python
# Email model already has thread_id
# Add:
is_reply = Column(Boolean, default=False)
reply_depth = Column(Integer, default=0)
in_reply_to = Column(String(255))  # Message-ID of parent
original_subject = Column(Text)  # Subject without "Re:"
```

### 3.3 CC/BCC Analysis

**Current Status**: ✅ Already parsed and stored

**Enhancement**: Improve relationship understanding

```python
# Email model already has:
to_emails = Column(JSON)  # List of {name, email} dicts
cc_emails = Column(JSON)
bcc_emails = Column(JSON)

# Enhance parser to extract names and emails properly
# In src/parsers/email_parser.py
@staticmethod
def _parse_email_list(email_string: str) -> List[Dict[str, str]]:
    """Parse email list and extract names and emails."""
    # Returns: [{"name": "John Doe", "email": "john@example.com"}, ...]
```

### 3.4 Subject Line Analysis

**Enhancement**: Extract key information from subject

```python
def analyze_subject_line(subject: str) -> Dict[str, Any]:
    """Extract information from subject line."""
    return {
        'has_urgency': bool(re.search(r'\b(urgent|asap|immediate|priority)\b', subject, re.I)),
        'has_action_required': bool(re.search(r'\b(action required|response needed|please reply)\b', subject, re.I)),
        'is_forwarded': bool(re.search(r'\b(fwd|forwarded)\b', subject, re.I)),
        'is_reply': bool(re.search(r'\bre:\b', subject, re.I)),
        'key_topic': extract_topic(subject),  # Use LLM or keyword matching
    }
```

---

## 4. Spam/Promotional Detection

### 4.1 AI-Based Spam Detection

**Implementation Location**: `src/rag/email_intelligence_prompts.py`

**Prompt**: `SPAM_DETECTION_PROMPT`

**Detection Criteria**:
1. **Promotional Language**: "limited time", "act now", "special offer"
2. **Unsubscribe Links**: Presence in body
3. **HTML Heavy**: Marketing templates with images
4. **Sender Domain**: Known marketing platforms
5. **Subject Patterns**: Emojis, ALL CAPS, urgency words
6. **Multiple Links**: Product/service links
7. **Generic Sender**: "noreply@", "marketing@", "newsletter@"
8. **Subscription Reminders**: Renewal, manage preferences

**Implementation**:
```python
# In src/services/email_categorizer.py (NEW FILE)

class EmailCategorizer:
    """AI-powered email categorization and spam detection."""
    
    def __init__(self, ollama_service):
        self.ollama_service = ollama_service
        self.intelligence_prompts = EmailIntelligencePrompts()
    
    def detect_spam(self, email: Dict[str, Any]) -> Dict[str, Any]:
        """Detect spam/promotional content using AI."""
        # Build spam detection prompt
        prompt = self.intelligence_prompts.SPAM_DETECTION_PROMPT + "\n\n" + \
                 self.intelligence_prompts.build_comprehensive_email_analysis_prompt(email)
        
        # Get AI response
        response = self.ollama_service.generate(prompt=prompt, temperature=0.3)
        
        # Parse response to extract:
        # - Spam probability (0-100%)
        # - Spam indicators found
        # - Reasoning
        
        return {
            'is_spam': spam_probability > 70,
            'spam_probability': spam_probability,
            'spam_indicators': indicators,
            'reasoning': reasoning
        }
```

### 4.2 Pattern-Based Detection

```python
# In src/services/spam_detector.py (NEW FILE)

class SpamDetector:
    """Pattern-based spam detection."""
    
    PROMOTIONAL_KEYWORDS = [
        "limited time", "act now", "special offer", "don't miss out",
        "exclusive deal", "save now", "limited supply", "urgent sale"
    ]
    
    GENERIC_SENDER_PATTERNS = [
        r'noreply@', r'no-reply@', r'marketing@', r'newsletter@',
        r'notifications@', r'alerts@'
    ]
    
    def detect_spam_patterns(self, email: Dict[str, Any]) -> Dict[str, Any]:
        """Detect spam using pattern matching."""
        score = 0
        indicators = []
        
        # Check subject
        subject = email.get('subject', '').lower()
        if any(keyword in subject for keyword in self.PROMOTIONAL_KEYWORDS):
            score += 30
            indicators.append("Promotional keywords in subject")
        
        # Check sender
        from_email = email.get('from_email', '').lower()
        if any(re.search(pattern, from_email) for pattern in self.GENERIC_SENDER_PATTERNS):
            score += 20
            indicators.append("Generic sender email")
        
        # Check for unsubscribe links
        body_html = email.get('body_html', '')
        body_text = email.get('body_text', '')
        if 'unsubscribe' in (body_html + body_text).lower():
            score += 25
            indicators.append("Unsubscribe link present")
        
        # Check HTML/image ratio (heavy HTML = marketing)
        if body_html and len(body_html) > len(body_text or '') * 3:
            score += 15
            indicators.append("HTML-heavy content")
        
        # Check for promotional Gmail label
        labels = email.get('labels', [])
        if 'CATEGORY_PROMOTIONS' in labels:
            score += 40
            indicators.append("Gmail promotional label")
        
        return {
            'spam_score': min(score, 100),
            'is_spam': score >= 60,
            'indicators': indicators
        }
```

### 4.3 Combined Approach

```python
def detect_spam_combined(email: Dict[str, Any]) -> Dict[str, Any]:
    """Combine AI and pattern-based detection."""
    # Pattern-based (fast, reliable)
    pattern_result = SpamDetector().detect_spam_patterns(email)
    
    # AI-based (slower, more nuanced)
    ai_result = EmailCategorizer(ollama_service).detect_spam(email)
    
    # Combine scores (weighted average)
    final_score = (pattern_result['spam_score'] * 0.4 + 
                   ai_result['spam_probability'] * 0.6)
    
    return {
        'is_spam': final_score >= 65,
        'spam_score': final_score,
        'pattern_indicators': pattern_result['indicators'],
        'ai_reasoning': ai_result['reasoning']
    }
```

---

## 5. Link and Attachment Analysis

### 5.1 Link Extraction

**Implementation Location**: `src/rag/email_intelligence_prompts.py`

**Method**: `extract_links_from_email()`

**Categorization**:
- **Unsubscribe**: Manage preferences, update subscription
- **Signup**: Registration, join, sign up
- **Download**: File downloads, attachments
- **Payment**: Payment, checkout, invoice links
- **Social Media**: Facebook, Twitter, LinkedIn links
- **Calendar**: Calendar invites, meeting links
- **Documentation**: Docs, readme, documentation
- **General**: Other links

**Storage**:
```python
# Add to Email model
extracted_links = Column(JSON)  # List of {url, text, type}
```

### 5.2 Attachment Analysis

**Current Status**: ✅ Already parsed

**Enhancement**: Improve categorization and purpose detection

```python
def categorize_attachment(attachment: Dict[str, Any], email: Dict[str, Any]) -> str:
    """Categorize attachment purpose."""
    filename = attachment.get('filename', '').lower()
    mime_type = attachment.get('mime_type', '')
    
    # Invoice/receipt detection
    if any(word in filename for word in ['invoice', 'receipt', 'bill', 'statement']):
        return 'invoice_receipt'
    
    # Document detection
    if mime_type.startswith('application/pdf') or filename.endswith('.pdf'):
        return 'document'
    
    # Image detection
    if mime_type.startswith('image/'):
        return 'image'
    
    # Spreadsheet detection
    if 'spreadsheet' in mime_type or filename.endswith(('.xlsx', '.xls', '.csv')):
        return 'spreadsheet'
    
    return 'other'
```

---

## 6. Implementation Steps

### Phase 1: Database Schema Updates

1. **Add new fields to Email model**:
   ```bash
   # Create migration script
   python scripts/create_migration.py
   ```

2. **Update email_sync_service.py**:
   - Enhance `_extract_label_status()` method
   - Update `store_email()` to save new fields

3. **Run migration**:
   ```bash
   python src/db/migrations/create_tables.py
   ```

### Phase 2: Enhanced Email Parser

1. **Update EmailParser**:
   - Improve CC/BCC parsing
   - Add forwarded/reply detection
   - Add link extraction
   - Add attachment categorization

2. **Test parsing**:
   ```python
   # Test with sample emails
   python scripts/test_email_parser.py
   ```

### Phase 3: AI Integration

1. **Create EmailCategorizer service**:
   ```bash
   touch src/services/email_categorizer.py
   ```

2. **Integrate email intelligence prompts**:
   - Use `EmailIntelligencePrompts` in categorization flow
   - Add spam detection to sync process

3. **Update email sync**:
   - Run spam detection during sync
   - Store spam probability and reasoning

### Phase 4: Label Service

1. **Create LabelService**:
   ```bash
   touch src/services/label_service.py
   ```

2. **Implement label queries**:
   - Inbox, Sent, Drafts, Spam, Trash filters
   - Important, Starred, Snoozed filters
   - Purchases, Scheduled filters

3. **Add to API endpoints**:
   - GET `/api/emails?label=inbox`
   - GET `/api/emails?label=spam`

### Phase 5: Testing and Validation

1. **Unit tests**:
   ```bash
   pytest tests/test_email_parser.py
   pytest tests/test_spam_detection.py
   pytest tests/test_label_service.py
   ```

2. **Integration tests**:
   ```bash
   pytest tests/integration/test_email_sync.py
   ```

---

## 7. API Enhancements

### 7.1 New Query Parameters

```python
# GET /api/emails?label=inbox
# GET /api/emails?label=spam
# GET /api/emails?forwarded=true
# GET /api/emails?reply=true
# GET /api/emails?has_links=true
# GET /api/emails?spam_probability_min=70
```

### 7.2 New Endpoints

```python
# GET /api/labels - List all available labels
# GET /api/emails/{id}/links - Get all links in email
# GET /api/emails/{id}/relationships - Get forwarded/reply relationships
# POST /api/emails/{id}/mark_spam - Mark email as spam
# GET /api/spam/patterns - Get spam detection patterns
```

---

## 8. Core Objective Understanding

### 8.1 Email Summary Generation

**Prompt**: `EMAIL_SUMMARY_PROMPT`

**Extracts**:
- Primary purpose
- Key action items
- Important deadlines
- Main message
- Important data (amounts, dates, reference numbers)
- Links and their purposes
- Meeting details

### 8.2 Data Extraction

```python
def extract_key_data(email: Dict[str, Any]) -> Dict[str, Any]:
    """Extract key data from email."""
    prompt = f"""
Extract the following from this email:
- Dates and deadlines
- Amounts and currency
- Reference numbers (order IDs, invoice numbers, etc.)
- Contact information
- Meeting times and locations
- Important links

Email: {email['body_text'][:2000]}
"""
    
    response = ollama_service.generate(prompt)
    # Parse structured data from response
    return parsed_data
```

---

## 9. Pattern Finding in Mail Data

### 9.1 Email Pattern Analysis

```python
class EmailPatternAnalyzer:
    """Analyze patterns in email data."""
    
    def analyze_sender_patterns(self, emails: List[Email]) -> Dict[str, Any]:
        """Find patterns in sender behavior."""
        # Most frequent senders
        # Sender domains
        # Time patterns (when do they send?)
        # Category patterns (what do they send?)
        
    def analyze_temporal_patterns(self, emails: List[Email]) -> Dict[str, Any]:
        """Find time-based patterns."""
        # Peak email times
        # Day-of-week patterns
        # Monthly patterns
        
    def analyze_category_trends(self, emails: List[Email]) -> Dict[str, Any]:
        """Find category trends over time."""
        # Category distribution
        # Category trends (increasing/decreasing)
        # Category correlations
```

---

## 10. Testing the Implementation

### 10.1 Test Cases

1. **Forwarded Email Detection**:
   - Email with "Fwd:" in subject
   - Email with "Begin forwarded message" in body
   - Extract original sender, subject, date

2. **Reply Detection**:
   - Email with "Re:" in subject
   - Email with "In-Reply-To" header
   - Calculate reply depth

3. **Spam Detection**:
   - Promotional email with unsubscribe link
   - Email from generic sender
   - Email with promotional keywords

4. **Link Extraction**:
   - HTML email with multiple links
   - Plain text email with URLs
   - Categorize links correctly

5. **Label Filtering**:
   - Filter inbox emails
   - Filter sent emails
   - Filter spam emails

---

## 11. Performance Considerations

### 11.1 Optimization Strategies

1. **Batch Processing**:
   - Process emails in batches
   - Cache AI responses for similar emails

2. **Lazy Loading**:
   - Only run AI analysis on demand
   - Cache pattern-based detection

3. **Indexing**:
   - Index on labels, categories, spam_score
   - Index on is_reply, is_forwarded

4. **Background Jobs**:
   - Run spam detection asynchronously
   - Update patterns in background

---

## 12. Future Enhancements

1. **Machine Learning Models**:
   - Train custom spam detection model
   - Train category classification model

2. **Advanced Pattern Recognition**:
   - Email thread visualization
   - Relationship mapping
   - Conversation flow analysis

3. **Smart Filtering**:
   - Auto-categorize based on patterns
   - Suggest filters based on behavior
   - Auto-archive rules

---

## Conclusion

This comprehensive implementation guide provides the roadmap for enhancing MailU with advanced email intelligence capabilities. The system will understand email context, relationships, and content at a deep level, enabling powerful search, filtering, and organization features.

**Next Steps**:
1. Review and approve implementation plan
2. Create feature branches for each phase
3. Implement Phase 1 (Database schema)
4. Test and iterate
5. Deploy incrementally

For questions or clarifications, refer to the code in `src/rag/email_intelligence_prompts.py` and the existing email parsing infrastructure.
