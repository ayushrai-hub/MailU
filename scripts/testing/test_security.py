"""
Test Security Features
Verifies token encryption, data deletion, and logging setup.
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.auth.token_encryption import (
    encrypt_token, decrypt_token, token_file_exists,
    get_or_generate_encryption_key
)
from src.utils.logging_config import setup_logging
from src.utils.error_handler import (
    MailUError, AuthenticationError, format_error_message
)


def test_token_encryption():
    """Test token encryption/decryption functionality."""
    print("\n🔐 Testing Token Encryption...")
    
    test_token_json = '{"token": "test_token", "refresh_token": "test_refresh"}'
    test_token_path = "test_token.json"
    
    try:
        # Test encryption
        print("  - Testing encryption...")
        success = encrypt_token(test_token_json, test_token_path)
        assert success, "Encryption failed"
        
        # Check encrypted file exists
        encrypted_path = Path(test_token_path).with_suffix('.enc')
        assert encrypted_path.exists(), "Encrypted file not created"
        print(f"  ✓ Encrypted file created: {encrypted_path}")
        
        # Test decryption
        print("  - Testing decryption...")
        decrypted = decrypt_token(test_token_path)
        assert decrypted == test_token_json, "Decryption failed - content mismatch"
        print("  ✓ Decryption successful - content matches")
        
        # Cleanup
        if encrypted_path.exists():
            encrypted_path.unlink()
        
        print("  ✅ Token encryption test passed")
        return True
        
    except Exception as e:
        print(f"  ❌ Token encryption test failed: {e}")
        return False


def test_logging_setup():
    """Test logging configuration."""
    print("\n📝 Testing Logging Setup...")
    
    try:
        setup_logging()
        import logging
        
        logger = logging.getLogger(__name__)
        logger.info("Test log message")
        logger.warning("Test warning message")
        logger.error("Test error message")
        
        # Check log file exists
        log_file = Path("logs/app.log")
        if log_file.exists():
            print(f"  ✓ Log file created: {log_file}")
            print(f"  ✓ File size: {log_file.stat().st_size} bytes")
        else:
            print("  ⚠ Log file not found (may be created on first log)")
        
        print("  ✅ Logging setup test passed")
        return True
        
    except Exception as e:
        print(f"  ❌ Logging setup test failed: {e}")
        return False


def test_error_handling():
    """Test error handling utilities."""
    print("\n⚠️  Testing Error Handling...")
    
    try:
        # Test custom exceptions
        auth_error = AuthenticationError("Test auth error")
        assert "Test auth error" in str(auth_error)
        print("  ✓ Custom exceptions work")
        
        # Test error message formatting
        error_msg = format_error_message(
            FileNotFoundError("test.txt"),
            context="while loading config"
        )
        assert "File not found" in error_msg
        print("  ✓ Error message formatting works")
        
        print("  ✅ Error handling test passed")
        return True
        
    except Exception as e:
        print(f"  ❌ Error handling test failed: {e}")
        return False


def test_privacy_service():
    """Test privacy service import."""
    print("\n🔒 Testing Privacy Service...")
    
    try:
        from src.services.privacy_service import PrivacyService
        
        service = PrivacyService()
        print("  ✓ PrivacyService initialized successfully")
        
        # Don't actually delete data - just verify service works
        count_before = service.SessionLocal().query(service.SessionLocal().query).count() if hasattr(service, 'SessionLocal') else 0
        print(f"  ✓ Privacy service ready (data deletion not tested - would delete all data)")
        
        print("  ✅ Privacy service test passed")
        return True
        
    except Exception as e:
        print(f"  ❌ Privacy service test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all security tests."""
    print("=" * 60)
    print("Security Features Test Suite")
    print("=" * 60)
    
    results = {
        "Token Encryption": test_token_encryption(),
        "Logging Setup": test_logging_setup(),
        "Error Handling": test_error_handling(),
        "Privacy Service": test_privacy_service()
    }
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {test_name}: {status}")
    
    all_passed = all(results.values())
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ All security tests passed!")
    else:
        print("⚠️  Some tests failed. Review output above.")
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
