# Day 3: Categorization System - Execution Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions
**Role**: You are a Senior ML Engineer and NLP Specialist specializing in email classification, zero-shot learning, and hybrid AI systems.

**System Context**: You are working on MailU. Days 1-2 completed Gmail integration, parsing, and database storage. Today's objective is to build a hybrid categorization system combining rule-based and zero-shot classification to achieve >85% accuracy.

**Execution Mode**: Follow this prompt systematically. Classification accuracy is critical - test thoroughly. Each section must be completed, verified, and audited before proceeding.

**Quality Standard**: Production-ready classification system with >85% accuracy, confidence scores, and comprehensive error handling. Must handle all email types gracefully.

---

## Phase 1: Rule-Based Classification (Hours 1-3)

### Implementation: Rule-Based Classifier
**Role**: ML Engineer / NLP Specialist
**Task**: Create keyword and pattern-based classifier

**File**: `src/classification/rule_based_classifier.py`

**Requirements**:
- [ ] Create `RuleBasedClassifier` class with:
  - `__init__()`: Initialize keyword dictionaries and patterns
  - `classify(email: Dict) -> Tuple[str, float]`: Classify email (returns category, confidence)
  - `_check_keywords(text: str, keywords: List[str]) -> float`: Check keyword matches
  - `_check_domain(email: str, domains: List[str]) -> bool`: Check sender domain
  - `_check_regex(text: str, patterns: List[str]) -> bool`: Check regex patterns
- [ ] Define category keyword dictionaries:
  - **authentication**: ["verification code", "otp", "two-factor", "login code", "security code", "verify your", "confirm your"]
  - **academic**: ["assignment", "homework", "due date", "course", "professor", "lecture", "exam", "syllabus"]
  - **promotional**: ["sale", "discount", "offer", "limited time", "buy now", "unsubscribe"]
  - **newsletter**: ["newsletter", "subscribe", "weekly digest", "monthly update"]
  - **meeting**: ["meeting", "calendar", "schedule", "appointment", "zoom", "teams", "google meet"]
  - **certification**: ["certificate", "certification", "course completion", "diploma"]
  - **transactional**: ["receipt", "order", "invoice", "payment", "confirmation", "transaction"]
  - **spam**: ["click here", "act now", "limited offer", "winner", "prize"]
- [ ] Implement domain-based detection:
  - Check for `.edu` domains → academic
  - Check for `.gov` domains → government/official
  - Known service domains (e.g., "noreply@", "no-reply@") → transactional
- [ ] Implement regex patterns:
  - OTP codes: `\b\d{4,8}\b` in context of "code", "verification"
  - Order numbers: `ORDER\s*#?\s*\d+` or `Order\s*ID:\s*\d+`
  - Dates/deadlines: `due\s+(?:on|by|before)\s+\d{1,2}[/-]\d{1,2}`
- [ ] Confidence scoring:
  - High confidence (0.8-1.0): Multiple keyword matches + domain match
  - Medium confidence (0.6-0.8): Keyword matches or domain match
  - Low confidence (0.4-0.6): Single keyword match
  - Default category: "general" with 0.3 confidence
- [ ] Handle edge cases:
  - Empty subject/body
  - Very short emails
  - Emails with only links
  - Encoded/encoded content

**Verification Steps**:
1. [ ] Test with 50 sample emails: Verify categories assigned
2. [ ] Test confidence scores: Verify high confidence for clear matches
3. [ ] Test edge cases: Empty emails, encoded content
4. [ ] **AUDIT**: Manual review of 20 classifications, verify accuracy >60%

---

## Phase 2: Zero-Shot Classification (Hours 4-7)

### Setup: Transformers Library
**Role**: ML Engineer
**Task**: Set up zero-shot classification model

**Requirements**:
- [ ] Install dependencies:
  - `pip install transformers torch`
  - Verify installation: `python -c "import transformers; print(transformers.__version__)"`
- [ ] Download BART-large-mnli model:
  - Model: `facebook/bart-large-mnli`
  - Size: ~1.6GB (download time: 10-30 minutes)
  - Verify download: Model files in cache

### Implementation: Zero-Shot Classifier
**Role**: ML Engineer
**Task**: Create zero-shot classification service

**File**: `src/classification/zero_shot_classifier.py`

**Requirements**:
- [ ] Create `ZeroShotClassifier` class with:
  - `__init__()`: Load BART-large-mnli model
  - `classify(email: Dict, categories: List[str]) -> Tuple[str, float]`: Classify email
  - `classify_batch(emails: List[Dict], categories: List[str]) -> List[Tuple[str, float]]`: Batch classification
- [ ] Model initialization:
  - Load pipeline: `pipeline("zero-shot-classification", model="facebook/bart-large-mnli")`
  - Set device (CPU/GPU if available)
  - Handle model loading errors gracefully
- [ ] Classification logic:
  - Extract email text: `subject + " " + body_text[:500]` (truncate for model limits)
  - Define categories: ["authentication", "academic", "promotional", "newsletter", "meeting", "certification", "transactional", "spam", "general"]
  - Run classification pipeline
  - Extract top category and confidence score
- [ ] Batch processing:
  - Process multiple emails efficiently
  - Show progress for large batches
  - Handle memory limits (process in chunks)
- [ ] Error handling:
  - Model loading failures
  - Memory errors (fallback to smaller batches)
  - Invalid input handling

**Verification Steps**:
1. [ ] Test model loading: Verify model loads successfully
2. [ ] Test single classification: Classify sample email, verify result
3. [ ] Test batch classification: Classify 10 emails, verify all processed
4. [ ] Test with edge cases: Very long emails, empty emails
5. [ ] **AUDIT**: Manual review of 20 classifications, verify reasonable accuracy

---

## Phase 3: Hybrid Classification Pipeline (Hours 8-10)

### Implementation: Hybrid Classifier
**Role**: ML Engineer / System Architect
**Task**: Combine rule-based and zero-shot classifiers

**File**: `src/classification/hybrid_classifier.py`

**Requirements**:
- [ ] Create `HybridClassifier` class with:
  - `__init__(rule_classifier: RuleBasedClassifier, zero_shot_classifier: ZeroShotClassifier)`: Initialize with both classifiers
  - `classify(email: Dict) -> Tuple[str, float]`: Main classification method
  - `classify_batch(emails: List[Dict]) -> List[Tuple[str, float]]`: Batch classification
- [ ] Hybrid logic:
  - **Step 1**: Run rule-based classifier
  - **Step 2**: If rule-based confidence > 0.8: Use rule-based result
  - **Step 3**: If rule-based confidence ≤ 0.8: Run zero-shot classifier
  - **Step 4**: Compare results, use higher confidence
  - **Step 5**: If both low confidence (<0.5): Use zero-shot result (more flexible)
- [ ] Fallback logic:
  - If zero-shot fails: Use rule-based result
  - If rule-based fails: Use zero-shot result
  - If both fail: Return "general" with 0.3 confidence
- [ ] Performance optimization:
  - Cache rule-based results (fast, no need to re-run)
  - Batch zero-shot calls when possible
  - Skip zero-shot for high-confidence rule-based matches
- [ ] Logging:
  - Log which classifier was used
  - Log confidence scores
  - Log classification time

**File**: `src/services/classification_service.py`

**Requirements**:
- [ ] Create service to classify all emails in database
- [ ] Method: `classify_all_emails(batch_size: int = 100) -> Dict`
- [ ] Process emails in batches
- [ ] Update `category` field in database
- [ ] Show progress and statistics
- [ ] Handle errors gracefully (skip failed emails, continue)

**Verification Steps**:
1. [ ] Test hybrid logic: Verify correct classifier selection
2. [ ] Test fallback: Simulate failures, verify fallback works
3. [ ] Test batch processing: Classify 100 emails, verify all processed
4. [ ] **AUDIT**: Verify classification logic works as designed

---

## Phase 4: Accuracy Validation (Hours 11-12)

### Implementation: Accuracy Testing
**Role**: ML Engineer / QA Engineer
**Task**: Validate classification accuracy

**File**: `src/tests/test_classification_accuracy.py`

**Requirements**:
- [ ] Create test dataset:
  - Manually label 100 random emails (or use existing labels if available)
  - Store in file: `test_data/labeled_emails.json`
  - Format: `[{"email_id": "...", "true_category": "...", "email_data": {...}}]`
- [ ] Create evaluation script:
  - Load test dataset
  - Run classification on all test emails
  - Compare predictions vs true labels
  - Calculate metrics:
    - Overall accuracy
    - Per-category precision, recall, F1-score
    - Confusion matrix
- [ ] Generate classification report:
  - Use `sklearn.metrics.classification_report`
  - Export to: `reports/classification_report.md`
  - Include confusion matrix visualization
- [ ] Fine-tuning recommendations:
  - Identify common misclassifications
  - Suggest keyword additions
  - Suggest category adjustments

**Verification Steps**:
1. [ ] Run evaluation: Test on 100 labeled emails
2. [ ] Verify accuracy >85% overall
3. [ ] Review per-category metrics: Identify weak categories
4. [ ] Generate report: Verify all metrics calculated
5. [ ] **AUDIT**: If accuracy <85%, identify issues and fix

**Success Criteria**:
- [ ] Overall accuracy ≥ 85%
- [ ] All categories have precision ≥ 80%
- [ ] Confusion matrix shows clear patterns (not random)

---

## End of Day Verification & Audit

### Classification Quality Audit
**Role**: ML Engineer / QA Engineer
**Tasks**:
1. [ ] Run accuracy test on 100 labeled emails
2. [ ] Verify accuracy ≥ 85%
3. [ ] Review misclassifications: Identify patterns
4. [ ] Update keyword dictionaries based on errors
5. [ ] Re-test after updates

### Code Quality Audit
**Role**: Senior Code Reviewer
**Tasks**:
1. [ ] Run linter: `ruff check src/classification/`
2. [ ] Fix all linting errors
3. [ ] Verify error handling comprehensive
4. [ ] Check model loading (handle missing model gracefully)
5. [ ] Verify logging is adequate

### Integration Testing
**Role**: QA Engineer
**Tasks**:
1. [ ] Test full pipeline: Load email → Classify → Store category
2. [ ] Test with 1000 emails: Verify all classified
3. [ ] Test performance: Classification should be < 1 second per email (rule-based) or < 5 seconds (zero-shot)
4. [ ] Test batch processing: Classify 1000 emails in batch

### Database Verification
**Role**: Database Administrator
**Tasks**:
1. [ ] Verify categories stored: `SELECT category, COUNT(*) FROM emails GROUP BY category;`
2. [ ] Check for NULL categories: `SELECT COUNT(*) FROM emails WHERE category IS NULL;`
3. [ ] Verify category distribution looks reasonable

### Documentation
**Role**: Technical Writer
**Tasks**:
1. [ ] Document classification system architecture
2. [ ] Document categories and their definitions
3. [ ] Document accuracy metrics and results
4. [ ] Update `README.md` with classification info
5. [ ] Update `development_timeline_task_goal.md` with Day 3 completion

### Git Commit
**Role**: Version Control Manager
**Tasks**:
1. [ ] Review changes: `git status`
2. [ ] Stage files: `git add src/classification/ src/services/classification_service.py src/tests/`
3. [ ] Commit: `git commit -m "Day 3: Hybrid classification system (rule-based + zero-shot), accuracy >85%"`
4. [ ] Verify model files are NOT committed (should be in .gitignore)

---

## Success Criteria

✅ **Day 3 Complete When**:
- [ ] Rule-based classifier implemented and tested
- [ ] Zero-shot classifier implemented and tested
- [ ] Hybrid classifier working (combines both)
- [ ] All 8K emails categorized (if available)
- [ ] Accuracy ≥ 85% on test set
- [ ] Categories stored in database
- [ ] Classification report generated
- [ ] Code quality: Linting passes, proper error handling
- [ ] All code committed to git

## Next Day Preparation
- [ ] Review Day 4 requirements (Embeddings & Vector Database)
- [ ] Understand embedding generation process
- [ ] Prepare for ChromaDB setup

---

## Critical Notes
- **Accuracy**: >85% is the target, but 80%+ is acceptable for MVP
- **Performance**: Rule-based is fast (<1s), zero-shot is slower (2-5s per email)
- **Model Size**: BART-large-mnli is ~1.6GB, ensure disk space available
- **Memory**: Zero-shot classification uses significant RAM, batch carefully
- **Categories**: Can add more categories later, but start with these 8
- **Fallback**: Always have fallback to "general" category
