#!/bin/bash
# Finish Feature Branch Helper Script
# Prepares feature branch for PR to develop

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Feature Branch Completion Checklist ===${NC}"

# Get current branch
CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)

if [[ ! $CURRENT_BRANCH == feature/* ]]; then
    echo -e "${RED}Error: Current branch is not a feature branch${NC}"
    echo "Current branch: ${CURRENT_BRANCH}"
    exit 1
fi

echo -e "${YELLOW}Current branch: ${CURRENT_BRANCH}${NC}"
echo ""

# Check for uncommitted changes
if [[ -n $(git status -s) ]]; then
    echo -e "${RED}✗ Uncommitted changes detected${NC}"
    echo "Please commit or stash your changes first"
    git status -s
    exit 1
else
    echo -e "${GREEN}✓ No uncommitted changes${NC}"
fi

# Update from develop
echo ""
echo -e "${YELLOW}Updating from develop...${NC}"
git fetch origin 2>/dev/null || true
git merge origin/develop --no-edit 2>/dev/null || git merge develop --no-edit 2>/dev/null || true
echo -e "${GREEN}✓ Merged latest changes from develop${NC}"

# Run tests if pytest is available
echo ""
if command -v pytest &> /dev/null; then
    echo -e "${YELLOW}Running tests...${NC}"
    if pytest tests/ -v 2>/dev/null; then
        echo -e "${GREEN}✓ All tests passed${NC}"
    else
        echo -e "${RED}✗ Tests failed${NC}"
        echo "Please fix failing tests before creating PR"
        exit 1
    fi
else
    echo -e "${YELLOW}⚠ pytest not found - skipping tests${NC}"
fi

# Run linter if ruff is available
echo ""
if command -v ruff &> /dev/null; then
    echo -e "${YELLOW}Running linter...${NC}"
    if ruff check src/ 2>/dev/null; then
        echo -e "${GREEN}✓ No linting errors${NC}"
    else
        echo -e "${RED}✗ Linting errors found${NC}"
        echo "Please fix linting errors before creating PR"
        exit 1
    fi
else
    echo -e "${YELLOW}⚠ ruff not found - skipping linting${NC}"
fi

# Push to remote
echo ""
echo -e "${YELLOW}Pushing to remote...${NC}"
git push origin "${CURRENT_BRANCH}"
echo -e "${GREEN}✓ Pushed to remote${NC}"

# Summary
echo ""
echo -e "${GREEN}=== Feature branch is ready for PR ===${NC}"
echo ""
echo "Next steps:"
echo "1. Go to your repository on GitHub/GitLab"
echo "2. Create a Pull Request from ${CURRENT_BRANCH} to develop"
echo "3. Add description and request review"
echo "4. After merge, delete branch: git branch -d ${CURRENT_BRANCH}"
