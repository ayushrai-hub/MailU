"""
Classification Accuracy Testing

This module provides tools for evaluating classification accuracy
on labeled test datasets.
"""

import json
import logging
from pathlib import Path
from typing import List, Dict, Optional
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    precision_recall_fscore_support
)
import pandas as pd

from src.classification.hybrid_classifier import HybridClassifier
from src.classification.rule_based_classifier import RuleBasedClassifier
from src.classification.zero_shot_classifier import ZeroShotClassifier

logger = logging.getLogger(__name__)


class ClassificationAccuracyTester:
    """
    Test classification accuracy on labeled datasets.
    """
    
    def __init__(self, classifier=None):
        """
        Initialize accuracy tester.
        
        Args:
            classifier: Classifier instance (default: HybridClassifier)
        """
        self.classifier = classifier or HybridClassifier()
    
    def load_labeled_dataset(self, file_path: str) -> List[Dict]:
        """
        Load labeled email dataset from JSON file.
        
        Expected format:
        [
            {
                "email_id": "...",
                "true_category": "...",
                "email_data": {
                    "subject": "...",
                    "body_text": "...",
                    "from_email": "..."
                }
            },
            ...
        ]
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            List of labeled email dictionaries
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Dataset file not found: {file_path}")
        
        with open(path, 'r') as f:
            data = json.load(f)
        
        logger.info(f"Loaded {len(data)} labeled emails from {file_path}")
        return data
    
    def evaluate(
        self,
        labeled_emails: List[Dict],
        output_report_path: Optional[str] = None
    ) -> Dict:
        """
        Evaluate classifier on labeled dataset.
        
        Args:
            labeled_emails: List of labeled email dictionaries
            output_report_path: Path to save classification report (optional)
            
        Returns:
            Dictionary with evaluation metrics
        """
        true_labels = []
        predicted_labels = []
        predicted_confidences = []
        
        logger.info(f"Evaluating classifier on {len(labeled_emails)} emails...")
        
        for item in labeled_emails:
            true_category = item.get("true_category")
            email_data = item.get("email_data", {})
            
            if not true_category:
                logger.warning(f"Skipping email without true_category: {item.get('email_id')}")
                continue
            
            try:
                # Classify
                predicted_category, confidence = self.classifier.classify(email_data)
                
                true_labels.append(true_category)
                predicted_labels.append(predicted_category)
                predicted_confidences.append(confidence)
            
            except Exception as e:
                logger.error(f"Error classifying email {item.get('email_id')}: {e}")
                continue
        
        if not true_labels:
            raise ValueError("No valid labeled emails found")
        
        # Calculate metrics
        accuracy = accuracy_score(true_labels, predicted_labels)
        precision, recall, f1, support = precision_recall_fscore_support(
            true_labels,
            predicted_labels,
            average=None,
            zero_division=0
        )
        
        # Per-category metrics
        categories = sorted(set(true_labels + predicted_labels))
        category_metrics = {}
        
        for i, cat in enumerate(categories):
            if i < len(precision):
                category_metrics[cat] = {
                    "precision": float(precision[i]),
                    "recall": float(recall[i]),
                    "f1_score": float(f1[i]),
                    "support": int(support[i])
                }
        
        # Overall metrics
        overall_precision, overall_recall, overall_f1, _ = precision_recall_fscore_support(
            true_labels,
            predicted_labels,
            average='weighted',
            zero_division=0
        )
        
        # Confusion matrix
        cm = confusion_matrix(true_labels, predicted_labels, labels=categories)
        
        # Generate classification report
        report = classification_report(
            true_labels,
            predicted_labels,
            labels=categories,
            output_dict=True
        )
        
        results = {
            "overall_accuracy": float(accuracy),
            "overall_precision": float(overall_precision),
            "overall_recall": float(overall_recall),
            "overall_f1_score": float(overall_f1),
            "category_metrics": category_metrics,
            "confusion_matrix": cm.tolist(),
            "categories": categories,
            "total_samples": len(true_labels),
            "classification_report": report
        }
        
        # Save report if path provided
        if output_report_path:
            self._save_report(results, output_report_path)
        
        return results
    
    def _save_report(self, results: Dict, output_path: str) -> None:
        """
        Save classification report to markdown file.
        
        Args:
            results: Evaluation results dictionary
            output_path: Path to save report
        """
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w') as f:
            f.write("# Classification Accuracy Report\n\n")
            f.write(f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("## Overall Metrics\n\n")
            f.write(f"- **Accuracy**: {results['overall_accuracy']:.2%}\n")
            f.write(f"- **Precision**: {results['overall_precision']:.2%}\n")
            f.write(f"- **Recall**: {results['overall_recall']:.2%}\n")
            f.write(f"- **F1-Score**: {results['overall_f1_score']:.2%}\n")
            f.write(f"- **Total Samples**: {results['total_samples']}\n\n")
            
            f.write("## Per-Category Metrics\n\n")
            f.write("| Category | Precision | Recall | F1-Score | Support |\n")
            f.write("|----------|-----------|--------|----------|----------|\n")
            
            for cat, metrics in results['category_metrics'].items():
                f.write(
                    f"| {cat} | {metrics['precision']:.2%} | "
                    f"{metrics['recall']:.2%} | {metrics['f1_score']:.2%} | "
                    f"{metrics['support']} |\n"
                )
            
            f.write("\n## Confusion Matrix\n\n")
            f.write("Categories: " + ", ".join(results['categories']) + "\n\n")
            f.write("```\n")
            
            # Print confusion matrix
            cm = results['confusion_matrix']
            f.write("True\\Predicted  " + "  ".join(f"{cat[:8]:8s}" for cat in results['categories']) + "\n")
            for i, cat in enumerate(results['categories']):
                row = f"{cat[:14]:14s}  " + "  ".join(f"{cm[i][j]:8d}" for j in range(len(results['categories'])))
                f.write(row + "\n")
            
            f.write("```\n")
        
        logger.info(f"Classification report saved to {output_path}")


def create_test_dataset_from_database(
    database_url: str = "sqlite:///./mailu.db",
    output_path: str = "test_data/labeled_emails.json",
    sample_size: int = 100
) -> None:
    """
    Create a test dataset from database emails (for manual labeling).
    
    Args:
        database_url: Database connection URL
        output_path: Path to save dataset JSON
        sample_size: Number of emails to sample
    """
    from src.db.database import get_engine, get_session_local
    from src.models.email_models import Email
    import random
    
    engine = get_engine(database_url)
    SessionLocal = get_session_local(engine)
    session = SessionLocal()
    
    try:
        # Get random sample of emails
        all_emails = session.query(Email).all()
        sample_emails = random.sample(all_emails, min(sample_size, len(all_emails)))
        
        # Create dataset structure
        dataset = []
        for email in sample_emails:
            dataset.append({
                "email_id": email.gmail_id,
                "true_category": None,  # To be filled manually
                "email_data": {
                    "subject": email.subject or "",
                    "body_text": email.body_text or "",
                    "from_email": email.from_email or ""
                }
            })
        
        # Save to file
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w') as f:
            json.dump(dataset, f, indent=2)
        
        logger.info(f"Created dataset with {len(dataset)} emails at {output_path}")
        logger.info("Please manually label the 'true_category' field for each email")
    
    finally:
        session.close()


if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python test_classification_accuracy.py <labeled_dataset.json> [output_report.md]")
        sys.exit(1)
    
    dataset_path = sys.argv[1]
    report_path = sys.argv[2] if len(sys.argv) > 2 else "reports/classification_report.md"
    
    # Initialize tester
    tester = ClassificationAccuracyTester()
    
    # Load dataset
    labeled_emails = tester.load_labeled_dataset(dataset_path)
    
    # Evaluate
    results = tester.evaluate(labeled_emails, report_path)
    
    # Print summary
    print(f"\n{'='*60}")
    print("Classification Accuracy Results")
    print(f"{'='*60}")
    print(f"Overall Accuracy: {results['overall_accuracy']:.2%}")
    print(f"Overall Precision: {results['overall_precision']:.2%}")
    print(f"Overall Recall: {results['overall_recall']:.2%}")
    print(f"Overall F1-Score: {results['overall_f1_score']:.2%}")
    print(f"Total Samples: {results['total_samples']}")
    print(f"\nReport saved to: {report_path}")
