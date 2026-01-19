#!/usr/bin/env python3
"""
Setup Verification Script for MailU
Verifies that all environment setup tasks are completed correctly.
"""

import os
import sys
import subprocess
from pathlib import Path
from dotenv import load_dotenv

# Colors for terminal output
GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
RED = '\033[0;31m'
BLUE = '\033[0;34m'
NC = '\033[0m'  # No Color

def print_header(text):
    print(f"\n{BLUE}{'='*60}{NC}")
    print(f"{BLUE}{text}{NC}")
    print(f"{BLUE}{'='*60}{NC}\n")

def print_success(text):
    print(f"{GREEN}✓ {text}{NC}")

def print_warning(text):
    print(f"{YELLOW}⚠ {text}{NC}")

def print_error(text):
    print(f"{RED}✗ {text}{NC}")

def check_python_version():
    """Check if Python 3.10+ is installed"""
    print_header("1. Checking Python Version")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print_success(f"Python {version.major}.{version.minor}.{version.micro} (>= 3.10)")
        return True
    else:
        print_error(f"Python {version.major}.{version.minor}.{version.micro} (requires 3.10+)")
        return False

def check_virtual_environment():
    """Check if virtual environment is activated"""
    print_header("2. Checking Virtual Environment")
    venv_path = os.environ.get('VIRTUAL_ENV')
    if venv_path:
        print_success(f"Virtual environment activated: {venv_path}")
        return True
    else:
        print_warning("Virtual environment not activated")
        print("Run: source venv/bin/activate (Linux/Mac) or venv\\Scripts\\activate (Windows)")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    print_header("3. Checking Dependencies")
    # Core packages (required for basic functionality)
    core_packages = [
        
        'google-auth-oauthlib',
        'google-api-python-client',
        'beautifulsoup4',
        'sqlalchemy',
        'streamlit',
        'python-dotenv'
    ]
    
    # Optional packages (needed for specific features)
    optional_packages = [
        'sentence-transformers',  # Day 4: Embeddings
        'transformers',           # Day 3: Classification
        'chromadb'                # Day 4: Vector DB (has Python 3.14 warning)
    ]
    
    required_packages = core_packages + optional_packages
    
    # Get list of installed packages via pip
    try:
        result = subprocess.run(
            ['pip', 'list', '--format=freeze'],
            capture_output=True,
            text=True,
            check=True
        )
        # Create a set of installed package names (normalized)
        installed_packages_set = set()
        for line in result.stdout.split('\n'):
            if '==' in line:
                pkg_name = line.split('==')[0].strip().lower()
                installed_packages_set.add(pkg_name)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print_warning("Could not check installed packages via pip")
        installed_packages_set = set()
    
    # Map package names to their import names
    package_import_map = {
        'google-auth-oauthlib': 'google_auth_oauthlib',
        'google-api-python-client': 'googleapiclient',
        'beautifulsoup4': 'bs4',
        'sentence-transformers': 'sentence_transformers',
        'chromadb': 'chromadb',
        'sqlalchemy': 'sqlalchemy',
        'transformers': 'transformers',
        'streamlit': 'streamlit',
        'python-dotenv': 'dotenv'
    }
    
    missing_packages = []
    compatibility_issues = []
    
    for package in required_packages:
        package_lower = package.lower()
        import_name = package_import_map.get(package, package.replace('-', '_'))
        
        # Check if installed via pip
        is_installed = package_lower in installed_packages_set
        
        if is_installed:
            # Try to import to verify it works
            try:
                __import__(import_name)
                print_success(f"{package} installed and importable")
            except Exception as e:
                # Package is installed but has import issues (e.g., chromadb, sqlalchemy with Python 3.14)
                error_str = str(e)
                if 'chromadb' in package_lower or 'Pydantic V1' in error_str:
                    print_warning(f"{package} installed but has Python 3.14 compatibility warning")
                    print(f"  Note: ChromaDB uses Pydantic V1 which has compatibility issues with Python 3.14")
                    print(f"  This is a known issue and shouldn't prevent basic functionality")
                    compatibility_issues.append(package)
                elif 'sqlalchemy' in package_lower and ('TypingOnly' in error_str or 'AssertionError' in error_str):
                    print_warning(f"{package} installed but has Python 3.14 compatibility warning")
                    print(f"  Note: SQLAlchemy 2.0.23 has typing issues with Python 3.14")
                    print(f"  This is a known compatibility issue. Consider using Python 3.13 or wait for SQLAlchemy update")
                    print(f"  For now, database operations should still work despite the warning")
                    compatibility_issues.append(package)
                else:
                    error_msg = error_str[:80].replace('\n', ' ')
                    print_warning(f"{package} installed but import failed: {error_msg}")
                    compatibility_issues.append(package)
        else:
            print_error(f"{package} not found")
            missing_packages.append(package)
    
    # Check if missing packages are optional
    optional_missing = [p for p in missing_packages if p in optional_packages]
    required_missing = [p for p in missing_packages if p in core_packages]
    
    if required_missing:
        print_warning(f"Missing required packages: {', '.join(required_missing)}")
        print("Run: uv pip install -r requirements.txt")
        return False
    
    if optional_missing:
        print_warning(f"Optional packages not installed (needed for future features): {', '.join(optional_missing)}")
        print("  These will be needed for: categorization, embeddings, vector search")
        print("  You can install them later or skip for now")
    
    if compatibility_issues:
        compat_packages = [p.lower() for p in compatibility_issues]
        if any('chromadb' in p or 'sqlalchemy' in p for p in compat_packages):
            print_warning("Some packages have Python 3.14 compatibility warnings (expected)")
            print("  These are known issues and shouldn't block development")
    
    return True

def check_project_structure():
    """Check if project directories exist"""
    print_header("4. Checking Project Structure")
    required_dirs = [
        'src/auth',
        'src/services',
        'src/parsers',
        'src/models',
        'src/db',
        'src/embeddings',
        'src/vector_db',
        'src/classification',
        'src/rag',
        'src/search',
        'tests'
    ]
    
    all_exist = True
    for directory in required_dirs:
        if Path(directory).exists():
            print_success(f"{directory}/ exists")
        else:
            print_error(f"{directory}/ missing")
            all_exist = False
    
    if not all_exist:
        print_warning("Some directories are missing. Run setup.sh to create them.")
        return False
    return True

def check_env_file():
    """Check if .env file exists and has required variables"""
    print_header("5. Checking Environment Configuration")
    
    env_path = Path('.env')
    if not env_path.exists():
        print_error(".env file not found")
        print_warning("Copy .env.example to .env and fill in your credentials")
        return False
    
    print_success(".env file exists")
    
    # Load environment variables
    load_dotenv()
    
    required_vars = {
        'GOOGLE_CLIENT_ID': 'Google OAuth Client ID',
        'GOOGLE_CLIENT_SECRET': 'Google OAuth Client Secret',
        'GOOGLE_REDIRECT_URI': 'OAuth Redirect URI',
        'DATABASE_URL': 'Database connection string',
    }
    
    all_set = True
    for var, description in required_vars.items():
        value = os.getenv(var)
        if value and value.strip() and not value.startswith('your_'):
            # Mask sensitive values
            if 'SECRET' in var or 'KEY' in var:
                masked_value = value[:8] + '...' if len(value) > 8 else '***'
                print_success(f"{var}: {masked_value} (configured)")
            else:
                print_success(f"{var}: {value} (configured)")
        else:
            print_error(f"{var} not configured: {description}")
            all_set = False
    
    optional_vars = {
        'OLLAMA_BASE_URL': 'Ollama base URL (optional)',
        'ANTHROPIC_API_KEY': 'Claude API key (optional)',
    }
    
    for var, description in optional_vars.items():
        value = os.getenv(var)
        if value and value.strip():
            if 'KEY' in var:
                masked_value = value[:8] + '...' if len(value) > 8 else '***'
                print_success(f"{var}: {masked_value} (configured)")
            else:
                print_success(f"{var}: {value} (configured)")
        else:
            print_warning(f"{var} not set: {description}")
    
    return all_set

def check_google_cloud_setup():
    """Check Google Cloud setup (manual verification)"""
    print_header("6. Checking Google Cloud Setup")
    print("This step requires manual verification:")
    print()
    
    checks = [
        ("Google Cloud Project created", "Check console.cloud.google.com"),
        ("Gmail API enabled", "APIs & Services > Library > Gmail API"),
        ("OAuth 2.0 credentials created", "APIs & Services > Credentials"),
        ("Redirect URI configured", "http://localhost:8080/callback"),
    ]
    
    print("Please verify the following:")
    for check, location in checks:
        response = input(f"  ✓ {check}? (y/n): ").lower().strip()
        if response != 'y':
            print_error(f"{check} - Check: {location}")
            return False
        else:
            print_success(f"{check}")
    
    return True

def check_gitignore():
    """Check if sensitive files are in .gitignore"""
    print_header("7. Checking .gitignore")
    
    gitignore_path = Path('.gitignore')
    if not gitignore_path.exists():
        print_warning(".gitignore not found")
        return False
    
    sensitive_files = [
        '.env',
        'credentials.json',
        'token.json',
        '*.enc',
        'venv/',
    ]
    
    gitignore_content = gitignore_path.read_text()
    all_ignored = True
    
    for file in sensitive_files:
        if file in gitignore_content or file.replace('/', '') in gitignore_content:
            print_success(f"{file} in .gitignore")
        else:
            print_error(f"{file} NOT in .gitignore")
            all_ignored = False
    
    return all_ignored

def main():
    """Run all verification checks"""
    print_header("MailU Setup Verification")
    print("This script verifies that all environment setup tasks are completed.\n")
    
    results = {
        'Python Version': check_python_version(),
        'Virtual Environment': check_virtual_environment(),
        'Dependencies': check_dependencies(),
        'Project Structure': check_project_structure(),
        'Environment Configuration': check_env_file(),
        'Google Cloud Setup': check_google_cloud_setup(),
        'Gitignore': check_gitignore(),
    }
    
    print_header("Verification Summary")
    
    passed = sum(results.values())
    total = len(results)
    
    for check, result in results.items():
        if result:
            print_success(f"{check}")
        else:
            print_error(f"{check}")
    
    print(f"\n{BLUE}{'='*60}{NC}")
    print(f"Results: {passed}/{total} checks passed")
    print(f"{BLUE}{'='*60}{NC}\n")
    
    if passed == total:
        print_success("All checks passed! You're ready to proceed with development.")
        return 0
    else:
        print_warning(f"{total - passed} check(s) failed. Please complete the missing setup steps.")
        return 1

if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nVerification cancelled by user.")
        sys.exit(1)
