# Scripts Directory

This directory contains utility scripts organized by category for better maintainability.

## Directory Structure

### 📦 setup/
Scripts for project setup and verification:
- `install_dependencies.sh` - Install project dependencies
- `verify_setup.py` - Verify environment setup is correct

### 🔐 auth/
Authentication and OAuth-related scripts:
- `encrypt_existing_token.py` - Encrypt existing plain text token files
- `start_oauth_server.sh` - Start FastAPI OAuth server
- `test_oauth.py` - Test OAuth flow
- `test_oauth_fastapi.py` - Test FastAPI OAuth implementation
- `verify_google_cloud.py` - Verify Google Cloud configuration
- `verify_token.py` - Verify OAuth token validity

### 📧 email_operations/
Gmail email fetching and syncing:
- `fetch_full_emails.py` - Fetch complete email content from Gmail
- `fetch_gmail.py` - Simple Gmail message fetching
- `sync_emails.py` - Sync emails from Gmail to local database

### 🗄️ database/
Database exploration and data management:
- `create_test_dataset.py` - Create test dataset from database emails
- `explore_database.py` - Explore database structure and contents

### 🤖 processing/
AI and processing scripts:
- `classify_emails.py` - Classify emails using AI

### 🧪 testing/
Test scripts for various components:
- `test_day1_integration.py` - Integration tests for Day 1 features
- `test_new_modules.py` - Test new module implementations
- `test_report_generator.py` - Test report generation functionality
- `test_security.py` - Test security features (encryption, logging, etc.)

### 🛠️ utilities/
General utility scripts:
- `add_deletion_protection_notice.py` - Add deletion protection notices to files

## Usage

Scripts can be run from the project root or from within their category directory:

```bash
# From project root
python scripts/setup/verify_setup.py
python scripts/email_operations/sync_emails.py

# From category directory
cd scripts/auth
python verify_token.py
```

## Path References

All scripts use relative path references that automatically resolve to the project root:
- Python scripts: `Path(__file__).parent.parent.parent`
- Shell scripts: `$(dirname "$0")/../..`

This ensures scripts work correctly regardless of where they're executed from.
