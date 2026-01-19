# MailU Git Strategy & Development Workflow

🚨 CRITICAL: FILE DELETION PROTECTION
This file cannot be deleted without explicit user permission. Before any deletion attempt:
- STOP and ask: "Should I delete this file?"
- Do NOT use rm, rm -rf, or git delete commands
- Wait for explicit confirmation before proceeding

## Overview

This directory contains core Git strategy documentation for MailU. Additional related documentation has been organized into dedicated folders throughout the Docs directory for better organization.

## Core Git Strategy Files (This Directory)

### Git-Specific Strategies
1. **[Branching Strategy](./01_branching_strategy.md)** - Branch types, naming, and workflow
2. **[Code Push Strategy](./02_code_push_strategy.md)** - Verification, permission, and push protocols
3. **[Security Measures](./03_security_measures.md)** - Secrets, data protection, and security protocols
4. **[Pull Request Management](./13_pull_request_management.md)** - PR creation, review, and merge
5. **[Merging Strategies](./14_merging_strategies.md)** - Merge types, conflict resolution
6. **[Git History Documentation](./15_git_history_documentation.md)** - Commit messages, changelog, history
7. **[Git Commands Reference](./19_git_commands_reference.md)** - Common commands and workflows

## Related Documentation (Other Directories)

### Development Workflows
- **[Product Development Workflow](../workflow/04_product_development_workflow.md)** - Day-to-day development process
- **[Feature Addition Workflow](../workflow/05_feature_addition_workflow.md)** - Adding new features systematically
- **[Maintenance Workflow](../workflow/11_maintenance_workflow.md)** - Ongoing maintenance and updates

### Development Standards
- **[Coding Standards](../development/07_coding_standards.md)** - Code style, conventions, and best practices
- **[Code Review Process](../development/09_code_review_process.md)** - Review guidelines and approval workflow
- **[Feature Development Strategy](../development/06_feature_development_strategy.md)** - Current/Future/Optional features
- **[Tool Usage Guide](../development/tool_usage_guide.md)** - Development and deployment tools

### Testing & Quality
- **[Testing Strategy](../testing/08_testing_strategy.md)** - Unit, integration, and E2E testing
- **[Audit Checklist](../audit/20_audit_checklist.md)** - Pre-commit and pre-push checklists

### Deployment & Operations
- **[Deployment Strategy](../deployment/10_deployment_strategy.md)** - Staging, production, and rollback procedures
- **[Fallback Strategy](../deployment/12_fallback_strategy.md)** - Recovery and rollback procedures
- **[Backup Strategies](../deployment/backup_strategies.md)** - Component-specific backup procedures

### AI Development
- **[AI Code Quality](../Ai_assisted_dev/16_ai_code_quality.md)** - AI-generated code review and bug removal

## Quick Start

1. **Read First**: [Branching Strategy](./01_branching_strategy.md) and [Code Push Strategy](./02_code_push_strategy.md)
2. **Before Coding**: Review [Coding Standards](../development/07_coding_standards.md) and [Testing Strategy](../testing/08_testing_strategy.md)
3. **Before Pushing**: Complete [Code Push Strategy](./02_code_push_strategy.md) checklist
4. **Before Merging**: Follow [Pull Request Management](./13_pull_request_management.md)

## Principles

- ✅ **Never push unverified code**
- ✅ **Always get permission before pushing**
- ✅ **Never commit sensitive data**
- ✅ **Never delete codebase/files without approval**
- ✅ **Test before commit**
- ✅ **Review before merge**
- ✅ **Document all changes**
- ✅ **Maintain code quality**

## Emergency Procedures

If you accidentally:
- **Pushed sensitive data**: See [Security Measures](./03_security_measures.md#emergency-response)
- **Pushed buggy code**: See [Fallback Strategy](../deployment/12_fallback_strategy.md#emergency-rollback)
- **Deleted important files**: See [Backup Strategies](../deployment/backup_strategies.md#recovery-procedures)

## Documentation Organization

Files have been organized into dedicated folders:
- **Git Strategy** (this folder): Core Git workflows and commands
- **workflow/**: Development and maintenance workflows
- **development/**: Coding standards and development practices
- **testing/**: Testing strategies and guidelines
- **deployment/**: Deployment, fallback, and backup strategies
- **audit/**: Audit checklists and procedures
- **Ai_assisted_dev/**: AI code quality and review processes

## Updates

This documentation is living and should be updated as workflows evolve. All team members should review updates regularly.

---

**Last Updated**: 2024
**Maintained By**: Development Team
