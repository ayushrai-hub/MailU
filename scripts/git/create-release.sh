#!/bin/bash
# Create Release Script
# Automates release creation from develop to staging to main

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Create Release ===${NC}"
echo ""

# Ensure we're in a git repository
if ! git rev-parse --git-dir > /dev/null 2>&1; then
    echo -e "${RED}Error: Not a git repository${NC}"
    exit 1
fi

# Check if CHANGELOG.md exists
if [ ! -f "CHANGELOG.md" ]; then
    echo -e "${RED}Error: CHANGELOG.md not found${NC}"
    exit 1
fi

# Get version number
echo -e "${YELLOW}Enter version number (e.g., 1.0.0):${NC}"
read -p "v" VERSION

if [ -z "$VERSION" ]; then
    echo -e "${RED}Error: Version cannot be empty${NC}"
    exit 1
fi

# Validate version format (basic check)
if ! [[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo -e "${RED}Error: Invalid version format. Use X.Y.Z (e.g., 1.0.0)${NC}"
    exit 1
fi

# Check if tag already exists
if git tag -l | grep -q "^v${VERSION}$"; then
    echo -e "${RED}Error: Tag v${VERSION} already exists${NC}"
    exit 1
fi

echo ""
echo -e "${YELLOW}Release type:${NC}"
echo "1) Major (X.0.0) - Breaking changes"
echo "2) Minor (0.X.0) - New features (backward compatible)"
echo "3) Patch (0.0.X) - Bug fixes"
read -p "Enter choice (1-3): " release_type

case $release_type in
    1) RELEASE_TYPE="Major Release" ;;
    2) RELEASE_TYPE="Minor Release" ;;
    3) RELEASE_TYPE="Patch Release" ;;
    *)
        echo -e "${YELLOW}Continuing without release type classification${NC}"
        RELEASE_TYPE="Release"
        ;;
esac

echo ""
echo -e "${BLUE}=== Release Plan ===${NC}"
echo -e "Version: ${GREEN}v${VERSION}${NC}"
echo -e "Type: ${GREEN}${RELEASE_TYPE}${NC}"
echo -e "Date: ${GREEN}$(date +%Y-%m-%d)${NC}"
echo ""
echo "This will:"
echo "1. Create release branch: release/v${VERSION}"
echo "2. Update CHANGELOG.md with version and date"
echo "3. Commit changelog changes"
echo "4. Merge to staging for testing"
echo "5. After confirmation, merge to main"
echo "6. Create git tag v${VERSION}"
echo ""

read -p "Proceed with release? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Release cancelled${NC}"
    exit 0
fi

# Step 1: Create release branch from develop
echo ""
echo -e "${YELLOW}Step 1: Creating release branch...${NC}"
git checkout develop
git pull origin develop 2>/dev/null || git pull 2>/dev/null || true
git checkout -b "release/v${VERSION}"
echo -e "${GREEN}✓ Created release/v${VERSION}${NC}"

# Step 2: Update CHANGELOG.md
echo ""
echo -e "${YELLOW}Step 2: Updating CHANGELOG.md...${NC}"

# Get today's date
TODAY=$(date +%Y-%m-%d)

# Replace [Unreleased] with [VERSION] - DATE
# This is a simplified approach - you may need to adjust based on your CHANGELOG format
sed -i.bak "s/## \[Unreleased\]/## [Unreleased]\n\n## [${VERSION}] - ${TODAY}/" CHANGELOG.md
rm CHANGELOG.md.bak

echo -e "${GREEN}✓ Updated CHANGELOG.md${NC}"

# Step 3: Commit changelog
echo ""
echo -e "${YELLOW}Step 3: Committing changelog...${NC}"
git add CHANGELOG.md
git commit -m "chore(release): prepare version ${VERSION}

Release type: ${RELEASE_TYPE}
Release date: ${TODAY}

Updated CHANGELOG.md with version ${VERSION} entries.
"
echo -e "${GREEN}✓ Committed changelog changes${NC}"

# Step 4: Merge to staging
echo ""
echo -e "${YELLOW}Step 4: Merging to staging for testing...${NC}"
git checkout staging
git pull origin staging 2>/dev/null || git pull 2>/dev/null || true
git merge "release/v${VERSION}" --no-edit
echo -e "${GREEN}✓ Merged to staging${NC}"

# Prompt for testing
echo ""
echo -e "${BLUE}=== Testing Phase ===${NC}"
echo "Release is now on staging branch."
echo ""
echo -e "${YELLOW}Please test the release on staging:${NC}"
echo "1. Run all tests: pytest tests/ -v"
echo "2. Test critical features manually"
echo "3. Verify documentation is up to date"
echo "4. Check for security vulnerabilities"
echo ""
read -p "Have you completed testing? (y/n) " -n 1 -r
echo

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo -e "${YELLOW}Release paused at staging branch.${NC}"
    echo ""
    echo "To continue later:"
    echo "1. Complete testing on staging"
    echo "2. Run this script again and select 'Continue Release'"
    echo ""
    echo "To abort:"
    echo "git checkout develop"
    echo "git branch -D release/v${VERSION}"
    exit 0
fi

# Step 5: Merge to main
echo ""
echo -e "${YELLOW}Step 5: Merging to main...${NC}"
git checkout main
git pull origin main 2>/dev/null || git pull 2>/dev/null || true
git merge "release/v${VERSION}" --no-edit
echo -e "${GREEN}✓ Merged to main${NC}"

# Step 6: Create tag
echo ""
echo -e "${YELLOW}Step 6: Creating release tag...${NC}"
git tag -a "v${VERSION}" -m "${RELEASE_TYPE}: Version ${VERSION}

Release date: ${TODAY}

See CHANGELOG.md for details.
"
echo -e "${GREEN}✓ Created tag v${VERSION}${NC}"

# Step 7: Merge back to develop
echo ""
echo -e "${YELLOW}Step 7: Merging back to develop...${NC}"
git checkout develop
git merge "release/v${VERSION}" --no-edit
echo -e "${GREEN}✓ Merged back to develop${NC}"

# Step 8: Cleanup
echo ""
echo -e "${YELLOW}Step 8: Cleaning up release branch...${NC}"
git branch -d "release/v${VERSION}"
echo -e "${GREEN}✓ Deleted release branch${NC}"

# Summary
echo ""
echo -e "${GREEN}=== Release Complete ===${NC}"
echo ""
echo "Version ${VERSION} has been released!"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Push all branches:"
echo "   git push origin main"
echo "   git push origin develop"
echo "   git push origin staging"
echo ""
echo "2. Push tag:"
echo "   git push origin v${VERSION}"
echo ""
echo "3. Create GitHub Release:"
echo "   - Go to your repository on GitHub"
echo "   - Click 'Releases' → 'Draft a new release'"
echo "   - Select tag: v${VERSION}"
echo "   - Copy changelog entries as release notes"
echo "   - Publish release"
echo ""
echo "4. Notify team and update documentation"
echo ""
echo -e "${BLUE}Release Summary:${NC}"
echo "- Version: v${VERSION}"
echo "- Type: ${RELEASE_TYPE}"
echo "- Date: ${TODAY}"
echo "- Tag: v${VERSION}"
echo "- Branches updated: main, develop, staging"
