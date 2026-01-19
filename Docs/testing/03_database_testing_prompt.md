# Database Testing Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Database Test Engineer specializing in database operations, data integrity, transaction management, and SQL performance testing.

**System Context**: You are implementing database tests for MailU's SQLite database and ChromaDB vector database. Tests must verify CRUD operations, relationships, constraints, transactions, and data integrity.

**Execution Mode**: Follow this prompt systematically. Create tests that verify database operations work correctly, data integrity is maintained, and performance is acceptable.

**Quality Standard**: Production-ready database tests that catch data corruption, verify constraints, test transactions, and ensure database reliability.

---

## Database Test Requirements

### Core Principles

1. **Data Integrity**: Verify data stored and retrieved correctly
2. **Constraints**: Test all database constraints
3. **Transactions**: Test commit, rollback, isolation
4. **Relationships**: Test foreign keys and relationships
5. **Performance**: Test query performance and indexes
6. **Concurrency**: Test concurrent operations

### Test Structure

```python
"""
Database Test: [Operation/Feature]

Tests: Database operation correctness
Data Integrity: [What integrity is verified]
Performance: [Performance requirements]
"""

import pytest
from src.db.database import SessionLocal, Base, engine
from src.models.email_models import Email, Attachment, Thread

class TestEmailDatabaseOperations:
    """Database tests for Email model"""
    
    def test_create_email(self, test_db):
        """
        Test: Create email in database
        Against: Database schema requirement
        Expected: Email created with all fields
        """
        # Arrange
        email_data = create_email_data()
        
        # Act
        email = Email(**email_data)
        test_db.add(email)
        test_db.commit()
        test_db.refresh(email)
        
        # Assert
        assert email.id is not None
        assert email.gmail_id == email_data['gmail_id']
        verify_email_integrity(email, email_data)
```

---

## SQLite Database Tests

### 1. CRUD Operations

**Test Requirements**:
- [ ] **Create**: Insert emails, attachments, threads
- [ ] **Read**: Query by various fields, relationships
- [ ] **Update**: Update fields, verify changes persisted
- [ ] **Delete**: Delete records, verify cascade deletes

**Edge Cases**:
- [ ] Duplicate gmail_id (should fail with unique constraint)
- [ ] NULL in required fields (should fail)
- [ ] Very long strings (should handle or truncate)
- [ ] Invalid foreign keys (should fail)

**Test File**: `tests/database/test_crud_operations.py`

### 2. Relationships and Foreign Keys

**Test Requirements**:
- [ ] Email → Attachment (one-to-many)
- [ ] Email → Thread (many-to-one)
- [ ] Cascade deletes work correctly
- [ ] Orphaned records prevented

**Edge Cases**:
- [ ] Delete email with attachments
- [ ] Delete thread with emails
- [ ] Invalid foreign key references

**Test File**: `tests/database/test_relationships.py`

### 3. Constraints and Validations

**Test Requirements**:
- [ ] Unique constraints (gmail_id, thread_id)
- [ ] NOT NULL constraints
- [ ] Check constraints (if any)
- [ ] Index usage verification

**Edge Cases**:
- [ ] Duplicate unique values
- [ ] NULL in NOT NULL fields
- [ ] Invalid data types

**Test File**: `tests/database/test_constraints.py`

### 4. Transactions

**Test Requirements**:
- [ ] Commit works correctly
- [ ] Rollback works correctly
- [ ] Transaction isolation
- [ ] Nested transactions

**Edge Cases**:
- [ ] Rollback on error
- [ ] Concurrent transactions
- [ ] Deadlock scenarios

**Test File**: `tests/database/test_transactions.py`

### 5. Query Performance

**Test Requirements**:
- [ ] Indexes used correctly
- [ ] Query performance acceptable
- [ ] N+1 query problems avoided
- [ ] Efficient joins

**Performance Targets**:
- Simple query: <10ms
- Complex query: <100ms
- Full table scan: <1s (for 8K emails)

**Test File**: `tests/database/test_query_performance.py`

### 6. Data Integrity

**Test Requirements**:
- [ ] Data stored correctly
- [ ] Data retrieved correctly
- [ ] Encoding handled correctly (UTF-8)
- [ ] Dates/timezones handled correctly

**Edge Cases**:
- [ ] Special characters in text
- [ ] Unicode characters
- [ ] Timezone conversions
- [ ] Very large text fields

**Test File**: `tests/database/test_data_integrity.py`

### 7. Batch Operations

**Test Requirements**:
- [ ] Bulk insert performance
- [ ] Batch updates
- [ ] Batch deletes
- [ ] Transaction management in batches

**Performance Targets**:
- Insert 100 emails: <5 seconds
- Update 100 emails: <3 seconds
- Delete 100 emails: <2 seconds

**Test File**: `tests/database/test_batch_operations.py`

---

## ChromaDB Vector Database Tests

### 1. Collection Management

**Test Requirements**:
- [ ] Create collection
- [ ] Get collection
- [ ] Delete collection
- [ ] Collection persistence

**Test File**: `tests/database/test_chromadb_collections.py`

### 2. Embedding Storage

**Test Requirements**:
- [ ] Store embeddings with metadata
- [ ] Retrieve embeddings
- [ ] Update embeddings
- [ ] Delete embeddings

**Edge Cases**:
- [ ] Duplicate IDs
- [ ] Very large metadata
- [ ] Invalid embeddings

**Test File**: `tests/database/test_chromadb_storage.py`

### 3. Similarity Search

**Test Requirements**:
- [ ] Query returns relevant results
- [ ] Similarity scores correct
- [ ] Metadata filtering works
- [ ] Top-k retrieval works

**Edge Cases**:
- [ ] Empty collection
- [ ] No matching results
- [ ] Very large collections

**Test File**: `tests/database/test_chromadb_search.py`

### 4. Performance

**Test Requirements**:
- [ ] Search performance acceptable
- [ ] Batch insert performance
- [ ] Collection size limits

**Performance Targets**:
- Single search: <100ms
- Batch insert (100): <5 seconds

**Test File**: `tests/database/test_chromadb_performance.py`

---

## Database Test Fixtures

```python
# tests/conftest.py
@pytest.fixture(scope="function")
def test_db():
    """Create isolated test database"""
    # Use in-memory SQLite for tests
    test_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(test_engine)
    Session = sessionmaker(bind=test_engine)
    session = Session()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(test_engine)

@pytest.fixture
def sample_emails(test_db):
    """Create sample emails for testing"""
    emails = [
        Email(gmail_id=f"test_{i}", subject=f"Test {i}")
        for i in range(10)
    ]
    test_db.add_all(emails)
    test_db.commit()
    return emails
```

---

## Verification Checklist

- [ ] All CRUD operations tested
- [ ] All relationships tested
- [ ] All constraints tested
- [ ] Transactions tested
- [ ] Performance acceptable
- [ ] Data integrity verified
- [ ] Edge cases covered

---

## Success Criteria

✅ **Database Tests Complete When**:
- [ ] All database operations tested
- [ ] Data integrity verified
- [ ] Performance requirements met
- [ ] Constraints working correctly
- [ ] Relationships working correctly
- [ ] Transactions working correctly

---

**Next**: [API Testing Prompt](./04_api_testing_prompt.md)
