#!/bin/bash
# Update Changelog Helper Script
# Helps add entries to CHANGELOG.md

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

CHANGELOG_FILE="CHANGELOG.md"

echo -e "${BLUE}=== Changelog Update Helper ===${NC}"
echo ""

# Check if CHANGELOG.md exists
if [ ! -f "$CHANGELOG_FILE" ]; then
    echo -e "${RED}Error: CHANGELOG.md not found${NC}"
    exit 1
fi

# Show options
echo "What type of change are you documenting?"
echo "1) Added - New features"
echo "2) Changed - Changes to existing functionality"
echo "3) Deprecated - Soon-to-be removed features"
echo "4) Removed - Removed features"
echo "5) Fixed - Bug fixes"
echo "6) Security - Security improvements"
echo ""
read -p "Enter choice (1-6): " choice

case $choice in
    1) TYPE="Added" ;;
    2) TYPE="Changed" ;;
    3) TYPE="Deprecated" ;;
    4) TYPE="Removed" ;;
    5) TYPE="Fixed" ;;
    6) TYPE="Security" ;;
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac

echo ""
echo -e "${YELLOW}Enter your change description (one line):${NC}"
read -p "> " description

if [ -z "$description" ]; then
    echo -e "${RED}Error: Description cannot be empty${NC}"
    exit 1
fi

# Create entry
ENTRY="- ${description}"

echo ""
echo -e "${YELLOW}Preview:${NC}"
echo -e "${GREEN}### ${TYPE}${NC}"
echo -e "${GREEN}${ENTRY}${NC}"
echo ""

read -p "Add this entry to CHANGELOG.md? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Cancelled${NC}"
    exit 0
fi

# Add to CHANGELOG.md under [Unreleased]
# Check if section exists
if ! grep -q "## \[Unreleased\]" "$CHANGELOG_FILE"; then
    echo -e "${RED}Error: [Unreleased] section not found in CHANGELOG.md${NC}"
    exit 1
fi

# Check if ### TYPE exists under [Unreleased]
if grep -A 20 "## \[Unreleased\]" "$CHANGELOG_FILE" | grep -q "### ${TYPE}"; then
    # Section exists, add entry
    # Find line number of ### TYPE
    LINE_NUM=$(grep -n "### ${TYPE}" "$CHANGELOG_FILE" | head -1 | cut -d: -f1)
    # Insert after the section header
    sed -i.bak "${LINE_NUM}a\\
${ENTRY}
" "$CHANGELOG_FILE"
    rm "${CHANGELOG_FILE}.bak"
else
    # Section doesn't exist, need to add it
    # Find line number of [Unreleased]
    LINE_NUM=$(grep -n "## \[Unreleased\]" "$CHANGELOG_FILE" | head -1 | cut -d: -f1)
    # Add section and entry after [Unreleased]
    sed -i.bak "${LINE_NUM}a\\
\\
### ${TYPE}\\
${ENTRY}
" "$CHANGELOG_FILE"
    rm "${CHANGELOG_FILE}.bak"
fi

echo -e "${GREEN}✓ Entry added to CHANGELOG.md${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Review CHANGELOG.md"
echo "2. Commit the change: git add CHANGELOG.md && git commit -m 'docs: update changelog'"
echo ""
echo "To create a release, see: scripts/git/create-release.sh"
