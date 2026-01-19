#!/bin/bash
# Create Feature Branch Helper Script
# Usage: ./create-feature-branch.sh <description>
# Example: ./create-feature-branch.sh day-1-gmail-auth

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if description provided
if [ -z "$1" ]; then
    echo -e "${RED}Error: Branch description required${NC}"
    echo "Usage: $0 <description>"
    echo "Example: $0 day-1-gmail-auth"
    exit 1
fi

DESCRIPTION=$1
BRANCH_NAME="feature/${DESCRIPTION}"

echo -e "${YELLOW}Creating feature branch: ${BRANCH_NAME}${NC}"

# Ensure we're in a git repository
if ! git rev-parse --git-dir > /dev/null 2>&1; then
    echo -e "${RED}Error: Not a git repository${NC}"
    exit 1
fi

# Fetch latest changes
echo -e "${YELLOW}Fetching latest changes...${NC}"
git fetch origin 2>/dev/null || true

# Switch to develop and pull latest
echo -e "${YELLOW}Updating develop branch...${NC}"
git checkout develop
git pull origin develop 2>/dev/null || git pull 2>/dev/null || true

# Create and checkout new feature branch
echo -e "${YELLOW}Creating feature branch...${NC}"
git checkout -b "${BRANCH_NAME}"

echo -e "${GREEN}✓ Successfully created and checked out branch: ${BRANCH_NAME}${NC}"
echo ""
echo "Next steps:"
echo "1. Make your changes"
echo "2. Commit regularly: git commit -m 'feat: your message'"
echo "3. Push when ready: git push origin ${BRANCH_NAME}"
echo "4. Create PR to develop when feature is complete"
