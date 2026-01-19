# MailU Prompt Library

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

This directory contains 17 comprehensive day-by-day execution prompts for building MailU, an intelligent email management system. Each prompt uses meta prompting, system-based prompting, and role-based prompting strategies to ensure complete, verified, and production-ready implementation.

## Structure

```
Prompt_library/
├── Week1_Infrastructure/
│   ├── Day01_Gmail_API_Initial_Extraction.md
│   ├── Day02_Data_Storage_Batch_Processing.md
│   ├── Day03_Categorization_System.md
│   ├── Day04_Embeddings_Vector_Database.md
│   ├── Day05_Ollama_RAG_Integration.md
│   ├── Day06_Thread_Analysis_Summarization.md
│   └── Day07_Streamlit_Interface_MVP.md
├── Week2_Advanced/
│   ├── Day08_Document_Generation.md
│   ├── Day09_Advanced_Search_Filtering.md
│   ├── Day10_UI_UX_Enhancement.md
│   ├── Day11_Performance_Optimization.md
│   ├── Day12_Security_Privacy.md
│   ├── Day13_Testing_Quality_Assurance.md
│   ├── Day14_Documentation_Deployment.md
│   └── Day15_16_17_Buffer_Extension_Days.md
└── README.md
```

## How to Use

### Daily Workflow

1. **Start of Day**: Open the day's prompt file (e.g., `Day01_Gmail_API_Initial_Extraction.md`)
2. **Read Meta Instructions**: Understand your role, system context, and execution mode
3. **Follow Phases**: Work through each phase systematically
4. **Complete Verification**: Complete all verification steps before moving to next phase
5. **End of Day Audit**: Complete all end-of-day verification and audit tasks
6. **Git Commit**: Commit all work with descriptive message

### Prompt Structure

Each prompt follows this structure:

1. **Meta Prompt Instructions**
   - Role definition
   - System context
   - Execution mode
   - Quality standards

2. **Phase Sections** (varies by day)
   - Implementation requirements
   - Verification steps
   - Audit checkpoints

3. **End of Day Verification & Audit**
   - Code quality audit
   - Integration testing
   - Documentation
   - Git commit

4. **Success Criteria**
   - Clear completion checklist
   - Next day preparation

### Key Features

- **Role-Based Prompting**: Each section assigns specific roles (Developer, QA Engineer, etc.)
- **System-Based Prompting**: Clear system context and requirements
- **Meta Prompting**: Instructions on how to execute the prompt itself
- **Verification Steps**: Built-in checkpoints to ensure quality
- **Audit Requirements**: Comprehensive review before completion

## Week 1: Core Infrastructure & MVP

**Days 1-7**: Build core functionality
- Day 1: Gmail API integration, authentication, email fetching & parsing
- Day 2: Database setup, batch processing, data validation
- Day 3: Email categorization (rule-based + zero-shot)
- Day 4: Embeddings generation, ChromaDB setup, semantic search
- Day 5: Ollama integration, RAG pipeline
- Day 6: Thread analysis, email summarization, sender analytics
- Day 7: Streamlit MVP interface

## Week 2: Advanced Features & Polish

**Days 8-14**: Advanced features and production readiness
- Day 8: Report generation system
- Day 9: Advanced search & filtering, attachment handling
- Day 10: UI/UX enhancements, data visualizations
- Day 11: Performance optimization
- Day 12: Security & privacy hardening
- Day 13: Comprehensive testing
- Day 14: Documentation & deployment

**Days 15-17**: Buffer/Extension days
- Use flexibly for catch-up, polish, or stretch goals

## Best Practices

### Before Starting Each Day

1. Review the day's prompt completely
2. Understand dependencies from previous days
3. Set up required tools/environments
4. Review success criteria

### During Implementation

1. Follow phases sequentially
2. Complete verification steps before moving on
3. Document decisions and issues
4. Commit code frequently (not just at end of day)

### After Each Day

1. Complete all audit tasks
2. Verify success criteria met
3. Update project documentation
4. Commit all work
5. Review next day's requirements

## Integration with Development Timeline

These prompts are synchronized with:
- `Docs/development_timeline_task_goal.md` - Detailed task breakdown
- `Docs/development_plan.md` - Overall project plan

Each prompt ensures work aligns with core requirements from these documents.

## Quality Standards

All prompts enforce:
- **Code Quality**: PEP 8, type hints, docstrings, linting
- **Testing**: Unit tests, integration tests, >80% coverage
- **Documentation**: Inline comments, docstrings, user guides
- **Security**: Secure token storage, input validation, error handling
- **Performance**: <1 second search, 10x faster queries, instant UI

## Troubleshooting

### If Behind Schedule

- Use Days 15-17 as catch-up days
- Prioritize MVP features (Days 1-7)
- Defer nice-to-have features

### If Stuck

- Review verification steps
- Check integration points
- Review previous day's work
- Consult development timeline document

### If Ahead of Schedule

- Use extra time for polish
- Implement stretch goals
- Enhance existing features
- Improve documentation

## Success Metrics

By end of Day 14, you should have:
- ✅ All 8K emails extracted and stored
- ✅ Categorization >85% accurate
- ✅ Semantic search working (>90% relevance)
- ✅ RAG system operational
- ✅ Streamlit interface complete
- ✅ Performance optimized
- ✅ Security hardened
- ✅ Tests passing (>80% coverage)
- ✅ Documentation complete
- ✅ Deployment ready

## Notes

- Each prompt is designed to be self-contained but builds on previous days
- Verification steps are mandatory - don't skip them
- Audit requirements ensure production readiness
- Git commits should be descriptive and frequent
- Documentation should be updated continuously

---

**Happy Building! 🚀**

For questions or issues, refer to the main development timeline document: `Docs/development_timeline_task_goal.md`
