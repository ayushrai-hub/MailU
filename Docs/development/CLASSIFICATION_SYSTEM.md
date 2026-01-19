# Classification System Documentation

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

The MailU classification system implements a hybrid approach combining rule-based and zero-shot classification to achieve >85% accuracy in categorizing emails.

## Architecture

### Components

1. **RuleBasedClassifier** (`src/classification/rule_based_classifier.py`)
   - Keyword-based matching
   - Domain pattern detection
   - Regex pattern matching
   - Fast classification (<1 second per email)

2. **ZeroShotClassifier** (`src/classification/zero_shot_classifier.py`)
   - Uses BART-large-mnli model
   - Natural language inference
   - More flexible than rule-based
   - Slower classification (2-5 seconds per email)

3. **HybridClassifier** (`src/classification/hybrid_classifier.py`)
   - Combines both approaches
   - Uses rule-based for high-confidence matches (>0.8)
   - Falls back to zero-shot for ambiguous cases
   - Optimizes for both speed and accuracy

4. **ClassificationService** (`src/services/classification_service.py`)
   - Service layer for database operations
   - Batch processing
   - Progress tracking
   - Statistics reporting

## Categories

The system classifies emails into the following categories:

- **authentication**: Verification codes, OTPs, login confirmations
- **academic**: Assignments, courses, university emails
- **promotional**: Sales, discounts, marketing emails
- **newsletter**: Newsletters, digests, subscriptions
- **meeting**: Calendar invites, meeting requests
- **certification**: Certificates, course completions
- **transactional**: Receipts, orders, invoices
- **spam**: Spam emails, phishing attempts
- **general**: Default category for unclassified emails

## Usage

### Classify Single Email

```python
from src.classification import HybridClassifier

classifier = HybridClassifier()
email = {
    "subject": "Your verification code",
    "body_text": "Your OTP is 123456",
    "from_email": "noreply@example.com"
}

category, confidence = classifier.classify(email)
print(f"Category: {category}, Confidence: {confidence:.2f}")
```

### Classify All Emails in Database

```python
from src.services.classification_service import ClassificationService

service = ClassificationService()
results = service.classify_all_emails(
    batch_size=100,
    skip_classified=False
)

print(f"Classified: {results['classified']}/{results['total']}")
print(f"Categories: {results['categories']}")
```

### Using the Command Line Script

```bash
# Classify all emails
python scripts/classify_emails.py

# Classify with options
python scripts/classify_emails.py --batch-size 50 --skip-classified
```

## Testing

### Unit Tests

```bash
# Run all classification tests
pytest tests/unit/test_rule_based_classifier.py
pytest tests/unit/test_zero_shot_classifier.py
pytest tests/unit/test_hybrid_classifier.py
pytest tests/unit/test_classification_service.py
```

### Integration Tests

```bash
# Run integration tests
pytest tests/integration/test_classification_integration.py
```

### Accuracy Testing

1. Create test dataset:
```bash
python scripts/create_test_dataset.py --sample-size 100
```

2. Manually label the `true_category` field in `test_data/labeled_emails.json`

3. Run accuracy evaluation:
```bash
python tests/test_classification_accuracy.py test_data/labeled_emails.json reports/classification_report.md
```

## Performance

- **Rule-based**: <1 second per email
- **Zero-shot**: 2-5 seconds per email
- **Hybrid**: Optimized to use rule-based when possible (fast path)
- **Batch processing**: Handles large datasets efficiently

## Configuration

### Model Settings

The zero-shot classifier uses `facebook/bart-large-mnli` by default (~1.6GB). The model is automatically downloaded on first use.

### Confidence Thresholds

- **High confidence (>0.8)**: Use rule-based result directly
- **Medium confidence (0.6-0.8)**: Compare rule-based and zero-shot
- **Low confidence (<0.5)**: Prefer zero-shot (more flexible)

## Database Schema

Emails are stored with:
- `category`: String (50 chars) - Category name
- `category_confidence`: Integer (0-100) - Confidence score

## Error Handling

- Model loading failures: Falls back to rule-based only
- Classification errors: Returns "general" category with 0.3 confidence
- Database errors: Logged and skipped, processing continues

## Future Improvements

- Fine-tuning on labeled data
- Custom category definitions
- Confidence threshold tuning
- Performance optimization for large batches
- Caching of classification results
