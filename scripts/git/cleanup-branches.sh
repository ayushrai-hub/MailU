#!/bin/bash
# Cleanup Merged Branches Script
# Removes local branches that have been merged to develop

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Branch Cleanup Script ===${NC}"
echo ""

# Ensure we're in a git repository
if ! git rev-parse --git-dir > /dev/null 2>&1; then
    echo -e "${RED}Error: Not a git repository${NC}"
    exit 1
fi

# Update develop branch
echo -e "${YELLOW}Updating develop branch...${NC}"
git checkout develop
git fetch origin 2>/dev/null || true
git pull origin develop 2>/dev/null || git pull 2>/dev/null || true

# Find merged branches
echo ""
echo -e "${YELLOW}Finding merged branches...${NC}"
MERGED_BRANCHES=$(git branch --merged develop | grep -v "^\*" | grep -v "main" | grep -v "develop" | grep -v "staging" || true)

if [ -z "$MERGED_BRANCHES" ]; then
    echo -e "${GREEN}No merged branches to clean up${NC}"
    exit 0
fi

echo -e "${YELLOW}Merged branches:${NC}"
echo "$MERGED_BRANCHES"
echo ""

# Confirm deletion
read -p "Delete these branches? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Cleanup cancelled${NC}"
    exit 0
fi

# Delete branches
echo ""
echo -e "${YELLOW}Deleting merged branches...${NC}"
echo "$MERGED_BRANCHES" | while read -r branch; do
    if [ -n "$branch" ]; then
        git branch -d "$branch" && echo -e "${GREEN}✓ Deleted: $branch${NC}"
    fi
done

echo ""
echo -e "${GREEN}=== Cleanup complete ===${NC}"
