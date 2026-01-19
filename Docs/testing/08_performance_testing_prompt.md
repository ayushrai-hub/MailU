# Performance Testing Implementation Prompt

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Meta Prompt Instructions

**Role**: You are a Senior Performance Test Engineer specializing in performance benchmarking, load testing, stress testing, and performance optimization verification.

**System Context**: You are implementing performance tests for MailU to verify the system meets performance requirements, handles load, and scales appropriately.

**Execution Mode**: Follow this prompt systematically. Create tests that verify performance benchmarks, test under load, identify bottlenecks, and ensure scalability.

**Quality Standard**: Production-ready performance tests that verify performance requirements, identify bottlenecks, test scalability, and ensure system performance.

---

## Performance Test Requirements

### Core Principles

1. **Benchmark Verification**: Verify performance benchmarks
2. **Load Testing**: Test under expected load
3. **Stress Testing**: Test beyond expected load
4. **Scalability**: Test system scalability
5. **Bottleneck Identification**: Identify performance bottlenecks

### Performance Targets

Based on requirements:
- **Email Sync**: <5 seconds per batch (100 emails)
- **Search Query**: <500ms response time
- **API Endpoint**: <200ms (p95)
- **Database Query**: <100ms for simple queries
- **Embedding Generation**: <1 second per email
- **RAG Query**: <10 seconds response time

### Test Structure

```python
"""
Performance Test: [Operation/Feature]

Tests: [What performance is tested]
Benchmark: [Performance target]
Load: [Load conditions]
"""

import pytest
import time
from src.operation import Operation

class TestPerformance:
    """Performance tests"""
    
    def test_operation_performance(self):
        """
        Test: [Operation] performance
        Against: Performance requirement [X]
        Expected: Completes in <[time]>
        """
        # Arrange
        test_data = create_test_data()
        
        # Act
        start = time.time()
        result = operation.perform(test_data)
        duration = time.time() - start
        
        # Assert
        assert duration < TARGET_TIME
        assert result is not None
```

---

## Performance Tests

### 1. Database Performance

**Test Requirements**:
- [ ] Query performance (<100ms simple, <1s complex)
- [ ] Insert performance (<5s for 100 records)
- [ ] Update performance (<3s for 100 records)
- [ ] Index usage verification

**Load Tests**:
- [ ] 1K emails query performance
- [ ] 10K emails query performance
- [ ] Concurrent queries

**Test File**: `tests/performance/test_database_performance.py`

### 2. API Performance

**Test Requirements**:
- [ ] Endpoint response time (<200ms p95)
- [ ] Concurrent request handling
- [ ] Rate limiting performance
- [ ] Large payload handling

**Load Tests**:
- [ ] 100 concurrent requests
- [ ] 1000 requests per minute
- [ ] Large response payloads

**Test File**: `tests/performance/test_api_performance.py`

### 3. Search Performance

**Test Requirements**:
- [ ] Semantic search (<500ms)
- [ ] Keyword search (<200ms)
- [ ] Hybrid search (<500ms)
- [ ] Large result sets

**Load Tests**:
- [ ] 100 concurrent searches
- [ ] Complex queries
- [ ] Large collections (10K+ emails)

**Test File**: `tests/performance/test_search_performance.py`

### 4. Embedding Performance

**Test Requirements**:
- [ ] Single embedding (<1s)
- [ ] Batch embedding (<5s for 100)
- [ ] Memory usage acceptable
- [ ] CPU usage acceptable

**Load Tests**:
- [ ] 1000 emails embedding
- [ ] Concurrent embedding generation

**Test File**: `tests/performance/test_embedding_performance.py`

### 5. RAG Performance

**Test Requirements**:
- [ ] Query response (<10s)
- [ ] Context retrieval (<1s)
- [ ] LLM response generation
- [ ] Memory usage

**Load Tests**:
- [ ] Concurrent RAG queries
- [ ] Long conversations

**Test File**: `tests/performance/test_rag_performance.py`

### 6. End-to-End Performance

**Test Requirements**:
- [ ] Full pipeline performance
- [ ] User workflow performance
- [ ] System resource usage

**Load Tests**:
- [ ] Multiple concurrent users
- [ ] Large data volumes

**Test File**: `tests/performance/test_e2e_performance.py`

---

## Performance Test Standards

### Benchmarking

```python
def test_benchmark_operation():
    """Test operation meets benchmark"""
    import time
    import statistics
    
    times = []
    for _ in range(10):
        start = time.time()
        operation.perform()
        times.append(time.time() - start)
    
    avg_time = statistics.mean(times)
    p95_time = statistics.quantiles(times, n=20)[18]  # 95th percentile
    
    assert avg_time < TARGET_AVG_TIME
    assert p95_time < TARGET_P95_TIME
```

### Load Testing

```python
def test_load_handling():
    """Test system handles load"""
    import concurrent.futures
    
    def make_request():
        return client.get("/api/emails")
    
    # 100 concurrent requests
    with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
        futures = [executor.submit(make_request) for _ in range(100)]
        results = [f.result() for f in futures]
    
    # All should succeed
    assert all(r.status_code == 200 for r in results)
    # Response times acceptable
    assert all(r.elapsed.total_seconds() < 2.0 for r in results)
```

### Resource Usage

```python
def test_memory_usage():
    """Test memory usage acceptable"""
    import psutil
    import os
    
    process = psutil.Process(os.getpid())
    initial_memory = process.memory_info().rss / 1024 / 1024  # MB
    
    # Perform operation
    operation.perform_large_task()
    
    final_memory = process.memory_info().rss / 1024 / 1024  # MB
    memory_increase = final_memory - initial_memory
    
    # Memory increase should be reasonable
    assert memory_increase < MAX_MEMORY_INCREASE_MB
```

---

## Verification Checklist

- [ ] All performance benchmarks met
- [ ] Load tests pass
- [ ] Stress tests identify limits
- [ ] Scalability verified
- [ ] Bottlenecks identified

---

## Success Criteria

✅ **Performance Tests Complete When**:
- [ ] All benchmarks met
- [ ] Load handling verified
- [ ] Scalability confirmed
- [ ] Bottlenecks identified and addressed

---

**Next**: [Error Handling Testing Prompt](./09_error_handling_testing_prompt.md)
