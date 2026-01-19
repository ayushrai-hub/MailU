#!/bin/bash
# Setup Git Commit Message Template
# Run once to configure commit message template

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}Setting up Git commit message template...${NC}"

# Get the repository root
REPO_ROOT=$(git rev-parse --show-toplevel)
TEMPLATE_PATH="${REPO_ROOT}/.gitmessage"

# Configure git to use the template
git config commit.template "${TEMPLATE_PATH}"

echo -e "${GREEN}✓ Commit message template configured${NC}"
echo ""
echo "The template will be used for all commits in this repository."
echo "Location: ${TEMPLATE_PATH}"
echo ""
echo "When you run 'git commit', your editor will open with the template."
