#!/bin/bash
# Validate Commit Message Format
# Can be used as a commit-msg Git hook

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

COMMIT_MSG_FILE=$1
COMMIT_MSG=$(cat "$COMMIT_MSG_FILE")

# Skip merge commits
if grep -q "^Merge" "$COMMIT_MSG_FILE"; then
    exit 0
fi

# Skip if message is empty (will be caught by git anyway)
if [ -z "$COMMIT_MSG" ]; then
    exit 0
fi

# Get just the first line (subject)
SUBJECT=$(echo "$COMMIT_MSG" | head -1)

# Conventional commit pattern: type(scope): subject
PATTERN="^(feat|fix|docs|style|refactor|test|chore|hotfix)(\([a-zA-Z0-9_-]+\))?: .+"

if ! echo "$SUBJECT" | grep -Eq "$PATTERN"; then
    echo -e "${RED}=================================${NC}"
    echo -e "${RED}❌ Invalid commit message format${NC}"
    echo -e "${RED}=================================${NC}"
    echo ""
    echo "Your commit message:"
    echo -e "${YELLOW}${SUBJECT}${NC}"
    echo ""
    echo "Expected format:"
    echo -e "${GREEN}<type>(<scope>): <subject>${NC}"
    echo ""
    echo "Valid types:"
    echo "  - feat      (new feature)"
    echo "  - fix       (bug fix)"
    echo "  - docs      (documentation)"
    echo "  - style     (formatting)"
    echo "  - refactor  (code refactoring)"
    echo "  - test      (tests)"
    echo "  - chore     (maintenance)"
    echo "  - hotfix    (critical fix)"
    echo ""
    echo "Examples:"
    echo "  feat(auth): add OAuth authentication"
    echo "  fix(db): resolve connection pool leak"
    echo "  docs(api): update endpoint documentation"
    echo "  refactor(parser): simplify email parsing"
    echo ""
    echo "See .gitmessage for template"
    echo ""
    exit 1
fi

# Check subject length (should be under 72 characters)
SUBJECT_LENGTH=${#SUBJECT}
if [ $SUBJECT_LENGTH -gt 72 ]; then
    echo -e "${YELLOW}=================================${NC}"
    echo -e "${YELLOW}⚠️  Warning: Subject line is long${NC}"
    echo -e "${YELLOW}=================================${NC}"
    echo ""
    echo "Subject length: ${SUBJECT_LENGTH} characters"
    echo "Recommended: 50-72 characters"
    echo ""
    echo "Consider shortening your subject line."
    echo ""
    # Don't fail, just warn
fi

# All checks passed
exit 0
