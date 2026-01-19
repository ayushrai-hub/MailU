#!/bin/bash
# Create Hotfix Branch Helper Script
# Usage: ./create-hotfix-branch.sh <description>
# Example: ./create-hotfix-branch.sh oauth-token-expiry

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if description provided
if [ -z "$1" ]; then
    echo -e "${RED}Error: Hotfix description required${NC}"
    echo "Usage: $0 <description>"
    echo "Example: $0 oauth-token-expiry"
    exit 1
fi

DESCRIPTION=$1
BRANCH_NAME="hotfix/${DESCRIPTION}"

echo -e "${YELLOW}Creating hotfix branch: ${BRANCH_NAME}${NC}"
echo -e "${RED}⚠️  Hotfix branches are for CRITICAL production fixes only!${NC}"

# Ensure we're in a git repository
if ! git rev-parse --git-dir > /dev/null 2>&1; then
    echo -e "${RED}Error: Not a git repository${NC}"
    exit 1
fi

# Fetch latest changes
echo -e "${YELLOW}Fetching latest changes...${NC}"
git fetch origin 2>/dev/null || true

# Switch to main and pull latest
echo -e "${YELLOW}Updating main branch...${NC}"
git checkout main
git pull origin main 2>/dev/null || git pull 2>/dev/null || true

# Create and checkout new hotfix branch
echo -e "${YELLOW}Creating hotfix branch from main...${NC}"
git checkout -b "${BRANCH_NAME}"

echo -e "${GREEN}✓ Successfully created and checked out hotfix branch: ${BRANCH_NAME}${NC}"
echo ""
echo "Next steps:"
echo "1. Fix the critical issue"
echo "2. Test thoroughly"
echo "3. Commit: git commit -m 'hotfix: your message'"
echo "4. Push: git push origin ${BRANCH_NAME}"
echo "5. Create PRs to BOTH main AND develop"
echo "6. After merge, tag release if needed"
