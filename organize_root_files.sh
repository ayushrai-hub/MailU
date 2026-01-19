#!/bin/bash
# Organize root directory files

cd "$(dirname "$0")" || exit 1

echo "📁 Organizing root directory files..."

# Create directories if they don't exist
mkdir -p docs/misc
mkdir -p docs/testing
mkdir -p docs/setup

# Move documentation files to docs/misc
echo "Moving documentation files..."
mv -f APPLICATION_STATUS.md docs/misc/ 2>/dev/null
mv -f FEATURE_TEST_REPORT.md docs/testing/ 2>/dev/null
mv -f MANUAL_TESTING_GUIDE.md docs/testing/ 2>/dev/null
mv -f TESTING_SUMMARY.md docs/testing/ 2>/dev/null
mv -f QUICK_AUTH_SETUP.md docs/setup/ 2>/dev/null
mv -f SETUP_AUTHENTICATION.md docs/setup/ 2>/dev/null
mv -f REMOVE_SOURCERY.md docs/misc/ 2>/dev/null

# Move test files to tests/ directory
echo "Moving test files..."
mv -f test_all_features.py tests/ 2>/dev/null
mv -f test_app_features.py tests/ 2>/dev/null

# Keep essential files in root:
# - README.md (stays)
# - requirements.txt (stays)
# - .env (stays - gitignored)
# - app.py (stays - main entry point)
# - docker-compose.yml (stays)
# - Dockerfile (stays)
# - *.db files (stay - but should be gitignored)
# - token.enc (stays - gitignored)
# - emails.json (could move to data/raw/)

# Move emails.json to data/raw/ if it exists
if [ -f "emails.json" ]; then
    echo "Moving emails.json to data/raw/"
    mv -f emails.json data/raw/ 2>/dev/null
fi

echo "✅ Root directory organized!"
echo ""
echo "Files moved:"
echo "  📄 Documentation → docs/misc/ and docs/testing/"
echo "  🧪 Test files → tests/"
echo "  📧 emails.json → data/raw/ (if existed)"
echo ""
echo "Files kept in root:"
echo "  📖 README.md"
echo "  📦 requirements.txt"
echo "  🐍 app.py"
echo "  🐳 docker-compose.yml, Dockerfile"
echo "  ⚙️  Configuration files (.env, token.enc, *.db)"
