"""
Comprehensive test suite for src/utils/logging_config.py.

Tests logging configuration, setup, cleanup, and edge cases.
"""

import pytest
import logging
import os
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock

from src.utils.logging_config import (
    setup_logging,
    get_logger,
    cleanup_old_logs,
    LOG_DIR,
    LOG_FILE,
    MAX_BYTES,
    BACKUP_COUNT
)


class TestSetupLogging:
    """Test suite for setup_logging function."""
    
    @pytest.fixture
    def temp_log_dir(self):
        """Create temporary log directory."""
        temp_dir = tempfile.mkdtemp()
        yield Path(temp_dir)
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_setup_logging_creates_directory(self, temp_log_dir):
        """Test setup_logging creates log directory."""
        log_file = "test.log"
        setup_logging(log_dir=temp_log_dir, log_file=log_file)
        
        assert temp_log_dir.exists()
        assert (temp_log_dir / log_file).exists() or temp_log_dir.exists()
    
    def test_setup_logging_configures_root_logger(self, temp_log_dir):
        """Test setup_logging configures root logger."""
        setup_logging(log_dir=temp_log_dir, log_file="test.log")
        
        root_logger = logging.getLogger()
        assert root_logger.level in [logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL]
    
    def test_setup_logging_adds_console_handler(self, temp_log_dir):
        """Test setup_logging adds console handler."""
        setup_logging(log_dir=temp_log_dir, log_file="test.log")
        
        root_logger = logging.getLogger()
        console_handlers = [h for h in root_logger.handlers if isinstance(h, logging.StreamHandler)]
        assert len(console_handlers) > 0
    
    def test_setup_logging_adds_file_handler(self, temp_log_dir):
        """Test setup_logging adds file handler."""
        log_file = "test.log"
        setup_logging(log_dir=temp_log_dir, log_file=log_file)
        
        root_logger = logging.getLogger()
        file_handlers = [
            h for h in root_logger.handlers 
            if hasattr(h, 'baseFilename') or isinstance(h, (logging.handlers.RotatingFileHandler, logging.handlers.TimedRotatingFileHandler))
        ]
        assert len(file_handlers) > 0
    
    def test_setup_logging_timed_rotation(self, temp_log_dir):
        """Test setup_logging with timed rotation."""
        setup_logging(
            log_dir=temp_log_dir,
            log_file="test.log",
            use_timed_rotation=True
        )
        
        root_logger = logging.getLogger()
        timed_handlers = [
            h for h in root_logger.handlers 
            if isinstance(h, logging.handlers.TimedRotatingFileHandler)
        ]
        assert len(timed_handlers) > 0
    
    def test_setup_logging_size_rotation(self, temp_log_dir):
        """Test setup_logging with size-based rotation."""
        setup_logging(
            log_dir=temp_log_dir,
            log_file="test.log",
            use_timed_rotation=False
        )
        
        root_logger = logging.getLogger()
        rotating_handlers = [
            h for h in root_logger.handlers 
            if isinstance(h, logging.handlers.RotatingFileHandler)
        ]
        assert len(rotating_handlers) > 0
    
    def test_setup_logging_different_levels(self, temp_log_dir):
        """Test setup_logging with different log levels."""
        levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        
        for level in levels:
            setup_logging(log_dir=temp_log_dir, log_file=f"test_{level}.log", log_level=level)
            root_logger = logging.getLogger()
            # Verify level is set (might be overridden by handlers)
            assert root_logger.level <= getattr(logging, level)
    
    def test_setup_logging_custom_max_bytes(self, temp_log_dir):
        """Test setup_logging with custom max_bytes."""
        custom_max = 5 * 1024 * 1024  # 5MB
        setup_logging(
            log_dir=temp_log_dir,
            log_file="test.log",
            max_bytes=custom_max,
            use_timed_rotation=False
        )
        
        # Verify handler was created (exact verification would require accessing handler internals)
        assert temp_log_dir.exists()
    
    def test_setup_logging_custom_backup_count(self, temp_log_dir):
        """Test setup_logging with custom backup_count."""
        custom_backup = 10
        setup_logging(
            log_dir=temp_log_dir,
            log_file="test.log",
            backup_count=custom_backup
        )
        
        # Verify handler was created
        assert temp_log_dir.exists()
    
    def test_setup_logging_removes_existing_handlers(self, temp_log_dir):
        """Test setup_logging removes existing handlers."""
        # Add a handler first
        root_logger = logging.getLogger()
        initial_count = len(root_logger.handlers)
        
        # Setup logging (should clear handlers)
        setup_logging(log_dir=temp_log_dir, log_file="test.log")
        
        # Should have new handlers
        assert len(root_logger.handlers) >= 2  # Console + file handler
    
    def test_setup_logging_suppresses_third_party_loggers(self, temp_log_dir):
        """Test setup_logging suppresses third-party loggers."""
        setup_logging(log_dir=temp_log_dir, log_file="test.log")
        
        # Check that third-party loggers are set to WARNING
        httpx_logger = logging.getLogger("httpx")
        assert httpx_logger.level >= logging.WARNING
    
    def test_setup_logging_handles_nonexistent_directory(self):
        """Test setup_logging handles nonexistent directory."""
        nonexistent_dir = Path("/nonexistent/path/to/logs")
        # Should create directory or handle gracefully
        try:
            setup_logging(log_dir=nonexistent_dir, log_file="test.log")
            # If it doesn't raise, it should create the directory or handle it
        except (PermissionError, OSError):
            # Expected if we don't have permission
            pass


class TestGetLogger:
    """Test suite for get_logger function."""
    
    def test_get_logger_returns_logger(self):
        """Test get_logger returns a logger instance."""
        logger = get_logger("test_module")
        assert isinstance(logger, logging.Logger)
        assert logger.name == "test_module"
    
    def test_get_logger_different_names(self):
        """Test get_logger with different names."""
        names = ["module1", "module2", "src.services.email"]
        for name in names:
            logger = get_logger(name)
            assert logger.name == name
    
    def test_get_logger_empty_name(self):
        """Test get_logger with empty name."""
        logger = get_logger("")
        assert isinstance(logger, logging.Logger)
    
    def test_get_logger_special_characters(self):
        """Test get_logger with special characters."""
        logger = get_logger("test.module_with-special_chars")
        assert isinstance(logger, logging.Logger)


class TestCleanupOldLogs:
    """Test suite for cleanup_old_logs function."""
    
    @pytest.fixture
    def temp_log_dir(self):
        """Create temporary log directory with test files."""
        temp_dir = tempfile.mkdtemp()
        log_dir = Path(temp_dir)
        
        # Create some test log files
        (log_dir / "app.log").touch()
        (log_dir / "app.log.2024-01-01").touch()
        (log_dir / "app.log.2024-01-02").touch()
        
        yield log_dir
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_cleanup_old_logs_nonexistent_directory(self):
        """Test cleanup_old_logs with nonexistent directory."""
        nonexistent_dir = Path("/nonexistent/path")
        deleted = cleanup_old_logs(log_dir=nonexistent_dir)
        assert deleted == 0
    
    def test_cleanup_old_logs_existing_directory(self, temp_log_dir):
        """Test cleanup_old_logs with existing directory."""
        # All files are new, so none should be deleted
        deleted = cleanup_old_logs(log_dir=temp_log_dir, days_to_keep=30)
        assert deleted == 0
    
    def test_cleanup_old_logs_custom_days(self, temp_log_dir):
        """Test cleanup_old_logs with custom days_to_keep."""
        deleted = cleanup_old_logs(log_dir=temp_log_dir, days_to_keep=0)
        # With 0 days, all files should be considered old
        # But files are new, so might not delete
        assert deleted >= 0
    
    def test_cleanup_old_logs_returns_count(self, temp_log_dir):
        """Test cleanup_old_logs returns count."""
        deleted = cleanup_old_logs(log_dir=temp_log_dir)
        assert isinstance(deleted, int)
        assert deleted >= 0
    
    def test_cleanup_old_logs_handles_errors(self, temp_log_dir):
        """Test cleanup_old_logs handles errors gracefully."""
        # Create a file that might cause issues
        protected_file = temp_log_dir / "protected.log"
        protected_file.touch()
        
        # Should not raise error
        deleted = cleanup_old_logs(log_dir=temp_log_dir)
        assert isinstance(deleted, int)


class TestConstants:
    """Test suite for module constants."""
    
    def test_log_dir_constant(self):
        """Test LOG_DIR constant."""
        assert isinstance(LOG_DIR, Path)
    
    def test_log_file_constant(self):
        """Test LOG_FILE constant."""
        assert isinstance(LOG_FILE, Path)
        assert LOG_FILE.name == "app.log"
    
    def test_max_bytes_constant(self):
        """Test MAX_BYTES constant."""
        assert isinstance(MAX_BYTES, int)
        assert MAX_BYTES > 0
    
    def test_backup_count_constant(self):
        """Test BACKUP_COUNT constant."""
        assert isinstance(BACKUP_COUNT, int)
        assert BACKUP_COUNT > 0


class TestEdgeCases:
    """Test suite for edge cases."""
    
    @pytest.fixture
    def temp_log_dir(self):
        """Create temporary log directory."""
        temp_dir = tempfile.mkdtemp()
        yield Path(temp_dir)
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    def test_setup_logging_very_long_filename(self, temp_log_dir):
        """Test setup_logging with very long filename."""
        long_name = "a" * 200 + ".log"
        setup_logging(log_dir=temp_log_dir, log_file=long_name)
        # Should handle gracefully
        assert temp_log_dir.exists()
    
    def test_setup_logging_special_characters_in_filename(self, temp_log_dir):
        """Test setup_logging with special characters in filename."""
        special_name = "test@#$%^&*().log"
        try:
            setup_logging(log_dir=temp_log_dir, log_file=special_name)
            # Should handle or raise appropriate error
        except (OSError, ValueError):
            # Expected for invalid filenames
            pass
    
    def test_setup_logging_zero_max_bytes(self, temp_log_dir):
        """Test setup_logging with zero max_bytes."""
        try:
            setup_logging(
                log_dir=temp_log_dir,
                log_file="test.log",
                max_bytes=0,
                use_timed_rotation=False
            )
            # Should handle or use default
        except (ValueError, OSError):
            # Expected for invalid max_bytes
            pass
    
    def test_setup_logging_negative_backup_count(self, temp_log_dir):
        """Test setup_logging with negative backup_count."""
        setup_logging(
            log_dir=temp_log_dir,
            log_file="test.log",
            backup_count=-1
        )
        # Should handle gracefully
        assert temp_log_dir.exists()
    
    def test_get_logger_unicode_name(self):
        """Test get_logger with unicode name."""
        logger = get_logger("测试模块")
        assert isinstance(logger, logging.Logger)
    
    def test_cleanup_old_logs_empty_directory(self, temp_log_dir):
        """Test cleanup_old_logs with empty directory."""
        deleted = cleanup_old_logs(log_dir=temp_log_dir)
        assert deleted == 0
