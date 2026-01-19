#!/bin/bash
# Daily Sync Script
# Run at start of day to sync your feature branch with develop

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Daily Sync Script ===${NC}"
echo ""

# Ensure we're in a git repository
if ! git rev-parse --git-dir > /dev/null 2>&1; then
    echo -e "${RED}Error: Not a git repository${NC}"
    exit 1
fi

# Get current branch
CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)
echo -e "${YELLOW}Current branch: ${CURRENT_BRANCH}${NC}"

# Check if on a protected branch
if [[ "$CURRENT_BRANCH" == "main" ]] || [[ "$CURRENT_BRANCH" == "staging" ]]; then
    echo -e "${RED}Error: Cannot sync on protected branch: ${CURRENT_BRANCH}${NC}"
    echo "Please switch to a feature branch first"
    exit 1
fi

# Check for uncommitted changes
if [[ -n $(git status -s) ]]; then
    echo -e "${YELLOW}⚠ You have uncommitted changes${NC}"
    read -p "Stash changes before syncing? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git stash save "Daily sync - $(date)"
        echo -e "${GREEN}✓ Changes stashed${NC}"
    else
        echo -e "${RED}Sync cancelled${NC}"
        exit 1
    fi
fi

# Fetch latest changes
echo ""
echo -e "${YELLOW}Fetching latest changes...${NC}"
git fetch origin 2>/dev/null || true

# Update develop
echo -e "${YELLOW}Updating develop branch...${NC}"
git checkout develop
git pull origin develop 2>/dev/null || git pull 2>/dev/null || true
echo -e "${GREEN}✓ Develop updated${NC}"

# Return to original branch
echo ""
echo -e "${YELLOW}Returning to ${CURRENT_BRANCH}...${NC}"
git checkout "${CURRENT_BRANCH}"

# Merge develop into current branch
echo -e "${YELLOW}Merging develop into ${CURRENT_BRANCH}...${NC}"
if git merge develop --no-edit; then
    echo -e "${GREEN}✓ Successfully merged develop${NC}"
else
    echo -e "${RED}✗ Merge conflicts detected${NC}"
    echo "Please resolve conflicts manually:"
    echo "1. Fix conflicts in the listed files"
    echo "2. git add <resolved-files>"
    echo "3. git commit"
    exit 1
fi

# Restore stashed changes if any
if git stash list | grep -q "Daily sync"; then
    echo ""
    echo -e "${YELLOW}Restoring stashed changes...${NC}"
    if git stash pop; then
        echo -e "${GREEN}✓ Stashed changes restored${NC}"
    else
        echo -e "${RED}✗ Conflicts with stashed changes${NC}"
        echo "Please resolve conflicts manually"
        exit 1
    fi
fi

echo ""
echo -e "${GREEN}=== Daily sync complete ===${NC}"
echo "Your branch is now up to date with develop"
