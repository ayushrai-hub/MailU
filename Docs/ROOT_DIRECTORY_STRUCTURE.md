# Root Directory Structure

This document explains the organization of files in the project root directory.

## Essential Files (Stay in Root)

### Configuration Files
- `README.md` - Main project documentation
- `requirements.txt` - Python dependencies
- `env.example` - Environment variable template
- `.gitignore` - Git ignore patterns
- `.dockerignore` - Docker ignore patterns
- `.cursorrules` - Cursor IDE rules

### Docker Files
- `Dockerfile` - Docker container configuration
- `docker-compose.yml` - Docker Compose configuration

### Application Entry Points
- `app.py` - Main Streamlit application entry point

### Project Memory
- `openmemory.md` - Project memory and knowledge base (OpenMemory integration)

### Runtime Files (Generated)
- `token.json` - OAuth token (encrypted as `token.json.enc` when configured)
- `*.db` - Database files (moved to `data/` directory)
- `.env` - Environment variables (not in git)

## Organized Directories

### `src/` - Source Code
All application source code organized by module.

### `backend/` - Backend API
FastAPI backend server code.

### `scripts/` - Utility Scripts
Helper scripts organized by function:
- `auth/` - Authentication utilities
- `database/` - Database utilities
- `email_operations/` - Email operation scripts
- `processing/` - Data processing scripts
- `setup/` - Setup utilities
- `testing/` - Test utilities

### `tests/` - Test Suite
All test files organized by type.

### `Docs/` - Documentation
Comprehensive project documentation organized by topic.

### `reports/` - Project Reports
Completion reports, fix plans, analysis documents.

### `data/` - Data Directory
- `chroma_data/` - ChromaDB vector database
- `raw/` - Raw email data
- `processed/` - Processed email data
- `attachments/` - Email attachments
- `*.db` - SQLite database files

### `templates/` - Templates
Jinja2 templates for report generation.

### `htmlcov/` - Test Coverage Reports
HTML test coverage reports (generated).

### `venv/` - Virtual Environment
Python virtual environment (not in git).

## File Organization Rules

1. **Keep in root**: Essential project files, entry points, configuration
2. **Move to reports/**: All completion reports, fix plans, analysis documents
3. **Move to data/**: All database files, data files
4. **Keep in src/**: All application source code
5. **Keep in Docs/**: All documentation

## Recent Organization Changes (January 19, 2025)

**Moved to appropriate directories:**
- `setup_ollama.sh` → Removed (duplicate of `scripts/setup/setup_ollama.sh`)
- `setup.sh` → Moved to `scripts/setup/`
- `ROOT_DIRECTORY_STRUCTURE.md` → Moved to `Docs/`
- `token.enc.backup` → Moved to `backups/`
- `fix_all_backend_issues.sh` → Moved to `scripts/`
- `test_app_features.py` → Moved to `tests/`

**Clean root structure now contains only:**
- Configuration files (.gitignore, .dockerignore, .cursorrules)
- Docker files (Dockerfile, docker-compose.yml)
- Main entry point (app.py)
- Documentation (README.md, openmemory.md)
- Dependencies (requirements.txt)
- Organized directories (src/, scripts/, tests/, Docs/, etc.)

---

**Last Updated**: January 19, 2025
