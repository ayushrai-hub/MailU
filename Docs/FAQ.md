# MailU FAQ

## General Questions

### What is MailU?

MailU is an AI-powered email intelligence system that extracts, categorizes, and provides intelligent search capabilities for your Gmail account. It uses local-first architecture with optional cloud LLM support for enhanced privacy.

### What are the main features?

- **Gmail Integration**: Secure OAuth authentication and email extraction
- **Smart Categorization**: Automatic email categorization using zero-shot classification
- **RAG-Powered Chat**: Ask questions about your emails using natural language
- **Semantic Search**: Find emails by meaning, not just keywords
- **Analytics & Reports**: Generate summaries and insights from your email data

### What technologies does MailU use?

- **Backend**: Python 3.10+, FastAPI
- **Database**: SQLite (metadata), ChromaDB (vectors)
- **AI/ML**: sentence-transformers, Ollama (Llama 3.1), transformers
- **Frontend**: Streamlit
- **Email**: Gmail API

## Installation & Setup

### How do I install MailU?

See the [Quick Start Guide](QUICK_START.md) for detailed installation instructions.

### What are the system requirements?

- Python 3.10 or higher
- 2GB RAM minimum (4GB+ recommended)
- 5GB disk space minimum
- Google Cloud account (for Gmail API)

### Do I need Ollama?

Ollama is optional but recommended for local LLM inference. You can use cloud LLMs instead, though local processing provides better privacy.

### How do I set up Google Cloud credentials?

Follow the [Google Cloud Setup Guide](setup/setup_google_cloud.md) for step-by-step instructions.

## Authentication & Security

### Is my email data secure?

Yes. MailU uses:
- OAuth 2.0 authentication
- Encrypted token storage
- Read-only Gmail API access
- Local-first data storage

### What permissions does MailU need?

MailU only requests read-only access to your Gmail account. It cannot send, delete, or modify your emails.

### Can I use MailU without storing data locally?

Currently, MailU stores data locally for search and categorization. Future versions may support cloud storage options.

### How do I encrypt my OAuth token?

Use the encryption script:
```bash
python scripts/auth/encrypt_existing_token.py
```

## Usage

### How do I extract my emails?

Use the fetch script:
```bash
# Test with 10 emails
python scripts/email_operations/fetch_full_emails.py --max 10

# Extract all emails
python scripts/email_operations/fetch_full_emails.py
```

### How does email categorization work?

MailU uses zero-shot classification with local or cloud LLMs to automatically categorize emails into predefined categories like "work", "personal", "spam", etc.

### Can I customize categories?

Yes, categories can be customized in the classification configuration. See the classification documentation.

### How does semantic search work?

Semantic search uses vector embeddings to find emails by meaning, not just keywords. It's powered by ChromaDB and sentence transformers.

### What is RAG chat?

RAG (Retrieval-Augmented Generation) chat allows you to ask questions about your emails. The system retrieves relevant email context and uses an LLM to generate intelligent responses.

## Data & Storage

### Where is my data stored?

- **SQLite Database**: `data/mailu.db` (metadata)
- **ChromaDB**: `data/chroma_data/` (vector embeddings)
- **Attachments**: `data/attachments/` (if downloaded)

### How much disk space do I need?

Disk space depends on email volume:
- **Metadata**: ~100 KB per 1000 emails
- **Embeddings**: ~5 MB per 1000 emails
- **Attachments**: Variable (optional)

### Can I backup my data?

Yes. Use the backup script:
```bash
./scripts/deployment/backup_database.sh
```

### How do I restore from a backup?

```bash
# Restore SQLite database
gunzip data/backups/mailu_db_YYYYMMDD_HHMMSS.db.gz
cp data/backups/mailu_db_YYYYMMDD_HHMMSS.db data/mailu.db

# Restore ChromaDB
tar -xzf data/backups/chroma_data_YYYYMMDD_HHMMSS.tar.gz -C data/
```

## Troubleshooting

### Gmail API authentication fails

Check:
1. OAuth credentials are correct in `.env`
2. Redirect URI matches Google Cloud Console
3. Token file exists and is valid
4. Token is not expired (refresh if needed)

### Database connection errors

Verify:
1. Database path is correct
2. File permissions are set correctly
3. Disk space is available
4. Database file is not corrupted

### ChromaDB errors

Check:
1. ChromaDB directory exists and is writable
2. Sufficient disk space
3. Proper permissions

### LLM/Ollama errors

For Ollama:
1. Verify Ollama is running: `ollama list`
2. Check Ollama base URL in environment
3. Verify model is downloaded: `ollama pull llama3.1`

### Import errors

Ensure:
1. Virtual environment is activated
2. Dependencies are installed: `pip install -r requirements.txt`
3. Python path includes project root

## Performance

### Why is email extraction slow?

Email extraction respects Gmail API rate limits (100ms between requests). For large email volumes, extraction may take time. Progress is logged.

### How can I improve performance?

- Use SSD for database storage
- Allocate more RAM for ChromaDB
- Enable caching where available
- Use batch operations

### Memory usage is high

Normal for:
- Large email datasets
- Embedding generation
- ChromaDB operations

Reduce by:
- Processing emails in batches
- Limiting concurrent operations
- Using cloud LLM instead of local

## Development

### How do I contribute?

See the [Development Guide](development/development_timeline_task_goal.md) for contribution guidelines.

### Where is the code documentation?

- **API Documentation**: [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- **Architecture**: [ARCHITECTURE.md](ARCHITECTURE.md)
- **Code**: Inline docstrings (Google style)

### How do I run tests?

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_gmail_service.py
```

### How do I add new features?

1. Create feature branch
2. Implement feature with tests
3. Update documentation
4. Submit pull request

## Deployment

### How do I deploy to production?

See the [Deployment Guide](DEPLOYMENT.md) for detailed instructions.

### Can I use Docker?

Yes. MailU includes a Dockerfile and docker-compose.yml for containerized deployment.

### What cloud platforms are supported?

MailU can be deployed to:
- Render
- Railway
- Heroku
- AWS/Azure/GCP (with Docker)

### How do I monitor MailU in production?

Use health check script:
```bash
python scripts/deployment/health_check.py
```

Monitor:
- API health endpoint: `/health`
- Application logs: `logs/` directory
- System metrics: CPU, memory, disk

## Limitations

### Email volume limits

MailU can handle large email volumes, but:
- Initial extraction may take time
- Storage requirements increase with volume
- Search performance depends on dataset size

### Gmail API limits

Gmail API has rate limits:
- 250 quota units per user per second
- Email retrieval: ~1 quota unit per request

MailU respects these limits with rate limiting.

### Supported email providers

Currently, MailU only supports Gmail. Support for other providers may be added in the future.

## Support & Resources

### Where can I get help?

- **Documentation**: `Docs/` directory
- **Issues**: Create an issue in the repository
- **Logs**: Check `logs/` directory for errors

### Where is the project roadmap?

See [Development Timeline](development/development_timeline_task_goal.md) for roadmap and planned features.

### How do I report bugs?

Create an issue in the repository with:
- Description of the bug
- Steps to reproduce
- Error logs (if any)
- System information

---

**Last Updated**: January 17, 2025
