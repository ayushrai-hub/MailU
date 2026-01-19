"""
Unit Tests: Token Encryption Module

Tests against: Day 1 - Security Requirements for Token Storage
Coverage Target: >90%

This test suite implements brutal, comprehensive testing of every function
in the token_encryption module, including encryption, decryption, and security.
"""

import pytest
import os
import stat
import base64
import tempfile
from unittest.mock import Mock, patch, mock_open, MagicMock
from pathlib import Path
from cryptography.fernet import Fernet

from src.auth.token_encryption import (
    get_or_generate_encryption_key,
    get_fernet_instance,
    ensure_secure_permissions,
    encrypt_token,
    decrypt_token,
    token_file_exists
)


class TestGetOrGenerateEncryptionKey:
    """Test suite for get_or_generate_encryption_key function"""
    
    @patch.dict(os.environ, {"ENCRYPTION_KEY": base64.urlsafe_b64encode(Fernet.generate_key()).decode()})
    def test_get_encryption_key_from_env(self):
        """
        Test: get_or_generate_encryption_key - Key exists in environment
        Against: Requirement - Load encryption key from environment
        Expected: Returns key from ENCRYPTION_KEY env var
        """
        # Act
        result = get_or_generate_encryption_key()
        
        # Assert
        assert result is not None
        assert isinstance(result, bytes)
        # Fernet key is 32 bytes, but when encoded it's 44 characters (base64)
        # After decoding it should be 32 bytes
        assert len(result) >= 32  # At least 32 bytes
    
    @patch.dict(os.environ, {}, clear=True)
    def test_generate_encryption_key_missing_env(self):
        """
        Test: get_or_generate_encryption_key - No key in environment
        Against: Edge case - Missing ENCRYPTION_KEY
        Expected: Generates new key
        """
        # Act
        result = get_or_generate_encryption_key()
        
        # Assert
        assert result is not None
        assert isinstance(result, bytes)
        assert len(result) >= 32  # At least 32 bytes
    
    @patch.dict(os.environ, {"ENCRYPTION_KEY": "invalid_base64_key!@#"})
    def test_invalid_encryption_key_in_env(self):
        """
        Test: get_or_generate_encryption_key - Invalid key format
        Against: Error handling - Invalid key format
        Expected: Generates new key on decode error
        """
        # Act
        result = get_or_generate_encryption_key()
        
        # Assert
        assert result is not None
        assert isinstance(result, bytes)
        assert len(result) >= 32  # At least 32 bytes
    
    @patch.dict(os.environ, {"ENCRYPTION_KEY": ""})
    def test_empty_encryption_key_in_env(self):
        """
        Test: get_or_generate_encryption_key - Empty key string
        Against: Edge case - Empty environment variable
        Expected: Generates new key
        """
        # Act
        result = get_or_generate_encryption_key()
        
        # Assert
        assert result is not None
        assert isinstance(result, bytes)
    
    @patch.dict(os.environ, {"ENCRYPTION_KEY": "YQ=="})  # Base64 for "a" (too short)
    def test_short_encryption_key_in_env(self):
        """
        Test: get_or_generate_encryption_key - Key too short
        Against: Edge case - Invalid key length
        Expected: Generates new key
        """
        # Act
        result = get_or_generate_encryption_key()
        
        # Assert
        assert result is not None
        assert isinstance(result, bytes)


class TestGetFernetInstance:
    """Test suite for get_fernet_instance function"""
    
    @patch('src.auth.token_encryption.get_or_generate_encryption_key')
    def test_get_fernet_instance_success(self, mock_get_key):
        """
        Test: get_fernet_instance - Successful Fernet creation
        Against: Requirement - Create Fernet instance for encryption
        Expected: Returns Fernet instance
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_get_key.return_value = test_key
        
        # Act
        result = get_fernet_instance()
        
        # Assert
        assert result is not None
        assert isinstance(result, Fernet)
        mock_get_key.assert_called_once()
    
    @patch('src.auth.token_encryption.get_or_generate_encryption_key')
    def test_get_fernet_instance_with_valid_key(self, mock_get_key):
        """
        Test: get_fernet_instance - Uses valid key
        Against: Requirement - Fernet instance with proper key
        Expected: Fernet can encrypt/decrypt
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_get_key.return_value = test_key
        
        # Act
        fernet = get_fernet_instance()
        test_data = b"test data"
        encrypted = fernet.encrypt(test_data)
        decrypted = fernet.decrypt(encrypted)
        
        # Assert
        assert decrypted == test_data


class TestEnsureSecurePermissions:
    """Test suite for ensure_secure_permissions function"""
    
    def test_ensure_secure_permissions_success(self):
        """
        Test: ensure_secure_permissions - Successfully set permissions
        Against: Security requirement - File permissions set to 600
        Expected: Sets file permissions to 600 (owner read/write only)
        """
        # Arrange
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            temp_path = tmp_file.name
        
        try:
            # Act
            ensure_secure_permissions(temp_path)
            
            # Assert
            file_stat = os.stat(temp_path)
            file_mode = stat.S_IMODE(file_stat.st_mode)
            expected_mode = stat.S_IRUSR | stat.S_IWUSR  # 0o600
            assert file_mode == expected_mode
        finally:
            # Cleanup
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    
    def test_ensure_secure_permissions_nonexistent_file(self):
        """
        Test: ensure_secure_permissions - File doesn't exist
        Against: Edge case - Nonexistent file
        Expected: Handles gracefully without error
        """
        # Arrange
        nonexistent_path = "/tmp/nonexistent_file_12345.txt"
        
        # Act & Assert - Should not raise exception
        try:
            ensure_secure_permissions(nonexistent_path)
        except Exception as e:
            pytest.fail(f"Should handle nonexistent file gracefully: {e}")
    
    @patch('src.auth.token_encryption.os.chmod')
    @patch('src.auth.token_encryption.os.path.exists')
    def test_ensure_secure_permissions_chmod_fails(self, mock_exists, mock_chmod):
        """
        Test: ensure_secure_permissions - chmod fails
        Against: Error handling - Permission errors
        Expected: Logs warning but doesn't raise exception
        """
        # Arrange
        mock_exists.return_value = True
        mock_chmod.side_effect = PermissionError("Permission denied")
        
        # Act & Assert - Should not raise exception
        try:
            ensure_secure_permissions("/tmp/test_file.txt")
        except Exception as e:
            pytest.fail(f"Should handle chmod failure gracefully: {e}")


class TestEncryptToken:
    """Test suite for encrypt_token function"""
    
    @patch('src.auth.token_encryption.get_fernet_instance')
    @patch('src.auth.token_encryption.ensure_secure_permissions')
    def test_encrypt_token_success(self, mock_permissions, mock_get_fernet):
        """
        Test: encrypt_token - Successful token encryption
        Against: Requirement - Encrypt token and save to file
        Expected: Returns True and creates encrypted file
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_fernet = Fernet(test_key)
        mock_get_fernet.return_value = mock_fernet
        
        token_json = '{"token": "test_token", "refresh_token": "test_refresh"}'
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            
            # Act
            result = encrypt_token(token_json, token_path)
            
            # Assert
            assert result is True
            encrypted_path = Path(token_path).with_suffix('.enc')
            assert encrypted_path.exists()
            
            # Verify encryption works
            encrypted_data = encrypted_path.read_bytes()
            decrypted = mock_fernet.decrypt(encrypted_data)
            assert decrypted.decode() == token_json
    
    @patch('src.auth.token_encryption.get_fernet_instance')
    def test_encrypt_token_removes_plain_file(self, mock_get_fernet):
        """
        Test: encrypt_token - Removes plain token file after encryption
        Against: Security requirement - Remove plain file
        Expected: Plain token.json file deleted
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_fernet = Fernet(test_key)
        mock_get_fernet.return_value = mock_fernet
        
        token_json = '{"token": "test"}'
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            
            # Create plain file
            Path(token_path).write_text("old content")
            assert Path(token_path).exists()
            
            # Act
            result = encrypt_token(token_json, token_path)
            
            # Assert
            assert result is True
            assert not Path(token_path).exists()
            assert Path(token_path).with_suffix('.enc').exists()
    
    @patch('src.auth.token_encryption.get_fernet_instance')
    def test_encrypt_token_empty_string(self, mock_get_fernet):
        """
        Test: encrypt_token - Empty token string
        Against: Edge case - Empty input
        Expected: Returns True and encrypts empty string
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_fernet = Fernet(test_key)
        mock_get_fernet.return_value = mock_fernet
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            
            # Act
            result = encrypt_token("", token_path)
            
            # Assert
            assert result is True
    
    @patch('src.auth.token_encryption.get_fernet_instance')
    def test_encrypt_token_very_long_string(self, mock_get_fernet):
        """
        Test: encrypt_token - Very long token string
        Against: Edge case - Large data
        Expected: Successfully encrypts large token
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_fernet = Fernet(test_key)
        mock_get_fernet.return_value = mock_fernet
        
        # 10KB of JSON data
        token_json = '{"token": "' + ('a' * 10000) + '"}'
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            
            # Act
            result = encrypt_token(token_json, token_path)
            
            # Assert
            assert result is True
    
    @patch('src.auth.token_encryption.get_fernet_instance')
    def test_encrypt_token_fernet_fails(self, mock_get_fernet):
        """
        Test: encrypt_token - Fernet encryption fails
        Against: Error handling - Encryption failure
        Expected: Returns False
        """
        # Arrange
        mock_fernet = Mock()
        mock_fernet.encrypt.side_effect = Exception("Encryption error")
        mock_get_fernet.return_value = mock_fernet
        
        # Act
        result = encrypt_token('{"token": "test"}', "test_token.json")
        
        # Assert
        assert result is False
    
    @patch('src.auth.token_encryption.get_fernet_instance')
    @patch('src.auth.token_encryption.Path')
    def test_encrypt_token_file_write_fails(self, mock_path, mock_get_fernet):
        """
        Test: encrypt_token - File write fails
        Against: Error handling - I/O errors
        Expected: Returns False
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_fernet = Fernet(test_key)
        mock_get_fernet.return_value = mock_fernet
        
        mock_path_obj = Mock()
        mock_path_obj.with_suffix.return_value.write_bytes.side_effect = IOError("Write error")
        mock_path.return_value = mock_path_obj
        
        # Act
        result = encrypt_token('{"token": "test"}', "test_token.json")
        
        # Assert
        assert result is False


class TestDecryptToken:
    """Test suite for decrypt_token function"""
    
    @patch('src.auth.token_encryption.get_fernet_instance')
    def test_decrypt_token_success(self, mock_get_fernet):
        """
        Test: decrypt_token - Successful token decryption
        Against: Requirement - Decrypt token from encrypted file
        Expected: Returns decrypted token JSON string
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_fernet = Fernet(test_key)
        mock_get_fernet.return_value = mock_fernet
        
        token_json = '{"token": "test_token", "refresh_token": "test_refresh"}'
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            encrypted_path = Path(token_path).with_suffix('.enc')
            
            # Encrypt and save
            encrypted_data = mock_fernet.encrypt(token_json.encode())
            encrypted_path.write_bytes(encrypted_data)
            
            # Act
            result = decrypt_token(token_path)
            
            # Assert
            assert result == token_json
    
    @patch('src.auth.token_encryption.get_fernet_instance')
    @patch('src.auth.token_encryption.encrypt_token')
    def test_decrypt_token_migrates_plain_file(self, mock_encrypt, mock_get_fernet):
        """
        Test: decrypt_token - Migrates plain token file to encrypted
        Against: Requirement - Automatic migration of plain files
        Expected: Reads plain file, encrypts it, returns content
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_fernet = Fernet(test_key)
        mock_get_fernet.return_value = mock_fernet
        mock_encrypt.return_value = True
        
        token_json = '{"token": "test_token"}'
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            
            # Create plain file (no .enc file)
            Path(token_path).write_text(token_json)
            
            # Act
            result = decrypt_token(token_path)
            
            # Assert
            assert result == token_json
            mock_encrypt.assert_called_once_with(token_json, token_path)
    
    def test_decrypt_token_file_not_found(self):
        """
        Test: decrypt_token - Token file doesn't exist
        Against: Edge case - Missing file
        Expected: Returns None
        """
        # Act
        result = decrypt_token("/tmp/nonexistent_token_12345.json")
        
        # Assert
        assert result is None
    
    @patch('src.auth.token_encryption.get_fernet_instance')
    def test_decrypt_token_corrupted_file(self, mock_get_fernet):
        """
        Test: decrypt_token - Corrupted encrypted file
        Against: Error handling - Corrupted data
        Expected: Returns None
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_fernet = Fernet(test_key)
        mock_get_fernet.return_value = mock_fernet
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            encrypted_path = Path(token_path).with_suffix('.enc')
            
            # Write corrupted data
            encrypted_path.write_bytes(b"corrupted_encrypted_data")
            
            # Act
            result = decrypt_token(token_path)
            
            # Assert
            assert result is None
    
    @patch('src.auth.token_encryption.get_fernet_instance')
    def test_decrypt_token_empty_file(self, mock_get_fernet):
        """
        Test: decrypt_token - Empty encrypted file
        Against: Edge case - Empty file
        Expected: Returns None
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_fernet = Fernet(test_key)
        mock_get_fernet.return_value = mock_fernet
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            encrypted_path = Path(token_path).with_suffix('.enc')
            
            # Write empty file
            encrypted_path.write_bytes(b"")
            
            # Act
            result = decrypt_token(token_path)
            
            # Assert
            assert result is None
    
    @patch('src.auth.token_encryption.get_fernet_instance')
    def test_decrypt_token_wrong_key(self, mock_get_fernet):
        """
        Test: decrypt_token - Decrypt with wrong key
        Against: Security requirement - Wrong key fails
        Expected: Returns None
        """
        # Arrange
        # Encrypt with one key
        key1 = Fernet.generate_key()
        fernet1 = Fernet(key1)
        token_json = '{"token": "test"}'
        encrypted_data = fernet1.encrypt(token_json.encode())
        
        # Try to decrypt with different key
        key2 = Fernet.generate_key()
        fernet2 = Fernet(key2)
        mock_get_fernet.return_value = fernet2
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            encrypted_path = Path(token_path).with_suffix('.enc')
            encrypted_path.write_bytes(encrypted_data)
            
            # Act
            result = decrypt_token(token_path)
            
            # Assert
            assert result is None


class TestTokenFileExists:
    """Test suite for token_file_exists function"""
    
    def test_token_file_exists_encrypted(self):
        """
        Test: token_file_exists - Encrypted file exists
        Against: Requirement - Detect encrypted file
        Expected: Returns True
        """
        # Arrange
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            encrypted_path = Path(token_path).with_suffix('.enc')
            encrypted_path.write_text("encrypted data")
            
            # Act
            result = token_file_exists(token_path)
            
            # Assert
            assert result is True
    
    def test_token_file_exists_plain(self):
        """
        Test: token_file_exists - Plain file exists
        Against: Requirement - Detect plain file
        Expected: Returns True
        """
        # Arrange
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            Path(token_path).write_text("plain data")
            
            # Act
            result = token_file_exists(token_path)
            
            # Assert
            assert result is True
    
    def test_token_file_exists_both(self):
        """
        Test: token_file_exists - Both encrypted and plain files exist
        Against: Edge case - Both files present
        Expected: Returns True
        """
        # Arrange
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            Path(token_path).write_text("plain data")
            Path(token_path).with_suffix('.enc').write_text("encrypted data")
            
            # Act
            result = token_file_exists(token_path)
            
            # Assert
            assert result is True
    
    def test_token_file_exists_neither(self):
        """
        Test: token_file_exists - Neither file exists
        Against: Edge case - Missing files
        Expected: Returns False
        """
        # Act
        result = token_file_exists("/tmp/nonexistent_token_12345.json")
        
        # Assert
        assert result is False
    
    def test_token_file_exists_empty_path(self):
        """
        Test: token_file_exists - Empty path string
        Against: Edge case - Empty input
        Expected: Handles empty path gracefully
        """
        # Act & Assert
        # Empty path may raise ValueError or return False depending on Path() behavior
        try:
            result = token_file_exists("")
            # If no exception, should return False
            assert result is False
        except ValueError:
            # Acceptable behavior for invalid path
            pass


class TestEncryptionDecryptionIntegration:
    """Integration tests for encryption/decryption workflow"""
    
    @patch('src.auth.token_encryption.get_or_generate_encryption_key')
    def test_encrypt_decrypt_round_trip(self, mock_get_key):
        """
        Test: encrypt_token + decrypt_token - Round trip
        Against: Requirement - Data integrity in encryption cycle
        Expected: Decrypted data matches original
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_get_key.return_value = test_key
        
        token_json = '{"token": "test_token", "refresh_token": "test_refresh", "expiry": 12345}'
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            
            # Act
            encrypt_result = encrypt_token(token_json, token_path)
            decrypt_result = decrypt_token(token_path)
            
            # Assert
            assert encrypt_result is True
            assert decrypt_result == token_json
    
    @patch('src.auth.token_encryption.get_or_generate_encryption_key')
    def test_encrypt_decrypt_unicode_data(self, mock_get_key):
        """
        Test: encrypt_token + decrypt_token - Unicode data
        Against: Edge case - Unicode characters
        Expected: Properly handles unicode
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_get_key.return_value = test_key
        
        token_json = '{"token": "test_token_日本語_éñ"}'
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            
            # Act
            encrypt_result = encrypt_token(token_json, token_path)
            decrypt_result = decrypt_token(token_path)
            
            # Assert
            assert encrypt_result is True
            assert decrypt_result == token_json
    
    @patch('src.auth.token_encryption.get_or_generate_encryption_key')
    def test_encrypt_decrypt_special_characters(self, mock_get_key):
        """
        Test: encrypt_token + decrypt_token - Special characters
        Against: Edge case - Special JSON characters
        Expected: Properly escapes and preserves special chars
        """
        # Arrange
        test_key = Fernet.generate_key()
        mock_get_key.return_value = test_key
        
        token_json = '{"token": "test\\"with\\"quotes", "newline": "test\\nline"}'
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            token_path = os.path.join(tmp_dir, "token.json")
            
            # Act
            encrypt_result = encrypt_token(token_json, token_path)
            decrypt_result = decrypt_token(token_path)
            
            # Assert
            assert encrypt_result is True
            assert decrypt_result == token_json
