# Changelog

All notable changes to the MailU project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Git Flow branching strategy implementation
- Helper scripts for Git workflow automation
- Commit message template for conventional commits
- Comprehensive Git documentation

### Changed
- Repository structure organized with main, develop, and staging branches

## [0.1.0] - 2026-01-19

### Added
- Initial project setup with complete MailU codebase
- Backend: FastAPI REST API with SQLite database
- Frontend: Streamlit user interface
- Authentication: Gmail OAuth integration with token encryption
- Email Processing: Gmail API integration for email extraction
- Classification: Hybrid classifier with rule-based and zero-shot classification
- Vector Database: ChromaDB for semantic search
- RAG System: Ollama integration with Llama 3.1 for intelligent chat
- Search: Advanced filtering and semantic search capabilities
- Analysis: Thread analyzer and sender insights
- Reports: Automated report generation with templates
- Security: Input sanitization, privacy service, spam detection
- Testing: Comprehensive unit and integration test suite
- Documentation: Extensive docs covering setup, development, and deployment
- Scripts: Automation scripts for auth, database, email operations
- Docker: Containerization with docker-compose setup

### Documentation
- Architecture documentation
- API documentation
- Setup guides and quick start
- Testing guides
- Security documentation
- Deployment documentation
- Development workflow documentation

### Infrastructure
- Python 3.10+ environment
- SQLite for metadata storage
- ChromaDB for vector embeddings
- Ollama for local LLM inference
- GitHub Actions ready configuration

---

## How to Use This Changelog

### For Developers

When adding features or making changes:

1. Update the `[Unreleased]` section
2. Add your changes under the appropriate category:
   - **Added**: New features
   - **Changed**: Changes to existing functionality
   - **Deprecated**: Soon-to-be removed features
   - **Removed**: Removed features
   - **Fixed**: Bug fixes
   - **Security**: Security improvements

### For Releases

When creating a new release:

1. Move items from `[Unreleased]` to a new version section
2. Add release date: `## [X.Y.Z] - YYYY-MM-DD`
3. Create a git tag: `git tag -a vX.Y.Z -m "Release version X.Y.Z"`
4. Push tag: `git push origin vX.Y.Z`

### Semantic Versioning

- **MAJOR** (X.0.0): Breaking changes
- **MINOR** (0.X.0): New features (backward compatible)
- **PATCH** (0.0.X): Bug fixes (backward compatible)

### Example Entry

```markdown
## [1.2.0] - 2026-02-15

### Added
- Advanced email filtering with custom rules
- Export emails to CSV format
- Dark mode UI theme

### Changed
- Improved classification accuracy by 15%
- Updated Ollama to version 0.2.0

### Fixed
- OAuth token refresh timing issue
- Search result pagination bug

### Security
- Enhanced input sanitization for email content
- Updated dependencies with security patches
```

---

## Version History

| Version | Date | Description |
|---------|------|-------------|
| 0.1.0 | 2026-01-19 | Initial release with core features |

---

**Maintained by**: MailU Development Team  
**Documentation**: See [GITHUB_SETUP.md](Docs/Git_strategy_branch_documentation_history/GITHUB_SETUP.md) for release process
